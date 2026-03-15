"""
Alex Agent Database Models
==========================
SQLAlchemy models for leads and conversation history.
Designed for SQLite with easy PostgreSQL migration.
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import enum

from config import DATABASE_URL

Base = declarative_base()

# =============================================================================
# ENUMS
# =============================================================================

class LeadStatus(enum.Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    QUALIFIED = "qualified"
    HANDED_OFF = "handed_off"
    BOOKED = "booked"
    LOST = "lost"
    OUT_OF_AREA = "out_of_area"

class LeadSource(enum.Enum):
    SMS = "sms"
    WEB_FORM = "web_form"
    SOCIAL_MEDIA = "social_media"
    OTHER = "other"

class CleaningType(enum.Enum):
    STANDARD = "standard"
    DEEP = "deep"
    MOVE_IN_OUT = "move_in_out"
    POST_CONSTRUCTION = "post_construction"
    COMMERCIAL = "commercial"
    UNKNOWN = "unknown"

class MessageRole(enum.Enum):
    CUSTOMER = "customer"
    ASSISTANT = "assistant"
    SYSTEM = "system"

# =============================================================================
# MODELS
# =============================================================================

class Lead(Base):
    """Lead model containing all customer and service information."""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status tracking
    status = Column(String(50), default=LeadStatus.NEW.value)
    source = Column(String(50), default=LeadSource.SMS.value)
    in_service_area = Column(Boolean, default=True)
    
    # Contact info
    name = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=False, index=True)
    email = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)
    zip_code = Column(String(20), nullable=True)
    
    # Home details
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Integer, nullable=True)
    sqft = Column(Integer, nullable=True)
    tier = Column(String(50), nullable=True)  # small, medium, large
    
    # Service details
    cleaning_type = Column(String(50), default=CleaningType.UNKNOWN.value)
    had_professional_cleaning = Column(Boolean, nullable=True)
    last_professional_clean = Column(String(255), nullable=True)
    first_visit_recommendation = Column(String(50), nullable=True)  # deep, standard
    desired_frequency = Column(String(50), nullable=True)  # weekly, biweekly, monthly, one-time
    
    # Variables
    pets = Column(Text, nullable=True)
    home_condition = Column(Text, nullable=True)
    special_concerns = Column(Text, nullable=True)
    
    # Add-ons
    addons_requested = Column(Text, nullable=True)  # JSON string or comma-separated
    
    # Pricing (ranges)
    first_visit_price_min = Column(Float, nullable=True)
    first_visit_price_max = Column(Float, nullable=True)
    recurring_price_min = Column(Float, nullable=True)
    recurring_price_max = Column(Float, nullable=True)
    addons_total = Column(Float, nullable=True)
    
    # Booking
    preferred_datetime = Column(String(255), nullable=True)
    access_method = Column(Text, nullable=True)
    best_contact_method = Column(String(100), nullable=True)
    
    # Notes
    notes = Column(Text, nullable=True)
    questions_for_owner = Column(Text, nullable=True)
    
    # Lead report
    lead_report = Column(Text, nullable=True)
    report_sent_at = Column(DateTime, nullable=True)
    
    # Conversation state
    conversation_complete = Column(Boolean, default=False)
    
    # Relationships
    messages = relationship("Message", back_populates="lead", order_by="Message.created_at")

    def __repr__(self):
        return f"<Lead {self.id}: {self.name or 'Unknown'} - {self.phone}>"

    def to_dict(self):
        """Convert lead to dictionary for API responses."""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "status": self.status,
            "source": self.source,
            "in_service_area": self.in_service_area,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "zip_code": self.zip_code,
            "bedrooms": self.bedrooms,
            "bathrooms": self.bathrooms,
            "sqft": self.sqft,
            "tier": self.tier,
            "cleaning_type": self.cleaning_type,
            "had_professional_cleaning": self.had_professional_cleaning,
            "last_professional_clean": self.last_professional_clean,
            "first_visit_recommendation": self.first_visit_recommendation,
            "desired_frequency": self.desired_frequency,
            "pets": self.pets,
            "home_condition": self.home_condition,
            "special_concerns": self.special_concerns,
            "addons_requested": self.addons_requested,
            "first_visit_price_min": self.first_visit_price_min,
            "first_visit_price_max": self.first_visit_price_max,
            "recurring_price_min": self.recurring_price_min,
            "recurring_price_max": self.recurring_price_max,
            "addons_total": self.addons_total,
            "preferred_datetime": self.preferred_datetime,
            "access_method": self.access_method,
            "best_contact_method": self.best_contact_method,
            "notes": self.notes,
            "questions_for_owner": self.questions_for_owner,
            "lead_report": self.lead_report,
            "report_sent_at": self.report_sent_at.isoformat() if self.report_sent_at else None,
            "conversation_complete": self.conversation_complete,
            "message_count": len(self.messages) if self.messages else 0
        }


class Message(Base):
    """Message model for conversation history."""
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    role = Column(String(50), default=MessageRole.CUSTOMER.value)  # customer, assistant, system
    content = Column(Text, nullable=False)
    channel = Column(String(50), default="sms")  # sms, web, social
    
    # Metadata
    twilio_sid = Column(String(100), nullable=True)
    
    # Relationships
    lead = relationship("Lead", back_populates="messages")

    def __repr__(self):
        return f"<Message {self.id}: {self.role} - {self.content[:50]}...>"

    def to_dict(self):
        """Convert message to dictionary for API responses."""
        return {
            "id": self.id,
            "lead_id": self.lead_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "role": self.role,
            "content": self.content,
            "channel": self.channel,
            "twilio_sid": self.twilio_sid
        }


# =============================================================================
# DATABASE FUNCTIONS
# =============================================================================

# Create engine
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize the database, creating all tables."""
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully.")


