"""
Alex Agent - Notifications
===========================
Email lead reports to the business owner.
Falls back to console output if email is not configured.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

import config
from database import get_db_session, Lead, update_lead


def is_email_configured() -> bool:
    """Check if email is properly configured."""
    return all([
        config.SMTP_HOST,
        config.SMTP_PORT,
        config.SMTP_USER,
        config.SMTP_PASSWORD
    ])


def generate_email_html(lead: Lead, lead_report: str) -> str:
    """Generate HTML email template for lead report."""
    
    # Determine status badge color
    status_colors = {
        "new": "#3B82F6",
        "in_progress": "#F59E0B",
        "qualified": "#10B981",
        "handed_off": "#8B5CF6",
        "booked": "#059669",
        "lost": "#EF4444",
        "out_of_area": "#6B7280"
    }
    status_color = status_colors.get(lead.status, "#6B7280")
    
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>New Lead Report - {config.COMPANY_NAME}</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0F1117;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <tr>
            <td>
                <!-- Header -->
                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background: linear-gradient(135deg, #1A8A7D 0%, #2DD4BF 100%); border-radius: 12px 12px 0 0; padding: 24px;">
                    <tr>
                        <td>
                            <h1 style="margin: 0; color: #FFFFFF; font-size: 24px; font-weight: 600;">
                                🏠 New Lead from Alex
                            </h1>
                            <p style="margin: 8px 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">
                                {datetime.utcnow().strftime('%B %d, %Y at %I:%M %p')} UTC
                            </p>
                        </td>
                    </tr>
                </table>

                <!-- Main Content -->
                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #161822; padding: 24px;">
                    <tr>
                        <td>
                            <!-- Lead Summary Card -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                                <tr>
                                    <td>
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                                            <tr>
                                                <td style="width: 50%;">
                                                    <p style="margin: 0 0 4px; color: #9CA3AF; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;">Customer</p>
                                                    <p style="margin: 0; color: #FFFFFF; font-size: 18px; font-weight: 600;">{lead.name or 'Unknown'}</p>
                                                </td>
                                                <td style="width: 50%; text-align: right;">
                                                    <span style="display: inline-block; background-color: {status_color}; color: #FFFFFF; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; text-transform: uppercase;">
                                                        {lead.status.replace('_', ' ').title() if lead.status else 'New'}
                                                    </span>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding-top: 16px;">
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                                            <tr>
                                                <td style="width: 33%;">
                                                    <p style="margin: 0 0 4px; color: #9CA3AF; font-size: 12px;">Phone</p>
                                                    <p style="margin: 0; color: #2DD4BF; font-size: 14px; font-weight: 500;">
                                                        <a href="tel:{lead.phone}" style="color: #2DD4BF; text-decoration: none;">{lead.phone}</a>
                                                    </p>
                                                </td>
                                                <td style="width: 33%;">
                                                    <p style="margin: 0 0 4px; color: #9CA3AF; font-size: 12px;">Source</p>
                                                    <p style="margin: 0; color: #FFFFFF; font-size: 14px;">{(lead.source or 'SMS').upper()}</p>
                                                </td>
                                                <td style="width: 33%;">
                                                    <p style="margin: 0 0 4px; color: #9CA3AF; font-size: 12px;">ZIP</p>
                                                    <p style="margin: 0; color: #FFFFFF; font-size: 14px;">{lead.zip_code or 'N/A'}</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>

                            <!-- Quick Stats -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="margin-bottom: 20px;">
                                <tr>
                                    <td style="width: 25%; padding: 8px;">
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 16px; text-align: center;">
                                            <tr>
                                                <td>
                                                    <p style="margin: 0; color: #2DD4BF; font-size: 24px; font-weight: 600;">{lead.bedrooms or '-'}</p>
                                                    <p style="margin: 4px 0 0; color: #9CA3AF; font-size: 11px;">Beds</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                    <td style="width: 25%; padding: 8px;">
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 16px; text-align: center;">
                                            <tr>
                                                <td>
                                                    <p style="margin: 0; color: #2DD4BF; font-size: 24px; font-weight: 600;">{lead.bathrooms or '-'}</p>
                                                    <p style="margin: 4px 0 0; color: #9CA3AF; font-size: 11px;">Baths</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                    <td style="width: 25%; padding: 8px;">
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 16px; text-align: center;">
                                            <tr>
                                                <td>
                                                    <p style="margin: 0; color: #2DD4BF; font-size: 24px; font-weight: 600;">{lead.sqft or '-'}</p>
                                                    <p style="margin: 4px 0 0; color: #9CA3AF; font-size: 11px;">Sq Ft</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                    <td style="width: 25%; padding: 8px;">
                                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 16px; text-align: center;">
                                            <tr>
                                                <td>
                                                    <p style="margin: 0; color: #2DD4BF; font-size: 24px; font-weight: 600;">{(lead.tier or '-').capitalize()}</p>
                                                    <p style="margin: 4px 0 0; color: #9CA3AF; font-size: 11px;">Tier</p>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>

                            <!-- Pricing -->
                            {'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 20px; margin-bottom: 20px; border-left: 4px solid #2DD4BF;"><tr><td><p style="margin: 0 0 8px; color: #9CA3AF; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px;">Estimated Pricing</p><p style="margin: 0; color: #FFFFFF; font-size: 16px;"><strong>First Visit:</strong> $' + str(int(lead.first_visit_price_min or 0)) + ' - $' + str(int(lead.first_visit_price_max or 0)) + '</p>' + ('<p style="margin: 8px 0 0; color: #FFFFFF; font-size: 16px;"><strong>Recurring:</strong> $' + str(int(lead.recurring_price_min or 0)) + ' - $' + str(int(lead.recurring_price_max or 0)) + ' per ' + (lead.desired_frequency or 'visit') + '</p>' if lead.recurring_price_min else '') + '</td></tr></table>' if lead.first_visit_price_min else ''}

                            <!-- Full Lead Report -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #1E2130; border-radius: 8px; padding: 20px;">
                                <tr>
                                    <td>
                                        <p style="margin: 0 0 16px; color: #FFFFFF; font-size: 16px; font-weight: 600;">📋 Full Lead Report</p>
                                        <pre style="margin: 0; padding: 16px; background-color: #0F1117; border-radius: 8px; color: #D1D5DB; font-family: 'Monaco', 'Menlo', monospace; font-size: 12px; line-height: 1.6; white-space: pre-wrap; word-wrap: break-word; overflow-x: auto;">{lead_report}</pre>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>

                <!-- Footer -->
                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background-color: #0F1117; border-radius: 0 0 12px 12px; padding: 20px; text-align: center;">
                    <tr>
                        <td>
                            <p style="margin: 0; color: #6B7280; font-size: 12px;">
                                Powered by Alex Agent • {config.COMPANY_NAME}
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
"""
    return html


