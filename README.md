# Medical Appointment Scheduling Agent

An intelligent conversational AI agent that helps patients schedule medical appointments through natural conversation. The system integrates with Calendly API, uses RAG for FAQ answering, and provides a seamless chat experience.

## Features

- **Natural Conversation Flow**: Warm, empathetic interactions that feel human
- **Smart Scheduling**: Understands preferences and suggests optimal time slots
- **RAG-powered FAQ**: Answers clinic questions using vector search (Pinecone)
- **Seamless Context Switching**: Handles FAQ questions mid-booking gracefully
- **Multi-phase Booking**: Guides users through understanding needs, slot selection, and confirmation
- **Real-time Availability**: Dynamic slot checking with conflict prevention
- **Beautiful UI**: Modern React chat interface with responsive design

## Architecture

```
┌─────────────────┐
│  React Frontend │
│   (Port 3000)   │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────────────────────────────────┐
│           FastAPI Backend (Port 8000)        │
├─────────────────────────────────────────────┤
│  ┌─────────────────────────────────────┐   │
│  │     Scheduling Agent (LLM)          │   │
│  │   - OpenRouter (gpt-oss-20b)        │   │
│  │   - Conversation Management         │   │
│  │   - Intent Detection                │   │
│  └──────────┬────────────┬─────────────┘   │
│             │            │                  │
│    ┌────────▼───┐  ┌────▼──────────┐      │
│    │  RAG System │  │ Calendly API  │      │
│    │            │  │   (Mock)       │      │
│    └──────┬─────┘  └────────────────┘      │
│           │                                 │
│    ┌──────▼──────────┐                     │
│    │ Vector Store     │                     │
│    │ (Pinecone)       │                     │
│    │ - Embeddings     │                     │
│    │ - Semantic       │                     │
│    │   Search         │                     │
│    └─────────────────┘                     │
└─────────────────────────────────────────────┘
```

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **LLM**: OpenRouter with `openai/gpt-oss-20b` model
- **Vector Database**: Pinecone (serverless)
- **Embeddings**: OpenAI `text-embedding-3-large` (1024 dimensions)
- **Calendar**: Mock Calendly API implementation

### Frontend
- **Framework**: React 18
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Styling**: Custom CSS with gradients and animations

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 16+
- Pinecone account (free tier works)
- OpenRouter API key

### 1. Clone and Navigate

```bash
cd d:\New folder\assesment-project
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Environment variables are already configured in .env
# Verify .env file has:
# - OPENROUTER_API_KEY
# - PINECONE_API_KEY
# - PINECONE_INDEX
```

### 3. Initialize Vector Database

The application will automatically load clinic data into Pinecone on first startup. The index will be created if it doesn't exist.

### 4. Start Backend

```bash
# From project root
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will start on `http://localhost:8000`
- API docs available at: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`

### 5. Start Frontend

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Start React app
npm start
```

The frontend will start on `http://localhost:3000`

## System Design

### 1. Agent Conversation Flow

The agent follows a three-phase conversation model:

**Phase 1: Understanding Needs**
- Greets patient warmly
- Asks about reason for visit
- Determines appropriate appointment type
- Understands date/time preferences

**Phase 2: Slot Recommendation**
- Fetches available slots via Mock Calendly API
- Shows 3-5 slots matching preferences
- Explains why slots are suggested
- Handles "none work" by offering alternatives

**Phase 3: Booking Confirmation**
- Collects: name, email, phone, reason
- Confirms all details before booking
- Books appointment via API
- Provides confirmation code

### 2. Calendly Integration

Mock Calendly API implements:
- `GET /api/calendly/availability` - Get available slots
- `POST /api/calendly/book` - Book appointment

Features:
- Working hours configuration per day
- Break time handling
- Conflict detection (no double-booking)
- Multiple appointment types with durations:
  - General Consultation: 30 min
  - Follow-up: 15 min
  - Physical Exam: 45 min
  - Specialist Consultation: 60 min

### 3. RAG Pipeline for FAQs

**Data Preparation:**
1. Load clinic information from `data/clinic_info.json`
2. Split into semantic chunks by category:
   - Clinic details (location, parking, hours)
   - Insurance & billing
   - Visit preparation
   - Policies (cancellation, COVID, etc.)
   - Appointment types
   - FAQs

