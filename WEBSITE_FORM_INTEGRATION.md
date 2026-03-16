# Website Contact Form Integration Guide

## Overview

This guide will help you add a contact form to your cleaningpittsburghhomes.com website that integrates with Alex Agent. When customers submit the form, Alex will automatically send them an SMS to start the conversation.

---

## How It Works

1. Customer fills out the contact form on your website
2. Form data is sent to Alex Agent's API
3. Alex automatically texts the customer to begin the conversation
4. You get notified of new leads while Alex handles the initial outreach

---

## Ready-to-Use Prompt

**Copy and paste this prompt into your website's Deep Agent conversation:**

```
Add a contact form to my website that collects customer information for cleaning service quotes. The form should:

1. Have these fields:
   - Name (required)
   - Phone Number (required)
   - Email (required)
   - ZIP Code (required)
   - Number of Bedrooms
   - Number of Bathrooms
   - Square Footage
   - Service Type (dropdown with options: Standard Cleaning, Deep Cleaning, Move-In/Move-Out, Post-Construction, Other)
   - Message/Questions (text area)

2. On form submission, send a POST request to this API endpoint:
   POST https://YOUR-RAILWAY-URL.railway.app/api/lead

3. Send the data as JSON in this format:
   {
     "name": "customer name",
     "phone": "phone number",
     "email": "email address",
     "zip": "ZIP code",
     "bedrooms": "number of bedrooms",
     "bathrooms": "number of bathrooms",
     "sqft": "square footage",
     "service_type": "type of cleaning needed",
     "message": "customer's message/questions"
   }

4. After successful submission, show a confirmation message like: "Thank you! We'll text you shortly to discuss your cleaning needs."

5. Style the form to match the existing website design.
```

---

## API Details

### Endpoint
```
POST /api/lead
```

### Expected JSON Format
```json
{
  "name": "customer name",
  "phone": "phone number",
  "email": "email address",
  "zip": "ZIP code",
  "bedrooms": "number of bedrooms",
  "bathrooms": "number of bathrooms",
  "sqft": "square footage",
  "service_type": "type of cleaning needed",
  "message": "customer's message/questions"
}
```

### Required Fields
- `name` - Customer's full name
- `phone` - Phone number (Alex will text this number)
- `email` - Email address

### Optional Fields
- `zip` - ZIP code for service area
- `bedrooms` - Number of bedrooms
- `bathrooms` - Number of bathrooms
- `sqft` - Square footage of home
- `service_type` - Type of cleaning service
- `message` - Any questions or notes from customer

---

## Recommended Form Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| Name | Text | ✅ Yes | Full name |
| Phone | Tel | ✅ Yes | Alex texts this number |
| Email | Email | ✅ Yes | For follow-up |
| ZIP Code | Text | ✅ Yes | Service area check |
| Bedrooms | Number/Dropdown | No | For pricing estimate |
| Bathrooms | Number/Dropdown | No | For pricing estimate |
| Square Footage | Number | No | For pricing estimate |
| Service Type | Dropdown | No | Standard, Deep, Move-In/Out, etc. |
| Message | Textarea | No | Questions or special requests |

---

## Important: Update the API URL

⚠️ **Before the form will work, you need to replace the placeholder URL with your actual Railway deployment URL.**

In the prompt above, replace:
```
https://YOUR-RAILWAY-URL.railway.app/api/lead
```

With your actual deployed URL, for example:
```
https://alex-agent-production.up.railway.app/api/lead
```

You'll get this URL after deploying Alex Agent to Railway.

---

## What Happens After Submission

1. ✅ Form data is received by Alex Agent
2. ✅ Alex sends an SMS to the customer's phone number
3. ✅ Customer can reply to start a conversation with Alex
4. ✅ Alex qualifies the lead and gathers more details
5. ✅ You get notified when a lead is ready for follow-up

---

## Testing the Form

After adding the form:
1. Submit a test entry with your own phone number
2. You should receive an SMS from Alex within seconds
3. Reply to test the conversation flow
4. Check that the lead appears in your system
