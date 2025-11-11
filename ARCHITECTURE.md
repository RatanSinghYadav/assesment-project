# System Architecture

## Overview

The Medical Appointment Scheduling Agent is a full-stack application that combines a React frontend with a FastAPI backend, powered by OpenRouter LLM and Pinecone vector database for intelligent conversation and FAQ answering.

## Architecture Diagram

```
┌───────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE                                │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │              React Frontend (Port 3000)                       │   │
│  │  ┌────────────────┐  ┌──────────────────────────────────┐   │   │
│  │  │ ChatInterface  │  │  AppointmentConfirmation         │   │   │
│  │  │                │  │                                  │   │   │
│  │  │ - Message List │  │  - Booking Details Display       │   │   │
│  │  │ - Input Field  │  │  - Confirmation Code             │   │   │
│  │  │ - Send Button  │  │  - Success Animation             │   │   │
│  │  └────────────────┘  └──────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬──────────────────────────────────────┘
                              │
                         HTTP/REST
                         (Axios)
                              │
                              ▼
┌───────────────────────────────────────────────────────────────────────┐
│                     BACKEND API LAYER                                  │
│                 FastAPI (Python 3.10+, Port 8000)                      │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    API Endpoints                              │   │
│  │  POST /api/chat  ─────┐                                       │   │
│  │  GET  /api/health     │                                       │   │
│  │  GET  /docs           │  (Automatic API documentation)        │   │
│  └───────────────────────┼───────────────────────────────────────┘   │
│                          │                                            │
│                          ▼                                            │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │              SCHEDULING AGENT CORE                            │   │
│  │                                                               │   │
│  │  ┌─────────────────────────────────────────────────────┐    │   │
│  │  │         Conversation Manager                         │    │   │
│  │  │  - Session Management                               │    │   │
│  │  │  - Context Tracking                                 │    │   │
│  │  │  - Phase Management (Greeting → Understanding       │    │   │
│  │  │    → Slot Recommendation → Booking)                 │    │   │
│  │  │  - History Maintenance                              │    │   │
│  │  └────────────┬────────────────────────────────────────┘    │   │
│  │               │                                              │   │
│  │               ▼                                              │   │
│  │  ┌─────────────────────────────────────────────────────┐    │   │
│  │  │         LLM Integration (OpenRouter)                │    │   │
│  │  │  Model: openai/gpt-oss-20b                          │    │   │
│  │  │  - Prompt Engineering                               │    │   │
│  │  │  - Intent Detection                                 │    │   │
│  │  │  - Response Generation                              │    │   │
│  │  │  - Tool Call Parsing                                │    │   │
│  │  └────────────┬────────────────────────────────────────┘    │   │
│  │               │                                              │   │
│  │      Tool Selection & Execution                              │   │
│  │               │                                              │   │
│  │   ┌───────────┼───────────┬──────────────────────────┐      │   │
│  │   │           │           │                          │      │   │
│  └───┼───────────┼───────────┼──────────────────────────┼──────┘   │
│      │           │           │                          │          │
│      ▼           ▼           ▼                          ▼          │
│  ┌────────┐ ┌─────────┐ ┌──────────┐          ┌──────────────┐   │
│  │  FAQ   │ │Calendar │ │Available │          │   Booking    │   │
│  │ Search │ │  Check  │ │  Slots   │          │  Confirmation│   │
│  │  Tool  │ │  Tool   │ │  Tool    │          │     Tool     │   │
│  └───┬────┘ └────┬────┘ └────┬─────┘          └──────┬───────┘   │
│      │           │            │                       │           │
└──────┼───────────┼────────────┼───────────────────────┼───────────┘
       │           │            │                       │
       │           │            │                       │
       ▼           ▼            ▼                       ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        DATA & SERVICES LAYER                          │
│                                                                       │
│  ┌─────────────────────────────┐    ┌───────────────────────────┐  │
│  │     RAG System (FAQ)         │    │   Mock Calendly API       │  │
│  │                             │    │                           │  │
│  │  ┌──────────────────────┐   │    │  ┌─────────────────────┐  │  │
│  │  │  FAQ RAG Pipeline    │   │    │  │  Availability Check │  │  │
│  │  │                      │   │    │  │  - Working Hours    │  │  │
│  │  │ 1. Query Embedding   │   │    │  │  - Blocked Dates    │  │  │
│  │  │ 2. Vector Search     │   │    │  │  - Existing Bookings│  │  │
│  │  │ 3. Context Retrieval │   │    │  │  - Break Times      │  │  │
│  │  │ 4. Answer Generation │   │    │  └─────────────────────┘  │  │
│  │  └──────┬───────────────┘   │    │                           │  │
│  │         │                   │    │  ┌─────────────────────┐  │  │
│  │         ▼                   │    │  │  Appointment Booking │  │  │
│  │  ┌──────────────────────┐   │    │  │  - Slot Validation  │  │  │
│  │  │  Embedding Generator │   │    │  │  - Conflict Check   │  │  │
│  │  │  Model:              │   │    │  │  - Confirmation Gen │  │  │
│  │  │  text-embedding-     │   │    │  └─────────────────────┘  │  │
│  │  │  3-large (1024 dim)  │   │    │                           │  │
│  │  └──────┬───────────────┘   │    └───────────────────────────┘  │
│  │         │                   │                                    │
│  │         ▼                   │                                    │
│  │  ┌──────────────────────┐   │                                    │
│  │  │  Pinecone Vector DB  │   │    ┌───────────────────────────┐  │
│  │  │                      │   │    │    Static Data Files      │  │
│  │  │  - Index: booking-   │   │    │                           │  │
│  │  │    agent-beta        │   │    │  ┌─────────────────────┐  │  │
│  │  │  - Namespace:        │   │    │  │  clinic_info.json   │  │  │
│  │  │    __default__       │   │    │  │  - Clinic Details   │  │  │
│  │  │  - Dimension: 1024   │   │    │  │  - Insurance Info   │  │  │
│  │  │  - Metric: Cosine    │   │    │  │  - Visit Prep       │  │  │
│  │  │                      │   │    │  │  - Policies         │  │  │
│  │  │  Stored Documents:   │   │    │  │  - FAQs             │  │  │
│  │  │  - Clinic Details    │   │    │  └─────────────────────┘  │  │
│  │  │  - Insurance/Billing │   │    │                           │  │
│  │  │  - Visit Preparation │   │    │  ┌─────────────────────┐  │  │
│  │  │  - Policies          │   │    │  │ doctor_schedule.json│  │  │
│  │  │  - Appointment Types │   │    │  │  - Working Hours    │  │  │
│  │  │  - FAQs             │   │    │  │  - Break Times      │  │  │
│  │  └──────────────────────┘   │    │  │  - Blocked Dates    │  │  │
│  │                             │    │  │  - Existing Appts   │  │  │
│  └─────────────────────────────┘    │  └─────────────────────┘  │  │
│                                     └───────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend Layer (React)

**ChatInterface Component:**
- Manages WebSocket/HTTP communication with backend
- Displays conversation history
- Handles user input and message sending
- Implements typing indicators and loading states
- Auto-scrolls to latest message

**AppointmentConfirmation Component:**
- Displays booking confirmation banner
- Shows appointment details (date, time, patient)
- Displays confirmation code
- Animated success state

### 2. Backend API Layer (FastAPI)

**Main Application (main.py):**
- FastAPI app initialization
- CORS middleware configuration
- Route registration
- Startup event for vector DB initialization

**Chat API (api/chat.py):**
- POST /api/chat endpoint
- Session management
- Request/response validation
- Error handling

### 3. Scheduling Agent Core

**Conversation Manager:**
- Maintains session state per user
- Tracks conversation phase
- Stores collected information (appointment type, date, patient info)
- Manages conversation history

**LLM Integration:**
- OpenRouter API client
- System prompt injection
- Message history management
- Tool call detection and parsing
- Response formatting

**Tool Execution:**
- Parses JSON tool calls from LLM
- Routes to appropriate tool handler
- Formats tool results for LLM
- Handles tool execution errors

### 4. RAG System

**FAQ Pipeline:**
1. **Query Processing**: User question received
2. **Embedding Generation**: Convert query to 1024-dim vector
3. **Vector Search**: Semantic search in Pinecone (top-k=3)
4. **Context Assembly**: Format retrieved documents
5. **LLM Answer**: Generate natural language response

**Vector Store:**
- Pinecone serverless index
- Document chunking by semantic category
- Metadata storage for source tracking
- Automatic initialization on startup

**Embeddings:**
- OpenAI text-embedding-3-large via OpenRouter
- 1024 dimensions
- Cosine similarity metric
- Batch processing capability

### 5. Calendly Integration

**Mock API Implementation:**
- Simulates real Calendly API behavior
- In-memory booking storage
- Dynamic slot generation
- Conflict detection algorithm

**Availability Logic:**
```python
for each time slot in working hours:
    if slot overlaps with existing booking:
        mark unavailable
    if slot is during break time:
        skip
    if slot is on blocked date:
        return empty
    else:
        mark available