def get_db():
    """Get a database session. Use with 'with' statement or close manually."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session():
    """Get a database session directly (remember to close it)."""
    return SessionLocal()


def get_lead_by_phone(phone: str) -> Lead:
    """Get an existing lead by phone number or return None."""
    db = SessionLocal()
    try:
        # Normalize phone number (remove non-digits except +)
        normalized = ''.join(c for c in phone if c.isdigit() or c == '+')
        lead = db.query(Lead).filter(Lead.phone.contains(normalized[-10:])).first()
        return lead
    finally:
        db.close()


def get_or_create_lead(phone: str, source: str = "sms") -> tuple:
    """Get existing lead by phone or create a new one. Returns (lead, created)."""
    db = SessionLocal()
    try:
        # Normalize phone number
        normalized = ''.join(c for c in phone if c.isdigit() or c == '+')
        
        # Try to find existing lead
        lead = db.query(Lead).filter(Lead.phone.contains(normalized[-10:])).first()
        
        if lead:
            return lead, False
        
        # Create new lead
        lead = Lead(
            phone=normalized,
            source=source,
            status=LeadStatus.NEW.value
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return lead, True
    finally:
        db.close()


def add_message(lead_id: int, role: str, content: str, channel: str = "sms", twilio_sid: str = None):
    """Add a message to a lead's conversation history."""
    db = SessionLocal()
    try:
        message = Message(
            lead_id=lead_id,
            role=role,
            content=content,
            channel=channel,
            twilio_sid=twilio_sid
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message
    finally:
        db.close()


def get_conversation_history(lead_id: int) -> list:
    """Get all messages for a lead, ordered by creation time."""
    db = SessionLocal()
    try:
        messages = db.query(Message).filter(Message.lead_id == lead_id).order_by(Message.created_at).all()
        return [msg.to_dict() for msg in messages]
    finally:
        db.close()


def update_lead(lead_id: int, **kwargs):
    """Update a lead with the provided fields."""
    db = SessionLocal()
    try:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if lead:
            for key, value in kwargs.items():
                if hasattr(lead, key):
                    setattr(lead, key, value)
            lead.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(lead)
            return lead
        return None
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