**Embedding Generation:**
- Uses OpenAI `text-embedding-3-large` via OpenRouter
- 1024-dimensional vectors
- Batch processing for efficiency

**Vector Storage:**
- Pinecone serverless index
- Cosine similarity metric
- Namespace: `__default__`
- Metadata stored with each vector

**Retrieval:**
- Query embedding generation
- Top-k similarity search (k=3)
- Context formatting for LLM

**Answer Generation:**
- Relevant context injected into LLM prompt
- LLM generates natural language answer
- Sources tracked for transparency

### 4. Tool Calling Strategy

The agent uses three tools:

**check_availability**
```python
{
  "action": "check_availability",
  "parameters": {
    "date": "2024-01-16",
    "appointment_type": "consultation"
  }
}
```

**book_appointment**
```python
{
  "action": "book_appointment",
  "parameters": {
    "appointment_type": "consultation",
    "date": "2024-01-16",
    "start_time": "14:00",
    "patient_name": "John Doe",
    "patient_email": "john@example.com",
    "patient_phone": "+1-555-0100",
    "reason": "Annual checkup"
  }
}
```

**search_faq**
```python
{
  "action": "search_faq",
  "parameters": {
    "query": "What insurance do you accept?"
  }
}
```

## Scheduling Logic

### Available Slot Determination

1. **Check Day Validity**
   - Verify day is in working hours
   - Check against blocked dates (holidays)

2. **Generate Time Slots**
   - Start from opening time
   - Create slots matching appointment duration
   - Increment by 15 minutes for flexibility

3. **Filter Unavailable**
   - Check against existing bookings
   - Ensure no overlap with break times
   - Mark slots as available/unavailable

### Appointment Type Handling

Each type has specific duration:
- Consultation: 30 min
- Follow-up: 15 min
- Physical: 45 min
- Specialist: 60 min

Slots are generated dynamically based on selected type.

### Conflict Prevention

- Check all existing appointments for date
- Detect time overlap using interval comparison
- Block slots that conflict
- Prevent double-booking

## Testing

### Conversation Examples

**Example 1: Successful Booking**
```
User: I need to see the doctor
Agent: I'd be happy to help! What's the main reason for your visit?
User: I've been having headaches
Agent: For persistent headaches, I'd recommend a general consultation (30 minutes). Does that work?
User: Yes
Agent: Great! When would you like to come in?
User: Tomorrow afternoon
Agent: [Shows available afternoon slots]
User: 2:00 PM works
Agent: [Collects patient details]
Agent: [Confirms booking with confirmation code]
```

**Example 2: FAQ During Booking**
```
User: I want to book an appointment
Agent: What brings you in today?
User: Actually, what insurance do you accept?
Agent: [Answers from RAG] We accept Blue Cross, Aetna, Cigna, UnitedHealthcare, and Medicare.
Agent: Now, for your appointment - what brings you in?
[Continues booking flow]
```

**Example 3: No Available Slots**
```
User: Can I see the doctor today?
Agent: Unfortunately, we don't have slots available today. However, I have several options tomorrow: 9:00 AM, 11:30 AM, 2:00 PM.
Would any of these work? For urgent concerns, you can call +1-555-123-4567.
```

### Edge Cases Covered

1. **No Available Slots**: Offers alternatives, suggests calling office
2. **User Changes Mind**: Gracefully handles mid-booking changes
3. **Ambiguous Times**: Clarifies "tomorrow morning", "around 3", etc.
4. **Invalid Input**: Past dates, non-existent dates, outside business hours
5. **API Failures**: Graceful degradation with helpful messages
6. **Context Switching**: FAQ → Booking → FAQ seamlessly

## API Documentation

### POST /api/chat

Main chat endpoint for conversing with the agent.

**Request:**
```json
{
  "message": "I need to schedule an appointment",
  "session_id": "optional-session-id"
}
```

**Response:**
```json
{
  "response": "I'd be happy to help you schedule an appointment! What's the main reason for your visit today?",
  "session_id": "session_xxx",
  "intent": "scheduling",
  "appointment_details": null
}
```

