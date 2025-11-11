"""
Main Scheduling Agent with conversation management
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Optional
from openai import OpenAI

from .prompts import get_system_prompt, TOOL_DESCRIPTIONS
from ..rag.faq_rag import faq_rag
from ..api.calendly_integration import calendly_api
from ..models.schemas import ConversationState


class SchedulingAgent:
    def __init__(self):
        # Initialize Groq client (FREE & FAST!)
        self.client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")

        # Conversation states (in-memory storage)
        self.conversations: Dict[str, ConversationState] = {}

    def get_or_create_conversation(self, session_id: str) -> ConversationState:
        """Get existing conversation or create new one"""
        if session_id not in self.conversations:
            self.conversations[session_id] = ConversationState(
                session_id=session_id,
                phase="greeting",
                conversation_history=[]
            )
        return self.conversations[session_id]

    def chat(self, session_id: str, user_message: str) -> Dict:
        """
        Main chat method

        Args:
            session_id: Unique session identifier
            user_message: User's message

        Returns:
            Dict with response and metadata
        """
        try:
            # Get conversation state
            conversation = self.get_or_create_conversation(session_id)

            # Add user message to history
            conversation.conversation_history.append({
                "role": "user",
                "content": user_message
            })

            # Build messages for LLM
            messages = self._build_messages(conversation)

            # Call LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=800
            )

            assistant_message = response.choices[0].message.content

            # Parse response and handle tool calls
            result = self._handle_response(conversation, assistant_message)

            # Add assistant message to history
            conversation.conversation_history.append({
                "role": "assistant",
                "content": result.get("response", assistant_message)
            })

            return result

        except Exception as e:
            print(f"Error in chat: {e}")
            return {
                "response": "I apologize, but I'm having trouble processing your request right now. Could you please try again?",
                "session_id": session_id,
                "error": str(e)
            }

    def _build_messages(self, conversation: ConversationState) -> List[Dict]:
        """Build message list for LLM"""
        current_date = datetime.now().strftime("%Y-%m-%d")
        system_prompt = get_system_prompt(current_date)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": TOOL_DESCRIPTIONS}
        ]

        # Add conversation history (last 10 messages to stay within context)
        messages.extend(conversation.conversation_history[-10:])

        # Add context about current state
        state_context = f"\nCurrent conversation state:\n"
        state_context += f"- Phase: {conversation.phase}\n"
        if conversation.appointment_type:
            state_context += f"- Appointment type: {conversation.appointment_type}\n"
        if conversation.preferred_date:
            state_context += f"- Preferred date: {conversation.preferred_date}\n"
        if conversation.reason_for_visit:
            state_context += f"- Reason for visit: {conversation.reason_for_visit}\n"

        messages.append({"role": "system", "content": state_context})

        return messages

    def _handle_response(self, conversation: ConversationState, assistant_message: str) -> Dict:
        """Parse and handle LLM response, including tool calls"""
        try:
            # Try to parse as JSON (tool call)
            parsed = json.loads(assistant_message)

            if "action" in parsed:
                # Tool call detected
                return self._execute_tool(conversation, parsed)
            elif "response" in parsed:
                # Normal response
                return {
                    "response": parsed["response"],
                    "session_id": conversation.session_id
                }
            else:
                # Fallback
                return {
                    "response": assistant_message,
                    "session_id": conversation.session_id
                }

        except json.JSONDecodeError:
            # Not JSON, return as-is
            return {
                "response": assistant_message,
                "session_id": conversation.session_id
            }

    def _execute_tool(self, conversation: ConversationState, tool_call: Dict) -> Dict:
        """Execute a tool call"""
        action = tool_call.get("action")
        parameters = tool_call.get("parameters", {})
        message = tool_call.get("message", "")

        try:
            if action == "check_availability":
                result = self._check_availability(parameters)
                conversation.phase = "slot_recommendation"
                return {
                    "response": message + "\n\n" + result,
                    "session_id": conversation.session_id,
                    "tool_result": result
                }

            elif action == "book_appointment":
                result = self._book_appointment(conversation, parameters)
                conversation.phase = "completed"
                return {
                    "response": result["message"],
                    "session_id": conversation.session_id,
                    "appointment_details": result.get("details")
                }

            elif action == "search_faq":
                result = self._search_faq(parameters)
                return {
                    "response": message + "\n\n" + result,
                    "session_id": conversation.session_id
                }

            else:
                return {
                    "response": "I'm not sure how to handle that request. Could you rephrase?",
                    "session_id": conversation.session_id
                }

        except Exception as e:
            print(f"Error executing tool {action}: {e}")
            return {
                "response": "I encountered an issue processing that. Could you try again?",
                "session_id": conversation.session_id,
                "error": str(e)
            }

    def _check_availability(self, parameters: Dict) -> str:
        """Check appointment availability"""
        date = parameters.get("date")
        appointment_type = parameters.get("appointment_type")

        availability = calendly_api.get_availability(date, appointment_type)
        available_slots = [slot for slot in availability["available_slots"] if slot["available"]]

        if not available_slots:
            return f"I don't have any available slots on {date}. Would you like to try a different date?"

        # Format slots nicely
        response = f"Here are the available time slots for {date}:\n\n"
        for i, slot in enumerate(available_slots[:5], 1):  # Show top 5
            response += f"{i}. {slot['start_time']} - {slot['end_time']}\n"

        response += "\nWhich time works best for you?"
        return response

    def _book_appointment(self, conversation: ConversationState, parameters: Dict) -> Dict:
        """Book an appointment"""
        # Prepare booking data
        booking_data = {
            "appointment_type": parameters.get("appointment_type"),
            "date": parameters.get("date"),
            "start_time": parameters.get("start_time"),
            "patient": {
                "name": parameters.get("patient_name"),
                "email": parameters.get("patient_email"),
                "phone": parameters.get("patient_phone")
            },
            "reason": parameters.get("reason")
        }

        # Book via Calendly API
        result = calendly_api.book_appointment(booking_data)

        if result["status"] == "confirmed":
            details = result["details"]
            message = f"Perfect! Your appointment is confirmed!\n\n"
            message += f"📅 Date: {details['date']}\n"
            message += f"🕐 Time: {details['start_time']} - {details['end_time']}\n"
            message += f"👤 Patient: {details['patient_name']}\n"
            message += f"📧 Confirmation sent to: {details['patient_email']}\n"
            message += f"🔑 Confirmation code: {result['confirmation_code']}\n\n"
            message += f"We'll see you then! If you need to reschedule or have questions, feel free to ask."

            return {
                "message": message,
                "details": result
            }
        else:
            return {
                "message": "I'm sorry, there was an issue booking your appointment. Please try again or call our office at +1-555-123-4567.",
                "details": None
            }

    def _search_faq(self, parameters: Dict) -> str:
        """Search FAQ knowledge base"""
        query = parameters.get("query", "")

        # Get relevant context from RAG
        faq_result = faq_rag.answer_question(query)
        context = faq_result.get("context", "")

        if context and context != "No relevant information found.":
            return context
        else:
            return "I don't have specific information about that. You can call our office at +1-555-123-4567 for more details."


# Singleton instance
scheduling_agent = SchedulingAgent()
