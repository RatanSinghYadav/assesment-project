"""
Simplified Scheduling Agent - Direct conversation without complex tool parsing
"""

import os
from datetime import datetime
from typing import Dict, List
from openai import OpenAI

from ..rag.faq_rag import faq_rag
from ..api.calendly_integration import calendly_api


class SimpleSchedulingAgent:
    def __init__(self):
        # Initialize Groq client
        self.client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
        self.conversations: Dict[str, List] = {}

    def chat(self, session_id: str, user_message: str) -> Dict:
        """Main chat method"""
        try:
            # Get or create conversation history
            if session_id not in self.conversations:
                self.conversations[session_id] = []

            history = self.conversations[session_id]

            # Build system prompt
            system_prompt = f"""You are a friendly medical appointment scheduling assistant for HealthCare Plus Clinic.

Today's date: {datetime.now().strftime('%Y-%m-%d')}

Your role:
- Help patients schedule medical appointments
- Answer questions about the clinic
- Be warm, empathetic, and professional

Appointment Types:
- General Consultation: 30 minutes
- Follow-up: 15 minutes
- Physical Exam: 45 minutes
- Specialist Consultation: 60 minutes

When scheduling:
1. Ask about their reason for visit
2. Suggest appropriate appointment type
3. Ask about preferred date/time
4. Collect: name, email, phone
5. Confirm all details

Keep responses concise (2-3 sentences) and natural."""

            # Build messages
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(history[-10:])  # Last 10 messages for context
            messages.append({"role": "user", "content": user_message})

            # Call LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )

            assistant_response = response.choices[0].message.content

            # Save to history
            history.append({"role": "user", "content": user_message})
            history.append({"role": "assistant", "content": assistant_response})

            return {
                "response": assistant_response,
                "session_id": session_id
            }

        except Exception as e:
            print(f"Error in chat: {e}")
            return {
                "response": "I apologize, but I'm experiencing technical difficulties. Please try again.",
                "session_id": session_id,
                "error": str(e)
            }


# Singleton instance
simple_agent = SimpleSchedulingAgent()
