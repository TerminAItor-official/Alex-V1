"""
Alex Agent - AI Conversation Engine
====================================
Manages conversations with customers using OpenRouter API.
Detects lead completion and extracts lead reports.
"""

import os
import re
from datetime import datetime
from openai import OpenAI

import config
from database import (
    get_db_session, Lead, Message, LeadStatus,
    get_or_create_lead, add_message, get_conversation_history, update_lead
)

# Initialize OpenAI client with OpenRouter
client = OpenAI(
    base_url=config.OPENROUTER_BASE_URL,
    api_key=config.OPENROUTER_API_KEY
)


def load_system_prompt() -> str:
    """Load and populate the system prompt template."""
    prompt_path = os.path.join(os.path.dirname(__file__), "system_prompt.txt")
    
    with open(prompt_path, "r") as f:
        template = f.read()
    
    # Replace template variables with config values
    prompt = template.format(
        company_name=config.COMPANY_NAME,
        handoff_name=config.OWNER_NAME,
        company_phone=config.COMPANY_PHONE,
        company_website=config.COMPANY_WEBSITE,
        service_area=config.SERVICE_AREA_DESCRIPTION,
        years_in_business=config.YEARS_IN_BUSINESS,
        google_rating=config.GOOGLE_RATING
    )
    
    return prompt


def build_conversation_messages(lead_id: int, new_message: str = None) -> list:
    """Build the messages array for the OpenAI API call."""
    messages = []
    
    # Add system prompt
    system_prompt = load_system_prompt()
    messages.append({
        "role": "system",
        "content": system_prompt
    })
    
    # Get conversation history
    history = get_conversation_history(lead_id)
    
    for msg in history:
        role = "user" if msg["role"] == "customer" else "assistant"
        messages.append({
            "role": role,
            "content": msg["content"]
        })
    
    # Add new message if provided
    if new_message:
        messages.append({
            "role": "user",
            "content": new_message
        })
    
    return messages


def extract_lead_report(response: str) -> tuple:
    """
    Extract lead report from response if present.
    Returns (customer_message, lead_report) tuple.
    """
    # Check if response contains a lead report
    report_marker = "=== NEW LEAD REPORT ==="
    end_marker = "========================="
    
    if report_marker in response:
        # Split the response
        parts = response.split(report_marker)
        customer_message = parts[0].strip()
        
        # Extract the report
        report_section = report_marker + parts[1]
        if end_marker in report_section:
            report_end = report_section.rfind(end_marker) + len(end_marker)
            lead_report = report_section[:report_end]
        else:
            lead_report = report_section
        
        return customer_message, lead_report.strip()
    
    return response, None


