# 🏠 Alex Agent

**AI-Powered Lead Intake System for Cleaning Businesses**

Alex is an intelligent AI agent that handles customer conversations via text message, qualifies leads, provides pricing estimates, and sends detailed lead reports to business owners. Built for cleaning businesses, designed to become a SaaS product (CleanOS).

![Dashboard Preview](https://www.buildnow.ai/assets/hero-dashboard-new-DBuWGXUi.jpg)

## ✨ Features

- **Natural Conversations**: Alex chats like a real person, not a scripted bot
- **Smart Lead Qualification**: Collects all info needed for quotes
- **Dynamic Pricing**: Provides accurate ranges based on home size and service type
- **Service Area Validation**: Checks ZIP codes, flags out-of-area leads
- **Multi-Channel**: SMS (Twilio), web forms, social media leads
- **Beautiful Dashboard**: Dark-themed, mobile-responsive lead management
- **Email Notifications**: Automatic lead reports to the business owner
- **Easy Customization**: Change `config.py` to use for any cleaning business

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd alex_agent
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` with your credentials:

```env
# Required: OpenRouter API key
OPENROUTER_API_KEY=your_openrouter_key

# Optional: Twilio for SMS
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=+1234567890

# Optional: Email notifications
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Test Script

```bash
# Run automated conversation test
python test_alex.py

# Or interactive mode
python test_alex.py -i
```

### 5. Start the Server

```bash
# Development
python app.py

# Production
gunicorn --bind 0.0.0.0:8000 app:app
```

Visit `http://localhost:8000` to see the dashboard.

## 📱 Connecting Twilio

1. Create a Twilio account at [twilio.com](https://www.twilio.com/)
2. Buy a phone number with SMS capability
3. Add your credentials to `.env`
4. Set your webhook URL in Twilio:
   - **Webhook URL**: `https://your-domain.com/sms/incoming`
   - **Method**: POST

### Testing Twilio Locally

Use [ngrok](https://ngrok.com/) to expose your local server:

```bash
ngrok http 8000
```

Then set the ngrok URL as your Twilio webhook.

## 🌐 Web Form Integration

Add this to your website to capture leads:

```html
<form id="contactForm">
  <input type="text" name="name" placeholder="Your Name" required>
  <input type="tel" name="phone" placeholder="Phone Number" required>
  <input type="email" name="email" placeholder="Email (optional)">
  <textarea name="message" placeholder="What service do you need?"></textarea>
  <button type="submit">Get a Quote</button>
</form>

<script>
document.getElementById('contactForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  
  const response = await fetch('https://your-domain.com/api/lead', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(Object.fromEntries(formData))
  });
  
  const data = await response.json();
  if (data.success) {
    alert('Thanks! We\'ll text you shortly.');
  }
});
</script>
```

## 📧 Email Notifications

Alex automatically emails lead reports to the business owner when a lead is qualified.

### Gmail Setup

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password: [Google App Passwords](https://myaccount.google.com/apppasswords)
3. Add to `.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

## 🐳 Docker Deployment

### Build and Run

```bash
docker build -t alex-agent .
docker run -d -p 8000:8000 --env-file .env alex-agent
```

### Docker Compose

```yaml
version: '3.8'
services:
  alex-agent:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    volumes:
      - ./data:/app/data
    restart: unless-stopped
```

## 🚂 Railway Deployment

1. Push your code to GitHub
2. Connect your repo to [Railway](https://railway.app/)
3. Add environment variables in Railway dashboard
4. Deploy!

Railway will automatically detect the Dockerfile and deploy.

## 🛠️ Customization for Other Businesses

Alex is designed to be easily customized. To use for a different cleaning business:

### 1. Edit `config.py`

```python
# Company Information
COMPANY_NAME = "Your Cleaning Company"
COMPANY_PHONE = "(555) 123-4567"
COMPANY_WEBSITE = "yourcompany.com"
COMPANY_EMAIL = "info@yourcompany.com"

# Owner details
OWNER_NAME = "Your Name"
OWNER_EMAIL = "owner@yourcompany.com"

# Service Area
SERVICE_AREA_DESCRIPTION = "Your City and surrounding areas"
SERVICE_AREA_ZIPS = {"12345", "12346", "12347"}

# Pricing (adjust to your rates)
PRICING = {
    "standard": {
        "small": {"min": 100, "max": 150},
        # ...
    }
}
```

### 2. Customize `system_prompt.txt` (Optional)

The system prompt uses template variables from config:
- `{company_name}` - Your company name
- `{handoff_name}` - Owner's name for handoffs
- `{service_area}` - Service area description

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/sms/incoming` | POST | Twilio SMS webhook |
| `/api/lead` | POST | Web form submissions |
| `/api/social-lead` | POST | Social media leads |
| `/api/chat` | POST | Direct chat API |
| `/` | GET | Dashboard |
| `/lead/<id>` | GET | Lead detail page |
| `/lead/<id>/report` | POST | Generate lead report |
| `/lead/<id>/send-report` | POST | Email report to owner |
| `/lead/<id>/status` | POST | Update lead status |
| `/health` | GET | Health check |

## 🔒 Security Notes

- Never commit `.env` to version control
- Use strong `SECRET_KEY` in production
- Enable HTTPS in production
- Validate Twilio webhook signatures in production

## 📝 License

MIT License - feel free to use for your business!

---

Built with ❤️ for cleaning businesses everywhere.

**Questions?** Open an issue or reach out!