```

**Booking Logic:**
```python
1. Validate slot availability
2. Generate unique booking ID
3. Calculate end time based on appointment type
4. Create booking record
5. Add to existing appointments
6. Return confirmation
```

## Data Flow

### Booking Appointment Flow

```
User: "I need to schedule an appointment"
    │
    ▼
Frontend: Send to /api/chat
    │
    ▼
Backend: Receive message
    │
    ▼
Agent: Analyze intent → "scheduling"
    │
    ▼
Agent: Current phase → "greeting"
    │
    ▼
LLM: Generate response asking for reason
    │
    ▼
User: "I have headaches"
    │
    ▼
Agent: Update phase → "understanding"
    │
    ▼
Agent: Determine appointment type → "consultation"
    │
    ▼
LLM: Ask for date preference
    │
    ▼
User: "Tomorrow afternoon"
    │
    ▼
Agent: Parse date → "2024-01-16"
    │
    ▼
Agent: Call check_availability tool
    │
    ▼
Calendly API: Generate available slots
    │
    ▼
Agent: Update phase → "slot_recommendation"
    │
    ▼
LLM: Present 3-5 afternoon slots
    │
    ▼
User: "2:00 PM works"
    │
    ▼
Agent: Store selected_slot
    │
    ▼
Agent: Update phase → "booking_confirmation"
    │
    ▼
