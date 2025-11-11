"""
Test cases for the scheduling agent
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.agent.scheduling_agent import SchedulingAgent
from backend.api.calendly_integration import CalendlyAPI
from backend.rag.faq_rag import FAQRAG


def test_conversation_flow():
    """Test basic conversation flow"""
    agent = SchedulingAgent()
    session_id = "test_session_1"

    # Test greeting
    response = agent.chat(session_id, "Hello")
    assert "appointment" in response["response"].lower() or "help" in response["response"].lower()
    print("✅ Greeting test passed")

    # Test appointment request
    response = agent.chat(session_id, "I need to schedule an appointment")
    assert "reason" in response["response"].lower() or "visit" in response["response"].lower()
    print("✅ Appointment request test passed")


def test_calendly_api():
    """Test Calendly API integration"""
    calendly = CalendlyAPI()

    # Test availability
    availability = calendly.get_availability("2024-01-16", "consultation")
    assert "available_slots" in availability
    assert isinstance(availability["available_slots"], list)
    print("✅ Availability check passed")

    # Test booking
    booking_data = {
        "appointment_type": "consultation",
        "date": "2024-01-16",
        "start_time": "15:00",
        "patient": {
            "name": "Test Patient",
            "email": "test@example.com",
            "phone": "+1-555-0100"
        },
        "reason": "Test appointment"
    }

    result = calendly.book_appointment(booking_data)
    assert result["status"] == "confirmed"
    assert "booking_id" in result
    print("✅ Booking test passed")
    print(f"   Booking ID: {result['booking_id']}")
    print(f"   Confirmation Code: {result['confirmation_code']}")


def test_faq_rag():
    """Test FAQ RAG system"""
    faq = FAQRAG()

    # Test insurance query
    result = faq.answer_question("What insurance do you accept?")
    assert result["context"] != "No relevant information found."
    assert len(result["sources"]) > 0
    print("✅ FAQ retrieval test passed")
    print(f"   Found {len(result['sources'])} relevant sources")


def test_edge_cases():
    """Test edge cases"""
    calendly = CalendlyAPI()

    # Test Sunday (closed)
    availability = calendly.get_availability("2024-01-14", "consultation")  # Sunday
    assert len(availability["available_slots"]) == 0
    print("✅ Closed day test passed")

    # Test blocked date
    availability = calendly.get_availability("2024-12-25", "consultation")  # Christmas
    assert len(availability["available_slots"]) == 0
    print("✅ Blocked date test passed")


if __name__ == "__main__":
    print("🧪 Running tests...\n")

    try:
        print("1. Testing conversation flow...")
        test_conversation_flow()
        print()

        print("2. Testing Calendly API...")
        test_calendly_api()
        print()

        print("3. Testing FAQ RAG...")
        test_faq_rag()
        print()

        print("4. Testing edge cases...")
        test_edge_cases()
        print()

        print("✨ All tests passed!")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