def parse_lead_report(report: str) -> dict:
    """Parse the lead report text into a dictionary of fields."""
    fields = {}
    
    # Extract name
    name_match = re.search(r"Name:\s*(.+?)(?:\n|$)", report)
    if name_match:
        fields["name"] = name_match.group(1).strip()
    
    # Extract email
    email_match = re.search(r"Email:\s*(.+?)(?:\n|$)", report)
    if email_match:
        email = email_match.group(1).strip()
        if email and email.lower() not in ["n/a", "not provided", "none", ""]:
            fields["email"] = email
    
    # Extract address
    address_match = re.search(r"Address:\s*(.+?)(?:\n|$)", report)
    if address_match:
        fields["address"] = address_match.group(1).strip()
    
    # Extract ZIP
    zip_match = re.search(r"ZIP:\s*(\d{5})", report)
    if zip_match:
        fields["zip_code"] = zip_match.group(1)
    
    # Extract bedrooms
    bed_match = re.search(r"Bedrooms:\s*(\d+)", report)
    if bed_match:
        fields["bedrooms"] = int(bed_match.group(1))
    
    # Extract bathrooms
    bath_match = re.search(r"Bathrooms:\s*(\d+)", report)
    if bath_match:
        fields["bathrooms"] = int(bath_match.group(1))
    
    # Extract sqft
    sqft_match = re.search(r"Sq Ft:\s*~?(\d[\d,]*)", report)
    if sqft_match:
        fields["sqft"] = int(sqft_match.group(1).replace(",", ""))
    
    # Extract tier
    tier_match = re.search(r"Tier:\s*(Small|Medium|Large)", report, re.IGNORECASE)
    if tier_match:
        fields["tier"] = tier_match.group(1).lower()
    
    # Extract cleaning type
    type_match = re.search(r"Cleaning Type:\s*(.+?)(?:\n|$)", report)
    if type_match:
        cleaning_type = type_match.group(1).strip().lower()
        if "deep" in cleaning_type:
            fields["cleaning_type"] = "deep"
        elif "move" in cleaning_type:
            fields["cleaning_type"] = "move_in_out"
        elif "construction" in cleaning_type:
            fields["cleaning_type"] = "post_construction"
        elif "commercial" in cleaning_type:
            fields["cleaning_type"] = "commercial"
        else:
            fields["cleaning_type"] = "standard"
    
    # Extract professional cleaning history
    pro_clean_match = re.search(r"Professional Cleaning Before:\s*(Yes|No)", report, re.IGNORECASE)
    if pro_clean_match:
        fields["had_professional_cleaning"] = pro_clean_match.group(1).lower() == "yes"
    
    # Extract last professional clean
    last_clean_match = re.search(r"Last Professional Clean:\s*(.+?)(?:\n|$)", report)
    if last_clean_match:
        fields["last_professional_clean"] = last_clean_match.group(1).strip()
    
    # Extract first visit recommendation
    first_visit_match = re.search(r"First Visit Recommendation:\s*(.+?)(?:\n|$)", report)
    if first_visit_match:
        recommendation = first_visit_match.group(1).strip().lower()
        if "deep" in recommendation:
            fields["first_visit_recommendation"] = "deep"
        else:
            fields["first_visit_recommendation"] = "standard"
    
    # Extract frequency
    freq_match = re.search(r"Desired Frequency:\s*(.+?)(?:\n|$)", report)
    if freq_match:
        freq = freq_match.group(1).strip().lower()
        if "weekly" in freq and "bi" not in freq:
            fields["desired_frequency"] = "weekly"
        elif "biweekly" in freq or "bi-weekly" in freq:
            fields["desired_frequency"] = "biweekly"
        elif "3 week" in freq or "three week" in freq:
            fields["desired_frequency"] = "every_3_weeks"
        elif "monthly" in freq:
            fields["desired_frequency"] = "monthly"
        else:
            fields["desired_frequency"] = "one-time"
    
    # Extract pets
    pets_match = re.search(r"Pets:\s*(.+?)(?:\n|$)", report)
    if pets_match:
        fields["pets"] = pets_match.group(1).strip()
    
    # Extract home condition
    condition_match = re.search(r"Home Condition:\s*(.+?)(?:\n|$)", report)
    if condition_match:
        fields["home_condition"] = condition_match.group(1).strip()
    
    # Extract special concerns
    concerns_match = re.search(r"Special Concerns:\s*(.+?)(?:\n|$)", report)
    if concerns_match:
        fields["special_concerns"] = concerns_match.group(1).strip()
    
    # Extract add-ons
    addons_match = re.search(r"--- ADD-ONS REQUESTED ---\n(.+?)(?:\n---|$)", report, re.DOTALL)
    if addons_match:
        fields["addons_requested"] = addons_match.group(1).strip()
    
    # Extract pricing
    first_price_match = re.search(r"First Visit Ballpark:\s*\$?([\d,]+)\s*-\s*\$?([\d,]+)", report)
    if first_price_match:
        fields["first_visit_price_min"] = float(first_price_match.group(1).replace(",", ""))
        fields["first_visit_price_max"] = float(first_price_match.group(2).replace(",", ""))
    
    recurring_match = re.search(r"Recurring Ballpark:\s*\$?([\d,]+)\s*-\s*\$?([\d,]+)", report)
    if recurring_match:
        fields["recurring_price_min"] = float(recurring_match.group(1).replace(",", ""))
        fields["recurring_price_max"] = float(recurring_match.group(2).replace(",", ""))
    
    addons_total_match = re.search(r"Add-Ons Total:\s*\$?([\d,]+)", report)
    if addons_total_match:
        fields["addons_total"] = float(addons_total_match.group(1).replace(",", ""))
    
    # Extract booking info
    datetime_match = re.search(r"Preferred Date/Time:\s*(.+?)(?:\n|$)", report)
    if datetime_match:
        fields["preferred_datetime"] = datetime_match.group(1).strip()
    
    access_match = re.search(r"Access Method:\s*(.+?)(?:\n|$)", report)
    if access_match:
        fields["access_method"] = access_match.group(1).strip()
    
    contact_match = re.search(r"Best Contact Method:\s*(.+?)(?:\n|$)", report)
    if contact_match:
        fields["best_contact_method"] = contact_match.group(1).strip()
    
    # Extract notes
    notes_match = re.search(r"--- NOTES ---\n(.+?)(?:\n---|$)", report, re.DOTALL)
    if notes_match:
        fields["notes"] = notes_match.group(1).strip()
    
    # Extract questions for owner
    questions_match = re.search(r"--- QUESTIONS FOR OWNER ---\n(.+?)(?:\n===|$)", report, re.DOTALL)
    if questions_match:
        fields["questions_for_owner"] = questions_match.group(1).strip()
    
    # Check service area status
    status_match = re.search(r"Status:\s*(IN_AREA|OUT_OF_AREA)", report)
    if status_match:
        if status_match.group(1) == "OUT_OF_AREA":
            fields["in_service_area"] = False
            fields["status"] = LeadStatus.OUT_OF_AREA.value
    
    return fields