### GET /api/health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "appointment-scheduling-agent"
}
```

## File Structure

```
appointment-scheduling-agent/
├── backend/
│   ├── agent/
│   │   ├── scheduling_agent.py    # Main agent logic
│   │   └── prompts.py              # System prompts
│   ├── api/
│   │   ├── chat.py                 # Chat endpoints
│   │   └── calendly_integration.py # Mock Calendly API
│   ├── rag/
│   │   ├── embeddings.py           # Embedding generation
│   │   ├── vector_store.py         # Pinecone integration
│   │   └── faq_rag.py              # RAG system
│   ├── models/
│   │   └── schemas.py              # Pydantic models
│   └── main.py                     # FastAPI app
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx
│   │   │   └── AppointmentConfirmation.jsx
│   │   ├── App.js
│   │   └── index.js
│   └── package.json
├── data/
│   ├── clinic_info.json            # FAQ data
│   └── doctor_schedule.json        # Schedule configuration
├── .env                             # Environment variables
├── .env.example
├── requirements.txt
└── README.md
```

## Environment Variables

```bash
# LLM Configuration
OPENROUTER_API_KEY=sk-or-v1-xxx
OPENROUTER_MODEL=openai/gpt-oss-20b

# Pinecone Configuration
PINECONE_API_KEY=pcsk_xxx
PINECONE_INDEX=booking-agent-beta
PINECONE_NAMESPACE=__default__
PINECONE_EMBEDDING_MODEL=text-embedding-3-large

# Clinic Configuration
CLINIC_NAME=HealthCare Plus Clinic
CLINIC_PHONE=+1-555-123-4567
TIMEZONE=America/New_York

# Application
BACKEND_PORT=8000
FRONTEND_PORT=3000
CORS_ORIGINS=http://localhost:3000
```

## Key Features Implementation

### Natural Conversation
- Context-aware responses
- Empathetic tone for healthcare setting
- Smooth transitions between topics
- Maintains conversation history

### Smart Scheduling
- Understands "morning", "afternoon", "evening"
- Handles "tomorrow", "next week" gracefully
- Suggests slots based on preferences
- Explains reasoning ("I found morning slots since you prefer mornings")

### Seamless Context Switching
- User asks FAQ mid-booking → answers, returns to booking
- Multiple FAQs in a row → maintains booking context
- Booking after FAQ → smooth transition

### Error Handling
- API failures → graceful fallback
- Invalid dates → polite correction
- No slots → clear alternatives
- Network issues → user-friendly messages

## Development Notes

### Adding New FAQ Categories

1. Update `data/clinic_info.json` with new information
2. Restart backend to re-index data
3. FAQs automatically available through RAG

### Modifying Working Hours

Edit `data/doctor_schedule.json`:
```json
{
  "working_hours": {
    "monday": {"start": "08:00", "end": "18:00"}
  }
}
```

### Adding Appointment Types

Update both:
1. `data/clinic_info.json` - appointment_types section
2. `backend/api/calendly_integration.py` - appointment_durations

## Performance Considerations

- **Vector Search**: Top-k=3 provides good balance of relevance and speed
- **Embedding Cache**: Same queries reuse embeddings
- **Session Management**: In-memory storage (consider Redis for production)
- **Batch Processing**: Clinic data embedded in batches of 100

## Limitations & Future Improvements

**Current Limitations:**
- Session state stored in-memory (not persistent)
- Mock Calendly API (not real calendar integration)
- No payment processing
- No SMS notifications

**Potential Improvements:**
- Add Redis for session persistence
- Integrate real Calendly API
- Add email/SMS confirmations
- Support multiple doctors
- Multi-language support
- Voice interface
- Calendar sync (Google Calendar, iCal)

## Troubleshooting

**Backend won't start:**
- Check Python version: `python --version` (need 3.10+)
- Verify environment variables in `.env`
- Check Pinecone API key validity

**Frontend won't connect:**
- Verify backend is running on port 8000
- Check CORS settings in backend
- Verify `REACT_APP_API_URL` in `frontend/.env`

**RAG not working:**
- Check Pinecone index exists
- Verify API key is valid
- Check vector store initialization logs

**Embeddings failing:**
- Verify OpenRouter API key
- Check embedding model name matches
- Ensure sufficient API credits

## Credits

Built with:
- FastAPI
- React
- OpenRouter (LLM)
- Pinecone (Vector DB)
- OpenAI Embeddings

## License

MIT License - Built for Lyzr Assessment
