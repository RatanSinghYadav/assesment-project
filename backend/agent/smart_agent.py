"""
Smart Scheduling Agent with Tool Calling and RAG Integration
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from openai import OpenAI

from ..rag.faq_rag import faq_rag
from ..api.calendly_integration import calendly_api


class SmartSchedulingAgent:
    def __init__(self):
        # Initialize Groq client
        self.client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

        # Conversation state per session
        self.conversations: Dict[str, Dict] = {}

    def chat(self, session_id: str, user_message: str) -> Dict:
        """Main chat method with tool calling"""
        try:
            # Initialize or get conversation state
            if session_id not in self.conversations:
                self.conversations[session_id] = {
                    "history": [],
                    "phase": "understanding",  # understanding, slot_selection, confirmation
                    "data": {
                        "reason": None,
                        "appointment_type": None,
                        "preferred_date": None,
                        "preferred_time": None,
                        "selected_slot": None,
                        "patient_name": None,
                        "patient_email": None,
                        "patient_phone": None
                    }
                }

            state = self.conversations[session_id]
            history = state["history"]

            # Build system prompt with tools
            system_prompt = self._build_system_prompt(state)

            # Build messages
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(history[-10:])  # Last 10 messages for context
            messages.append({"role": "user", "content": user_message})

            # Call LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )

            assistant_response = response.choices[0].message.content

            # Check if response contains tool calls (simple pattern matching)
            tool_result = self._handle_tool_calls(assistant_response, state)

            if tool_result:
                # If tool was called, append result and get final response
                messages.append({"role": "assistant", "content": assistant_response})
                messages.append({"role": "system", "content": f"Tool Result: {json.dumps(tool_result)}"})

                # Get final response with tool result
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=800
                )

                assistant_response = final_response.choices[0].message.content

            # Save to history
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": assistant_response})

            # Check if appointment was booked
            appointment_details = None
            if "confirmation code" in assistant_response.lower() or "booked" in assistant_response.lower():
                if state["data"].get("booking_confirmed"):
                    appointment_details = state["data"]["booking_confirmed"]

            return {
                "response": assistant_response,
                "session_id": session_id,
                "intent": state["phase"],
                "appointment_details": appointment_details
            }

        except Exception as e:
            print(f"Error in chat: {e}")
            import traceback
            traceback.print_exc()
            return {
                "response": "I apologize, but I'm experiencing technical difficulties. Please try again in a moment.",
                "session_id": session_id,
                "error": str(e)
            }

    def _build_system_prompt(self, state: Dict) -> str:
        """Build system prompt with current state and available tools"""
        today = datetime.now().strftime('%Y-%m-%d')
        phase = state["phase"]
        data = state["data"]

        prompt = f"""You are a friendly medical appointment scheduling assistant for HealthCare Plus Clinic.

Today's date: {today}
Current conversation phase: {phase}

Your role:
- Help patients schedule medical appointments
- Answer questions about the clinic using the search_faq tool
- Be warm, empathetic, and professional
- Keep responses concise (2-4 sentences)

Appointment Types:
- consultation: General Consultation (30 minutes)
- followup: Follow-up Visit (15 minutes)
- physical: Physical Exam (45 minutes)
- specialist: Specialist Consultation (60 minutes)

AVAILABLE TOOLS:
1. CHECK_AVAILABILITY - Check available time slots
   Usage: [TOOL:check_availability|date:YYYY-MM-DD|type:appointment_type]
   Example: [TOOL:check_availability|date:2024-01-16|type:consultation]

2. BOOK_APPOINTMENT - Book an appointment
   Usage: [TOOL:book_appointment|type:TYPE|date:YYYY-MM-DD|time:HH:MM|name:NAME|email:EMAIL|phone:PHONE|reason:REASON]
   Example: [TOOL:book_appointment|type:consultation|date:2024-01-16|time:14:00|name:John Doe|email:john@example.com|phone:+1-555-0100|reason:Headaches]

3. SEARCH_FAQ - Search clinic information
   Usage: [TOOL:search_faq|query:your question here]
   Example: [TOOL:search_faq|query:What insurance do you accept?]

CONVERSATION FLOW:

Phase 1 - Understanding Needs:
- Ask about reason for visit
- Determine appropriate appointment type
- Ask about date/time preferences

Phase 2 - Slot Selection:
- Use CHECK_AVAILABILITY tool to get slots
- Show 3-5 available options
- Help them choose

Phase 3 - Confirmation:
- Collect: name, email, phone
- Confirm all details
- Use BOOK_APPOINTMENT tool
- Provide confirmation code

