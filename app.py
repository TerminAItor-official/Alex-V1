"""
Alex Agent - Flask Web Server
==============================
Main application with all endpoints for SMS, web forms, and dashboard.
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client as TwilioClient
from datetime import datetime

import config
from database import (
    init_db, get_db_session, Lead, Message, LeadStatus,
    get_or_create_lead, add_message, update_lead
)
from agent import process_message, generate_lead_report, get_lead_with_messages
from notifications import send_lead_report_email, notify_lead_complete

# Initialize Flask app
app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Initialize Twilio client if configured
twilio_client = None
if config.TWILIO_ACCOUNT_SID and config.TWILIO_AUTH_TOKEN:
    twilio_client = TwilioClient(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)


# =============================================================================
# SMS ENDPOINTS
# =============================================================================

@app.route("/sms/incoming", methods=["POST"])
def sms_incoming():
    """
    Twilio SMS webhook endpoint.
    Receives incoming texts, processes with Alex, and responds.
    """
    # Get message details from Twilio
    from_number = request.form.get("From", "")
    to_number = request.form.get("To", "")
    body = request.form.get("Body", "").strip()
    message_sid = request.form.get("MessageSid", "")
    
    print(f"[SMS] Incoming from {from_number}: {body}")
    
    if not body:
        return str(MessagingResponse())
    
    # Process the message with Alex
    result = process_message(from_number, body, source="sms")
    
    # Create TwiML response
    resp = MessagingResponse()
    resp.message(result["response"])
    
    # If conversation is complete, send notification
    if result["conversation_complete"] and result["lead_report"]:
        notify_lead_complete(result["lead_id"], result["lead_report"])
    
    return str(resp)


@app.route("/sms/send", methods=["POST"])
def sms_send():
    """Send an SMS message (for outbound messaging)."""
    if not twilio_client:
        return jsonify({"error": "Twilio not configured"}), 500
    
    data = request.json
    to_number = data.get("to")
    message = data.get("message")
    
    if not to_number or not message:
        return jsonify({"error": "Missing 'to' or 'message'"}), 400
    
    try:
        msg = twilio_client.messages.create(
            body=message,
            from_=config.TWILIO_PHONE_NUMBER,
            to=to_number
        )
        return jsonify({"success": True, "sid": msg.sid})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.route("/api/lead", methods=["POST"])
def api_lead():
    """
    Website form submission endpoint.
    Creates a lead and optionally initiates conversation.
    """
    data = request.json or request.form.to_dict()
    
    phone = data.get("phone", "").strip()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    message = data.get("message", "").strip()
    
    if not phone:
        return jsonify({"error": "Phone number is required"}), 400
    
    # Create or get lead
    lead, created = get_or_create_lead(phone, source="web_form")
    
    # Update with form data
    updates = {"source": "web_form"}
    if name:
        updates["name"] = name
    if email:
        updates["email"] = email
    
    update_lead(lead.id, **updates)
    
    # If there's a message, process it with Alex
    if message:
        result = process_message(phone, message, source="web_form")
        
        # Send SMS response if Twilio is configured
        if twilio_client:
            try:
                twilio_client.messages.create(
                    body=result["response"],
                    from_=config.TWILIO_PHONE_NUMBER,
                    to=phone
                )
            except Exception as e:
                print(f"[API] Failed to send SMS: {e}")
        
        return jsonify({
            "success": True,
            "lead_id": lead.id,
            "response": result["response"],
            "sms_sent": twilio_client is not None
        })
    
    return jsonify({
        "success": True,
        "lead_id": lead.id,
        "message": "Lead created successfully"
    })


@app.route("/api/social-lead", methods=["POST"])
def api_social_lead():
    """
    Social media lead endpoint.
    Receives leads from Facebook/Instagram auto-replies.
    """
    data = request.json
    
    phone = data.get("phone", "").strip()
    name = data.get("name", "").strip()
    platform = data.get("platform", "social_media")
    
    if not phone:
        return jsonify({"error": "Phone number is required"}), 400
    
    # Create lead
    lead, created = get_or_create_lead(phone, source="social_media")
    
    # Update with social data
    updates = {"source": "social_media"}
    if name:
        updates["name"] = name
    updates["notes"] = f"Lead from {platform}"
    
    update_lead(lead.id, **updates)
    
    # Send initial greeting via SMS if Twilio is configured
    if twilio_client:
        greeting = f"Hi{' ' + name.split()[0] if name else ''}! I'm Alex with {config.COMPANY_NAME}. Thanks for reaching out on {platform}! What can I help you with today? 🏠"
        
        try:
            twilio_client.messages.create(
                body=greeting,
                from_=config.TWILIO_PHONE_NUMBER,
                to=phone
            )
            # Save the greeting as a message
            add_message(lead.id, "assistant", greeting, "social_media")
        except Exception as e:
            print(f"[API] Failed to send SMS: {e}")
            return jsonify({"error": f"Failed to send SMS: {e}"}), 500
    
    return jsonify({
        "success": True,
        "lead_id": lead.id,
        "message": "Social lead created and greeting sent"
    })


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """
    Direct chat API for testing or web widget.
    Processes a message and returns Alex's response.
    """
    data = request.json
    
    phone = data.get("phone", "test-user")
    message = data.get("message", "").strip()
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
    
    result = process_message(phone, message, source="web")
    
    return jsonify({
        "success": True,
        "response": result["response"],
        "lead_id": result["lead_id"],
        "conversation_complete": result["conversation_complete"]
    })


# =============================================================================
# DASHBOARD ENDPOINTS
# =============================================================================

@app.route("/")
def dashboard():
    """Main dashboard showing all leads and stats."""
    db = get_db_session()
    try:
        # Get all leads, most recent first
        leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
        
        # Calculate stats
        stats = {
            "total": len(leads),
            "new": sum(1 for l in leads if l.status == LeadStatus.NEW.value),
            "in_progress": sum(1 for l in leads if l.status == LeadStatus.IN_PROGRESS.value),
            "qualified": sum(1 for l in leads if l.status == LeadStatus.QUALIFIED.value),
            "handed_off": sum(1 for l in leads if l.status == LeadStatus.HANDED_OFF.value),
            "booked": sum(1 for l in leads if l.status == LeadStatus.BOOKED.value),
            "lost": sum(1 for l in leads if l.status == LeadStatus.LOST.value),
            "out_of_area": sum(1 for l in leads if l.status == LeadStatus.OUT_OF_AREA.value)
        }
        
        return render_template("dashboard.html", 
                             leads=leads, 
                             stats=stats, 
                             company_name=config.COMPANY_NAME)
    finally:
        db.close()


@app.route("/lead/<int:lead_id>")
def lead_detail(lead_id):
    """Lead detail page with conversation and report."""
    lead_data = get_lead_with_messages(lead_id)
    
    if not lead_data:
        return redirect(url_for("dashboard"))
    
    return render_template("lead_detail.html", 
                         lead=lead_data, 
                         company_name=config.COMPANY_NAME,
                         owner_name=config.OWNER_NAME)


@app.route("/lead/<int:lead_id>/report", methods=["POST"])
def generate_report(lead_id):
    """Generate lead report on demand."""
    report = generate_lead_report(lead_id)
    
    if report:
        return jsonify({"success": True, "report": report})
    
    return jsonify({"error": "Lead not found"}), 404


@app.route("/lead/<int:lead_id>/send-report", methods=["POST"])
def send_report(lead_id):
    """Send lead report via email."""
    # Generate report if not exists
    generate_lead_report(lead_id)
    
    # Send email
    success = send_lead_report_email(lead_id)
    
    if success:
        # Update status
        update_lead(lead_id, status=LeadStatus.HANDED_OFF.value)
        return jsonify({"success": True, "message": "Report sent to owner"})
    
    return jsonify({"success": False, "message": "Email not configured, report printed to console"})


@app.route("/lead/<int:lead_id>/status", methods=["POST"])
def update_status(lead_id):
    """Update lead status."""
    data = request.json or request.form.to_dict()
    new_status = data.get("status")
    
    valid_statuses = [s.value for s in LeadStatus]
    if new_status not in valid_statuses:
        return jsonify({"error": f"Invalid status. Must be one of: {valid_statuses}"}), 400
    
    lead = update_lead(lead_id, status=new_status)
    
    if lead:
        return jsonify({"success": True, "status": new_status})
    
    return jsonify({"error": "Lead not found"}), 404


@app.route("/lead/<int:lead_id>/delete", methods=["POST", "DELETE"])
def delete_lead(lead_id):
    """Delete a lead."""
    db = get_db_session()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if lead:
            # Delete messages first
            db.query(Message).filter(Message.lead_id == lead_id).delete()
            db.delete(lead)
            db.commit()
            return jsonify({"success": True})
        return jsonify({"error": "Lead not found"}), 404
    finally:
        db.close()


# =============================================================================
# HEALTH & UTILITY
# =============================================================================

@app.route("/health")
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "company": config.COMPANY_NAME,
        "version": "1.0.0"
    })


@app.route("/api/stats")
def api_stats():
    """Get dashboard stats as JSON."""
    db = get_db_session()
    try:
        leads = db.query(Lead).all()
        
        stats = {
            "total": len(leads),
            "new": sum(1 for l in leads if l.status == LeadStatus.NEW.value),
            "in_progress": sum(1 for l in leads if l.status == LeadStatus.IN_PROGRESS.value),
            "qualified": sum(1 for l in leads if l.status == LeadStatus.QUALIFIED.value),
            "handed_off": sum(1 for l in leads if l.status == LeadStatus.HANDED_OFF.value),
            "booked": sum(1 for l in leads if l.status == LeadStatus.BOOKED.value),
            "lost": sum(1 for l in leads if l.status == LeadStatus.LOST.value),
            "out_of_area": sum(1 for l in leads if l.status == LeadStatus.OUT_OF_AREA.value)
        }
        
        return jsonify(stats)
    finally:
        db.close()


# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Not found"}), 404
    return redirect(url_for("dashboard"))


@app.errorhandler(500)
def server_error(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Internal server error"}), 500
    return "Internal server error", 500


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    # Initialize database
    init_db()
    
    # Run Flask dev server
    app.run(
        host="0.0.0.0",
        port=config.PORT,
        debug=config.DEBUG
    )
