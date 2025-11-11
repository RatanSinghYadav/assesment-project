# Quick Start Guide

## 1. Installation (5 minutes)

### Backend Dependencies
```bash
pip install -r requirements.txt
```

### Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

## 2. Start Application

### Option A: Using Batch Files (Windows)

**Terminal 1 - Backend:**
```bash
start_backend.bat
```

**Terminal 2 - Frontend:**
```bash
start_frontend.bat
```

### Option B: Manual Start

**Terminal 1 - Backend:**
```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

## 3. Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 4. Test the Agent

Try these conversation examples:

### Example 1: Book Appointment
```
You: I need to schedule an appointment
Agent: I'd be happy to help! What's the main reason for your visit?
You: I've been having headaches
Agent: For persistent headaches, I'd recommend a general consultation...
[Continue conversation to book]
```

### Example 2: Ask FAQ
```
You: What insurance do you accept?
Agent: [Answers from knowledge base]
```

### Example 3: FAQ During Booking
```
You: I want to book an appointment
Agent: What brings you in today?
You: What are your hours?
Agent: [Answers FAQ]
Agent: Now, for your appointment - what brings you in?
```

## 5. Configuration

All settings are in `.env` file:

```bash
# Already configured for you:
OPENROUTER_API_KEY=sk-or-v1-xxx
PINECONE_API_KEY=pcsk_xxx
PINECONE_INDEX=booking-agent-beta
```

## 6. Troubleshooting

**Backend won't start:**
```bash
# Check Python version
python --version  # Should be 3.10+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Frontend won't start:**
```bash
cd frontend
rm -rf node_modules
npm install
npm start
```

**Pinecone errors:**
- The index will be created automatically on first run
- Wait 30 seconds after startup for data to be indexed
- Check Pinecone dashboard: https://app.pinecone.io/

## 7. Project Structure

```
├── backend/          # FastAPI backend
│   ├── agent/       # Scheduling agent logic
│   ├── api/         # API endpoints
│   ├── rag/         # RAG system
│   └── main.py      # Entry point
├── frontend/        # React frontend
│   └── src/
│       └── components/  # React components
├── data/            # Clinic data & schedules
├── tests/           # Test files
└── .env             # Configuration (API keys)
```

## 8. Key Features to Test

✅ Natural conversation flow
✅ Smart slot recommendations
✅ FAQ answering (insurance, parking, hours)
✅ Context switching (FAQ during booking)
✅ Edge cases (no slots, invalid dates)
✅ Appointment confirmation
✅ Beautiful chat UI

## 9. Sample Test Data

**Working Days:**
- Monday-Friday: 8 AM - 6 PM
- Saturday: 9 AM - 1 PM
- Sunday: Closed

**Appointment Types:**
- General Consultation: 30 min
- Follow-up: 15 min
- Physical Exam: 45 min
- Specialist: 60 min

**Example Booking:**
- Date: Any weekday
- Time: Try afternoon slots
- Name: John Doe
- Email: john@example.com
- Phone: +1-555-0100

## 10. Next Steps

1. Review [README.md](README.md) for detailed documentation
2. Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
3. Run tests: `python tests/test_agent.py`
4. Explore API docs at http://localhost:8000/docs

## Need Help?

- Backend logs: Check terminal running backend
- Frontend logs: Check browser console (F12)
- API errors: Check http://localhost:8000/docs

Happy testing! 🚀
