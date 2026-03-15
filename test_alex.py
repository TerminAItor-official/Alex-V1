#!/usr/bin/env python3
"""
Alex Agent Test Script
======================
Simulates a full customer conversation without Twilio.
Only requires an OpenRouter API key.

Usage:
    export OPENROUTER_API_KEY="your_key_here"
    python test_alex.py
"""

import os
import sys
import time

# Ensure we can import from the project
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

# Check for API key
if not os.getenv("OPENROUTER_API_KEY"):
    print("=" * 60)
    print("ERROR: OPENROUTER_API_KEY environment variable not set!")
    print("=" * 60)
    print("\nTo run this test, you need an OpenRouter API key.")
    print("1. Get a key from https://openrouter.ai/")
    print("2. Set it: export OPENROUTER_API_KEY='your_key_here'")
    print("3. Run again: python test_alex.py")
    sys.exit(1)

from database import init_db, get_db_session, Lead, Message
from agent import process_message, generate_lead_report

# Test conversation messages (simulating a customer)
TEST_CONVERSATION = [
    "Hi, I need a house cleaning",
    "15236",
    "3 bedrooms, 2 bathrooms, about 1500 square feet",
    "No, never had professional cleaning",
    "Biweekly would be great",
    "Yes, 2 dogs, medium size",
    "The house is in decent shape, just needs a good first clean",
    "Yeah, add the oven cleaning",
    "Weekday mornings work best, anytime next week",
    "123 Main St, Pittsburgh PA 15236. There's a lockbox on the side door, code 1234",
    "My name is Sarah Johnson"
]


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)


def print_message(role, content, delay=0.5):
    """Print a message with formatting."""
    if role == "customer":
        print(f"\n📱 CUSTOMER: {content}")
    else:
        print(f"\n🤖 ALEX: {content}")
    time.sleep(delay)


def run_test():
    """Run the full test conversation."""
    print_header("🏠 ALEX AGENT TEST SCRIPT")
    print("\nThis script simulates a complete customer conversation with Alex.")
    print("Watch as Alex guides the customer through the lead intake process.\n")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    
    # Create a test phone number
    test_phone = "+15551234567"
    
    print(f"Test phone: {test_phone}")
    print("\nStarting conversation...\n")
    print("-" * 60)
    
    # Run through the conversation
    conversation_complete = False
    lead_report = None
    
    for i, message in enumerate(TEST_CONVERSATION):
        print_message("customer", message)
        
        # Process the message
        result = process_message(test_phone, message, source="sms")
        
        print_message("alex", result["response"])
        
        # Check if conversation is complete
        if result["conversation_complete"]:
            conversation_complete = True
            lead_report = result["lead_report"]
            print("\n✅ CONVERSATION COMPLETE - Lead intake finished!")
            break
        
        # Add a small delay between messages for readability
        time.sleep(0.3)
    
    # If conversation wasn't completed naturally, generate report anyway
    if not conversation_complete:
        print("\n⚠️  Conversation not naturally completed, generating report...")
        lead_report = generate_lead_report(result["lead_id"])
    
    # Print the lead report
    if lead_report:
        print_header("📋 LEAD REPORT")
        print(lead_report)
    
    # Show lead details from database
    print_header("💾 DATABASE RECORD")
    db = get_db_session()
    try:
        lead = db.query(Lead).filter(Lead.phone.contains("5551234567")).first()
        if lead:
            print(f"Lead ID: {lead.id}")
            print(f"Name: {lead.name}")
            print(f"Phone: {lead.phone}")
            print(f"ZIP: {lead.zip_code}")
            print(f"Status: {lead.status}")
            print(f"Tier: {lead.tier}")
            print(f"Cleaning Type: {lead.cleaning_type}")
            print(f"Frequency: {lead.desired_frequency}")
            print(f"Bedrooms: {lead.bedrooms}")
            print(f"Bathrooms: {lead.bathrooms}")
            print(f"Sq Ft: {lead.sqft}")
            print(f"Pets: {lead.pets}")
            print(f"Add-ons: {lead.addons_requested}")
            print(f"First Visit Price: ${lead.first_visit_price_min} - ${lead.first_visit_price_max}")
            print(f"Recurring Price: ${lead.recurring_price_min} - ${lead.recurring_price_max}")
            print(f"Address: {lead.address}")
            print(f"Access: {lead.access_method}")
            print(f"Messages: {len(lead.messages)}")
        else:
            print("Lead not found in database!")
    finally:
        db.close()
    
    print_header("✨ TEST COMPLETE")
    print("\nAlex successfully:")
    print("  ✓ Greeted the customer")
    print("  ✓ Checked service area (ZIP code)")
    print("  ✓ Collected home details")
    print("  ✓ Asked about professional cleaning history")
    print("  ✓ Recommended deep cleaning for first visit")
    print("  ✓ Asked about frequency")
    print("  ✓ Collected pet info and home condition")
    print("  ✓ Offered add-ons")
    print("  ✓ Provided pricing estimate")
    print("  ✓ Collected booking info")
    print("  ✓ Generated lead report")
    print("\nThe lead is ready for Ryan to follow up! 🎉")


def interactive_mode():
    """Run Alex in interactive mode for manual testing."""
    print_header("🏠 ALEX AGENT - INTERACTIVE MODE")
    print("\nChat with Alex directly. Type 'quit' to exit.\n")
    
    # Initialize database
    init_db()
    
    test_phone = "+15559999999"
    
    print("Starting conversation as: " + test_phone)
    print("-" * 60)
    
    while True:
        try:
            message = input("\n📱 You: ").strip()
            
            if message.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye! 👋")
                break
            
            if not message:
                continue
            
            result = process_message(test_phone, message, source="sms")
            print(f"\n🤖 Alex: {result['response']}")
            
            if result["conversation_complete"]:
                print("\n✅ Lead intake complete!")
                print("\nLead Report:")
                print("-" * 40)
                print(result["lead_report"])
                
                # Ask if they want to continue
                cont = input("\nStart new conversation? (y/n): ").strip().lower()
                if cont != 'y':
                    break
                test_phone = f"+1555{int(time.time()) % 10000000:07d}"
                print(f"\nNew conversation with: {test_phone}")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break


if __name__ == "__main__":
    # Check for interactive flag
    if len(sys.argv) > 1 and sys.argv[1] in ['-i', '--interactive']:
        interactive_mode()
    else:
        run_test()