def send_lead_report_email(lead_id: int) -> bool:
    """
    Send the lead report via email.
    
    Args:
        lead_id: The ID of the lead to send the report for
        
    Returns:
        True if email was sent successfully, False otherwise
    """
    db = get_db_session()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            print(f"[Notifications] Lead {lead_id} not found")
            return False
        
        lead_report = lead.lead_report or "No report generated yet"
        
        # Check if email is configured
        if not is_email_configured():
            print(f"\n{'='*60}")
            print("EMAIL NOT CONFIGURED - Printing lead report to console:")
            print('='*60)
            print(lead_report)
            print('='*60 + "\n")
            return False
        
        # Create email
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🏠 New Lead: {lead.name or 'Unknown'} - {lead.cleaning_type or 'Cleaning'}"
        msg["From"] = config.SMTP_FROM_EMAIL
        msg["To"] = config.OWNER_EMAIL
        
        # Plain text version
        text_content = f"""
New Lead Report from Alex
{'='*50}

Customer: {lead.name or 'Unknown'}
Phone: {lead.phone}
Source: {lead.source}
Status: {lead.status}

{lead_report}

---
Powered by Alex Agent
{config.COMPANY_NAME}
"""
        
        # HTML version
        html_content = generate_email_html(lead, lead_report)
        
        # Attach both versions
        msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))
        
        # Send email
        try:
            with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
                server.starttls()
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
                server.send_message(msg)
            
            print(f"[Notifications] Lead report sent to {config.OWNER_EMAIL}")
            
            # Update lead with sent timestamp
            update_lead(lead_id, report_sent_at=datetime.utcnow())
            
            return True
            
        except smtplib.SMTPException as e:
            print(f"[Notifications] SMTP Error: {e}")
            # Fall back to console
            print(f"\n{'='*60}")
            print("EMAIL FAILED - Printing lead report to console:")
            print('='*60)
            print(lead_report)
            print('='*60 + "\n")
            return False
            
    finally:
        db.close()


def notify_lead_complete(lead_id: int, lead_report: str) -> bool:
    """
    Notify the owner that a lead intake is complete.
    Called automatically when Alex finishes a conversation.
    
    Args:
        lead_id: The ID of the completed lead
        lead_report: The generated lead report
        
    Returns:
        True if notification was sent successfully
    """
    print(f"[Notifications] Lead {lead_id} completed, sending notification...")
    return send_lead_report_email(lead_id)


if __name__ == "__main__":
    # Test email configuration
    print("Email Configuration Status:")
    print(f"  Configured: {is_email_configured()}")
    print(f"  SMTP Host: {config.SMTP_HOST}")
    print(f"  SMTP Port: {config.SMTP_PORT}")
    print(f"  SMTP User: {config.SMTP_USER[:4]}..." if config.SMTP_USER else "  SMTP User: Not set")
    print(f"  Owner Email: {config.OWNER_EMAIL}")