def process_message(phone: str, message: str, source: str = "sms") -> dict:
    """
    Process an incoming message from a customer.
    
    Args:
        phone: Customer's phone number
        message: The message content
        source: Message source (sms, web, social)
    
    Returns:
        dict with 'response', 'lead_id', 'conversation_complete', 'lead_report'
    """
    # Get or create lead
    lead, created = get_or_create_lead(phone, source)
    
    if created:
        print(f"[Agent] Created new lead {lead.id} for {phone}")
    else:
        print(f"[Agent] Found existing lead {lead.id} for {phone}")
    
    # Save the customer message
    add_message(lead.id, "customer", message, source)
    
    # Update lead status to in_progress if it was new
    if lead.status == LeadStatus.NEW.value:
        update_lead(lead.id, status=LeadStatus.IN_PROGRESS.value)
    
    # Build conversation messages for API
    messages = build_conversation_messages(lead.id)
    
    # Call OpenRouter API
    try:
        response = client.chat.completions.create(
            model=config.AI_MODEL,
            messages=messages,
            max_tokens=1500,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        
    except Exception as e:
        print(f"[Agent] API Error: {e}")
        ai_response = "I'm having trouble connecting right now. Please try again in a moment, or call us directly!"
    
    # Check for lead report in response
    customer_message, lead_report = extract_lead_report(ai_response)
    
    # Save the assistant response (just the customer-facing part)
    add_message(lead.id, "assistant", customer_message, source)
    
    result = {
        "response": customer_message,
        "lead_id": lead.id,
        "conversation_complete": False,
        "lead_report": None
    }
    
    # If we got a lead report, process it
    if lead_report:
        print(f"[Agent] Lead report detected for lead {lead.id}")
        
        # Parse the report and update lead
        parsed_fields = parse_lead_report(lead_report)
        parsed_fields["lead_report"] = lead_report
        parsed_fields["conversation_complete"] = True
        parsed_fields["status"] = parsed_fields.get("status", LeadStatus.QUALIFIED.value)
        
        update_lead(lead.id, **parsed_fields)
        
        result["conversation_complete"] = True
        result["lead_report"] = lead_report
    
    return result


def generate_lead_report(lead_id: int) -> str:
    """Generate a lead report on demand for a specific lead."""
    db = get_db_session()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            return None
        
        # If we already have a report, return it
        if lead.lead_report:
            return lead.lead_report
        
        # Generate a report from the lead data
        report = f"""=== NEW LEAD REPORT ===
Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}
Lead Source: {lead.source.upper() if lead.source else 'SMS'}
Status: {'OUT_OF_AREA' if not lead.in_service_area else 'IN_AREA'}

--- CONTACT INFO ---
Name: {lead.name or 'Not provided'}
Phone: {lead.phone}
Email: {lead.email or 'Not provided'}
Address: {lead.address or 'Not provided'}
ZIP: {lead.zip_code or 'Not provided'}

--- HOME DETAILS ---
Bedrooms: {lead.bedrooms or 'Not provided'}
Bathrooms: {lead.bathrooms or 'Not provided'}
Sq Ft: {lead.sqft or 'Not provided'}
Tier: {(lead.tier or 'Unknown').capitalize()}

--- SERVICE DETAILS ---
Cleaning Type: {(lead.cleaning_type or 'Unknown').replace('_', ' ').title()}
Professional Cleaning Before: {'Yes' if lead.had_professional_cleaning else 'No' if lead.had_professional_cleaning is not None else 'Not asked'}
Last Professional Clean: {lead.last_professional_clean or 'N/A'}
First Visit Recommendation: {(lead.first_visit_recommendation or 'Not determined').capitalize()}
Desired Frequency: {(lead.desired_frequency or 'Not specified').replace('_', ' ').title()}

--- VARIABLES ---
Pets: {lead.pets or 'None mentioned'}
Home Condition: {lead.home_condition or 'Not assessed'}
Special Concerns: {lead.special_concerns or 'None'}

--- ADD-ONS REQUESTED ---
{lead.addons_requested or 'None'}

--- PRICING ---
First Visit Ballpark: ${lead.first_visit_price_min or 0} - ${lead.first_visit_price_max or 0}
Recurring Ballpark: ${lead.recurring_price_min or 0} - ${lead.recurring_price_max or 0} per {lead.desired_frequency or 'visit'}
Add-Ons Total: ${lead.addons_total or 0}

--- BOOKING ---
Preferred Date/Time: {lead.preferred_datetime or 'Not specified'}
Access Method: {lead.access_method or 'Not specified'}
Best Contact Method: {lead.best_contact_method or 'Phone/Text'}

--- NOTES ---
{lead.notes or 'No additional notes'}

--- QUESTIONS FOR OWNER ---
{lead.questions_for_owner or 'None'}
========================="""
        
        # Save the generated report
        update_lead(lead_id, lead_report=report)
        
        return report
        
    finally:
        db.close()


def get_lead_with_messages(lead_id: int) -> dict:
    """Get a lead with all its messages."""
    db = get_db_session()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            return None
        
        lead_dict = lead.to_dict()
        lead_dict["messages"] = [msg.to_dict() for msg in lead.messages]
        
        return lead_dict
    finally:
        db.close()


if __name__ == "__main__":
    # Quick test
    print("System prompt loaded successfully:")
    print("-" * 50)
    prompt = load_system_prompt()
    print(prompt[:500] + "...")
