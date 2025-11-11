from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class ChatMessage(BaseModel):
    """Chat message from user"""
    message: str = Field(..., description="User's message")
    session_id: Optional[str] = Field(None, description="Session ID for conversation tracking")


class ChatResponse(BaseModel):
    """Response from the agent"""
    response: str = Field(..., description="Agent's response")
    session_id: str = Field(..., description="Session ID")
    intent: Optional[str] = Field(None, description="Detected intent: scheduling, faq, booking_confirmation, etc.")
    appointment_details: Optional[Dict] = Field(None, description="Appointment details if booking confirmed")


class AvailabilityRequest(BaseModel):
    """Request to check availability"""
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    appointment_type: str = Field(..., description="Type: consultation, followup, physical, specialist")


class TimeSlot(BaseModel):
    """Time slot information"""
    start_time: str
    end_time: str
    available: bool


class AvailabilityResponse(BaseModel):
    """Response with available slots"""
    date: str
    available_slots: List[TimeSlot]


class PatientInfo(BaseModel):
    """Patient information"""
    name: str
    email: str
    phone: str


class BookingRequest(BaseModel):
    """Request to book an appointment"""
    appointment_type: str
    date: str
    start_time: str
    patient: PatientInfo
    reason: str


class BookingResponse(BaseModel):
    """Booking confirmation response"""
    booking_id: str
    status: str
    confirmation_code: str
    details: Dict


class ConversationState(BaseModel):
    """Conversation state tracking"""
    session_id: str
    phase: str = "greeting"  # greeting, understanding, slot_recommendation, booking_confirmation, completed
    appointment_type: Optional[str] = None
    preferred_date: Optional[str] = None
    preferred_time: Optional[str] = None
    time_preference: Optional[str] = None  # morning, afternoon, evening
    patient_info: Optional[Dict] = None
    reason_for_visit: Optional[str] = None
    selected_slot: Optional[Dict] = None
    conversation_history: List[Dict] = []