LLM: Request patient details
    │
    ▼
User: Provides name, email, phone
    │
    ▼
Agent: Collect all details
    │
    ▼
LLM: Confirm details with user
    │
    ▼
User: "Yes, confirm"
    │
    ▼
Agent: Call book_appointment tool
    │
    ▼
Calendly API: Create booking
    │
    ▼
Agent: Update phase → "completed"
    │
    ▼
LLM: Send confirmation message
    │
    ▼
Frontend: Display confirmation banner
```

### FAQ Query Flow

```
User: "What insurance do you accept?"
    │
    ▼
Frontend: Send to /api/chat
    │
    ▼
Backend: Receive message
    │
    ▼
Agent: Analyze intent → "faq"
    │
    ▼
Agent: Call search_faq tool
    │
    ▼
RAG: Generate query embedding
    │
    ▼
Pinecone: Vector similarity search
    │
    ▼
Pinecone: Return top 3 matches
    │
    ▼
RAG: Format context from matches
    │
    ▼
LLM: Generate answer with context
    │
    ▼
Agent: Return response
    │
    ▼
Frontend: Display answer
    │
    ▼
Agent: Maintain booking context if active
```

## Technology Choices & Rationale

**FastAPI:**
- High performance (async/await support)
- Automatic API documentation
- Built-in validation with Pydantic
- Easy WebSocket support for future enhancements

**OpenRouter with gpt-oss-20b:**
- Free tier available
- Good balance of capability and cost
- Supports tool calling (function calling)
- Reliable API

**Pinecone:**
- Serverless option (no infrastructure management)
- Fast vector similarity search
- Generous free tier
- Easy integration

**React:**
- Component-based architecture
- Rich ecosystem
- Good performance
- Easy state management

**text-embedding-3-large:**
- High-quality embeddings (1024 dimensions)
- Better semantic understanding
- OpenAI's latest embedding model
- Good performance/cost ratio

## Security Considerations

**API Keys:**
- Stored in .env file (not committed to git)
- Loaded at runtime only
- Never exposed to frontend

**CORS:**
- Configured for specific origins
- Prevents unauthorized access
- Production: should use environment-specific origins

**Input Validation:**
- Pydantic models validate all API inputs
- SQL injection prevented (no SQL database)
- XSS prevented by React's auto-escaping

**Session Management:**
- Unique session IDs generated
- No sensitive data in session ID
- Sessions isolated per user

## Scalability Considerations

**Current Architecture:**
- In-memory session storage
- Single backend instance
- Mock database (booking storage)

**Production Scaling:**
- Add Redis for session storage
- Horizontal scaling with load balancer
- Real database (PostgreSQL) for bookings
- Caching layer for frequent FAQ queries
- Rate limiting for API endpoints
- CDN for frontend static assets

## Monitoring & Observability

**Logging:**
- FastAPI automatic request logging
- Custom logs for tool execution
- Error tracking for failed operations

**Future Enhancements:**
- Application Performance Monitoring (APM)
- Error tracking (Sentry)
- Analytics dashboard
- User behavior tracking
- API usage metrics

## Testing Strategy

**Unit Tests:**
- Individual tool functions
- RAG pipeline components
- Calendly API methods

**Integration Tests:**
- End-to-end conversation flows
- API endpoint testing
- Database operations

**Edge Case Tests:**
- No available slots
- Invalid dates
- API failures
- Context switching scenarios
