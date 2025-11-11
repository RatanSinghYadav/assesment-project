"""
Mock Calendly API Integration
Simulates Calendly API endpoints for appointment scheduling
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pytz
from pathlib import Path


class CalendlyAPI:
    def __init__(self):
        # Load doctor schedule
        schedule_path = Path(__file__).parent.parent.parent / "data" / "doctor_schedule.json"
        with open(schedule_path, 'r') as f:
            self.schedule = json.load(f)

        self.bookings = self.schedule.get("existing_appointments", [])
        self.timezone = pytz.timezone('America/New_York')

        # Appointment durations in minutes
        self.appointment_durations = {
            "consultation": 30,
            "followup": 15,
            "physical": 45,
            "specialist": 60
        }

    def get_availability(self, date_str: str, appointment_type: str) -> Dict:
        """
        Get available time slots for a specific date and appointment type

        Args:
            date_str: Date in YYYY-MM-DD format
            appointment_type: consultation, followup, physical, specialist

        Returns:
            Dict with date and available_slots
        """
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d")
            day_name = target_date.strftime("%A").lower()

            # Check if day is working day
            working_hours = self.schedule["working_hours"].get(day_name)
            if not working_hours:
                return {"date": date_str, "available_slots": []}

            # Check if date is blocked
            if date_str in self.schedule.get("blocked_dates", []):
                return {"date": date_str, "available_slots": []}

            # Generate time slots
            slots = self._generate_slots(date_str, day_name, working_hours, appointment_type)

            return {
                "date": date_str,
                "available_slots": slots
            }

        except Exception as e:
            print(f"Error getting availability: {e}")
            return {"date": date_str, "available_slots": []}

    def _generate_slots(self, date_str: str, day_name: str, working_hours: Dict, appointment_type: str) -> List[Dict]:
        """Generate time slots for the day"""
        slots = []

        # Parse working hours
        start_time = datetime.strptime(working_hours["start"], "%H:%M").time()
        end_time = datetime.strptime(working_hours["end"], "%H:%M").time()

        # Get appointment duration
        duration = self.appointment_durations.get(appointment_type, 30)

        # Generate slots
        current = datetime.combine(datetime.strptime(date_str, "%Y-%m-%d").date(), start_time)
        end = datetime.combine(datetime.strptime(date_str, "%Y-%m-%d").date(), end_time)

        while current + timedelta(minutes=duration) <= end:
            slot_start = current.strftime("%H:%M")
            slot_end = (current + timedelta(minutes=duration)).strftime("%H:%M")

            # Check if slot is available
            is_available = self._is_slot_available(
                date_str, slot_start, slot_end
            )

            # Check if it's break time
            is_break = self._is_break_time(day_name, slot_start)

            if not is_break:
                slots.append({
                    "start_time": slot_start,
                    "end_time": slot_end,
                    "available": is_available
                })

            # Move to next slot (15-minute increments for flexibility)
            current += timedelta(minutes=15)

        return slots

    def _is_slot_available(self, date: str, start_time: str, end_time: str) -> bool:
        """Check if a time slot is available"""
        for booking in self.bookings:
            if booking["date"] == date:
                # Check for overlap
                booking_start = booking["start_time"]
                booking_end = booking["end_time"]

                if (start_time < booking_end and end_time > booking_start):
                    return False

        return True

    def _is_break_time(self, day_name: str, start_time: str) -> bool:
        """Check if time falls during break"""
        for break_time in self.schedule.get("break_times", []):
            if day_name in break_time["days"]:
                if break_time["start"] <= start_time < break_time["end"]:
                    return True
        return False

    def book_appointment(self, appointment_data: Dict) -> Dict:
        """
        Book an appointment

        Args:
            appointment_data: Dict with appointment_type, date, start_time, patient, reason

        Returns:
            Booking confirmation
        """
        try:
            # Generate booking ID
            booking_id = f"APPT-{datetime.now().strftime('%Y%m%d')}-{len(self.bookings) + 1:03d}"
            confirmation_code = f"{appointment_data['patient']['name'][:3].upper()}{len(self.bookings) + 1:03d}"

            # Calculate end time
            duration = self.appointment_durations[appointment_data["appointment_type"]]
            start = datetime.strptime(appointment_data["start_time"], "%H:%M")
            end = start + timedelta(minutes=duration)

            # Create booking record
            booking = {
                "date": appointment_data["date"],
                "start_time": appointment_data["start_time"],
                "end_time": end.strftime("%H:%M"),
                "type": appointment_data["appointment_type"],
                "patient_name": appointment_data["patient"]["name"],
                "patient_email": appointment_data["patient"]["email"],
                "patient_phone": appointment_data["patient"]["phone"],
                "reason": appointment_data["reason"],
                "booking_id": booking_id,
                "confirmation_code": confirmation_code,
                "status": "confirmed"
            }

            self.bookings.append(booking)

            return {
                "booking_id": booking_id,
                "status": "confirmed",
                "confirmation_code": confirmation_code,
                "details": booking
            }

        except Exception as e:
            print(f"Error booking appointment: {e}")
            return {
                "booking_id": None,
                "status": "failed",
                "confirmation_code": None,
                "details": {"error": str(e)}
            }

    def get_upcoming_appointments(self, email: str) -> List[Dict]:
        """Get upcoming appointments for a patient"""
        today = datetime.now().date()

        upcoming = []
        for booking in self.bookings:
            booking_date = datetime.strptime(booking["date"], "%Y-%m-%d").date()
            if booking.get("patient_email") == email and booking_date >= today:
                upcoming.append(booking)

        return sorted(upcoming, key=lambda x: (x["date"], x["start_time"]))

    def cancel_appointment(self, booking_id: str) -> bool:
        """Cancel an appointment"""
        for i, booking in enumerate(self.bookings):
            if booking.get("booking_id") == booking_id:
                self.bookings[i]["status"] = "cancelled"
                return True
        return False


# Singleton instance
calendly_api = CalendlyAPI()