Current booking data collected:
- Reason: {data.get('reason') or 'Not collected'}
- Type: {data.get('appointment_type') or 'Not determined'}
- Preferred date: {data.get('preferred_date') or 'Not specified'}
- Name: {data.get('patient_name') or 'Not collected'}
- Email: {data.get('patient_email') or 'Not collected'}
- Phone: {data.get('patient_phone') or 'Not collected'}

IMPORTANT:
- When user asks about clinic info, immediately use [TOOL:search_faq|query:their question]
- When checking availability, use [TOOL:check_availability|date:DATE|type:TYPE]
- When booking, use [TOOL:book_appointment|...] with ALL required fields
- Always confirm details before booking
- Be conversational and natural"""

        return prompt

    def _handle_tool_calls(self, response: str, state: Dict) -> Optional[Dict]:
        """Parse and execute tool calls from LLM response"""
        if "[TOOL:" not in response:
            return None

        try:
            # Extract tool call
            start = response.index("[TOOL:")
            end = response.index("]", start)
            tool_call = response[start+6:end]

            parts = tool_call.split("|")
            tool_name = parts[0]
            params = {}

            for part in parts[1:]:
                if ":" in part:
                    key, value = part.split(":", 1)
                    params[key.strip()] = value.strip()

            print(f"Tool called: {tool_name} with params: {params}")

            # Execute tool
            if tool_name == "check_availability":
                return self._check_availability(params, state)
            elif tool_name == "book_appointment":
                return self._book_appointment(params, state)
            elif tool_name == "search_faq":
                return self._search_faq(params)

            return None

        except Exception as e:
            print(f"Error handling tool call: {e}")
            return None

    def _check_availability(self, params: Dict, state: Dict) -> Dict:
        """Check available time slots"""
        try:
            date = params.get("date")
            appointment_type = params.get("type", "consultation")

            # Update state
            state["data"]["preferred_date"] = date
            state["data"]["appointment_type"] = appointment_type
            state["phase"] = "slot_selection"

            # Get availability from Calendly API
            result = calendly_api.get_availability(date, appointment_type)

            # Filter only available slots
            available_slots = [
                slot for slot in result.get("available_slots", [])
                if slot.get("available", False)
            ]

            return {
                "tool": "check_availability",
                "date": date,
                "appointment_type": appointment_type,
                "available_slots": available_slots[:5],  # Top 5 slots
                "total_available": len(available_slots)
            }

        except Exception as e:
            print(f"Error checking availability: {e}")
            return {"error": str(e)}

    def _book_appointment(self, params: Dict, state: Dict) -> Dict:
        """Book an appointment"""
        try:
            # Extract and validate parameters
            appointment_type = params.get("type")
            date = params.get("date")
            start_time = params.get("time")
            patient_name = params.get("name")
            patient_email = params.get("email")
            patient_phone = params.get("phone")
            reason = params.get("reason", state["data"].get("reason", "General consultation"))

            # Update state
            state["data"].update({
                "appointment_type": appointment_type,
                "preferred_date": date,
                "selected_slot": start_time,
                "patient_name": patient_name,
                "patient_email": patient_email,
                "patient_phone": patient_phone,
                "reason": reason
            })

            # Book via Calendly API
            booking_data = {
                "appointment_type": appointment_type,
                "date": date,
                "start_time": start_time,
                "patient": {
                    "name": patient_name,
                    "email": patient_email,
                    "phone": patient_phone
                },
                "reason": reason
            }

            result = calendly_api.book_appointment(booking_data)

            if result.get("status") == "confirmed":
                state["phase"] = "completed"
                state["data"]["booking_confirmed"] = result.get("details")

                return {
                    "tool": "book_appointment",
                    "status": "success",
                    "booking_id": result.get("booking_id"),
                    "confirmation_code": result.get("confirmation_code"),
                    "details": result.get("details")
                }
            else:
                return {
                    "tool": "book_appointment",
                    "status": "failed",
                    "error": "Booking failed"
                }

        except Exception as e:
            print(f"Error booking appointment: {e}")
            return {"error": str(e)}

    def _search_faq(self, params: Dict) -> Dict:
        """Search FAQ using RAG"""
        try:
            query = params.get("query", "")

            # Search using RAG system
            result = faq_rag.search(query)

            return {
                "tool": "search_faq",
                "query": query,
                "answer": result.get("answer", "I don't have information about that."),
                "sources": result.get("sources", [])
            }

        except Exception as e:
            print(f"Error searching FAQ: {e}")
            return {
                "tool": "search_faq",
                "answer": "I apologize, but I'm having trouble accessing that information right now.",
                "error": str(e)
            }


# Singleton instance
smart_agent = SmartSchedulingAgent()
