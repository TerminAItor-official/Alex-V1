"""
Alex Agent Configuration - CleanOS
===================================
This is the ONLY file you need to customize to use Alex for your cleaning business.
All business-specific settings are defined here.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# =============================================================================
# COMPANY INFORMATION
# =============================================================================

COMPANY_NAME = "Cleaning Pittsburgh Homes LLC"
COMPANY_PHONE = "(412) 519-4654"
COMPANY_WEBSITE = "cleaningpittsburghhomes.com"
COMPANY_EMAIL = "www.cleaningpittsburghhomes@gmail.com"

# Owner details (for handoff messages)
OWNER_NAME = "Ryan"
OWNER_EMAIL = "www.cleaningpittsburghhomes@gmail.com"

# Business history
YEARS_IN_BUSINESS = 5
GOOGLE_RATING = "5-star"

# =============================================================================
# SERVICE AREA
# =============================================================================

SERVICE_AREA_DESCRIPTION = "Pittsburgh PA and surrounding areas within 25-mile radius, all of Allegheny County"

# Pittsburgh city ZIPs (15201-15244)
PITTSBURGH_CITY_ZIPS = [str(z) for z in range(15201, 15245)]

# Allegheny County suburb ZIPs
ALLEGHENY_SUBURB_ZIPS = [
    "15014", "15015", "15017", "15018", "15020", "15024", "15025", "15028",
    "15030", "15031", "15032", "15034", "15035", "15037", "15044", "15045",
    "15046", "15047", "15049", "15051", "15056", "15064", "15065", "15071",
    "15075", "15076", "15082", "15084", "15086", "15090", "15091", "15095",
    "15096", "15101", "15102", "15104", "15106", "15108", "15110", "15112",
    "15116", "15120", "15122", "15123", "15126", "15127", "15129", "15131",
    "15132", "15133", "15134", "15135", "15136", "15137", "15139", "15140",
    "15142", "15143", "15144", "15145", "15146", "15147", "15148"
]

# Combined service area
SERVICE_AREA_ZIPS = set(PITTSBURGH_CITY_ZIPS + ALLEGHENY_SUBURB_ZIPS)

# =============================================================================
# PRICING STRUCTURE
# =============================================================================

PRICING = {
    "standard": {
        "small": {"min": 150, "max": 225},
        "medium": {"min": 200, "max": 275},
        "large": {"min": 375, "max": 450}
    },
    "deep": {
        "small": {"min": 250, "max": 325},
        "medium": {"min": 300, "max": 375},
        "large": {"min": 450, "max": 500}
    },
    "recurring": {
        "small": {"min": 150, "max": 185},
        "medium": {"min": 250, "max": 325},
        "large": {"min": 400, "max": 450}
    },
    "move_in_out": {
        "apartment": {"min": 250, "max": 400},
        "house": {"min": 400, "max": 800}
    },
    "post_construction": {
        "light_per_sqft": {"min": 0.30, "max": 0.50},
        "heavy_per_sqft": {"min": 0.50, "max": 0.75},
        "typical_home": {"min": 800, "max": 2500}
    },
    "commercial": {
        "small_office": {"min": 400, "max": 1200, "note": "per month, <3,000 sqft"},
        "medium_office": {"min": 1200, "max": 3000, "note": "per month"}
    }
}

ADD_ONS = {
    "oven_cleaning": 45,
    "refrigerator_cleaning": 45,
    "window_cleaning": {"min": 5, "max": 10, "unit": "per window"},
    "inside_cabinets": "on request"
}

# Home size tiers
HOME_TIERS = {
    "small": {
        "bedrooms": "1-3",
        "bathrooms": "1-2",
        "sqft": "800-1,200"
    },
    "medium": {
        "bedrooms": "3-5",
        "bathrooms": "2-4",
        "sqft": "1,200-2,200"
    },
    "large": {
        "bedrooms": "4-6",
        "bathrooms": "3-5",
        "sqft": "2,200-3,500"
    }
}

# =============================================================================
# BUSINESS POLICIES
# =============================================================================

CANCELLATION_NOTICE = "24 hours"
BRING_OWN_SUPPLIES = True
ECO_FRIENDLY = True
LICENSED_INSURED = True

# =============================================================================
# API CONFIGURATION (from environment variables)
# =============================================================================

# OpenRouter API (OpenAI-compatible)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
AI_MODEL = os.getenv("AI_MODEL", "openai/gpt-4o-mini")

# Twilio
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "")

# SMTP for email notifications
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", SMTP_USER)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///alex_agent.db")

# Application
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
PORT = int(os.getenv("PORT", "8000"))

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def is_in_service_area(zip_code: str) -> bool:
    """Check if a ZIP code is within our service area."""
    return zip_code.strip() in SERVICE_AREA_ZIPS

def get_home_tier(bedrooms: int, bathrooms: int, sqft: int) -> str:
    """Determine the home size tier based on specs."""
    if bedrooms <= 3 and bathrooms <= 2 and sqft <= 1200:
        return "small"
    elif bedrooms <= 5 and bathrooms <= 4 and sqft <= 2200:
        return "medium"
    else:
        return "large"

def get_price_range(cleaning_type: str, tier: str) -> dict:
    """Get the price range for a specific cleaning type and tier."""
    if cleaning_type in PRICING:
        if tier in PRICING[cleaning_type]:
            return PRICING[cleaning_type][tier]
    return {"min": 0, "max": 0}

def format_price_range(price_dict: dict) -> str:
    """Format a price range dictionary as a string."""
    if "min" in price_dict and "max" in price_dict:
        return f"${price_dict['min']} - ${price_dict['max']}"
    return "Price on request"
