# OfferDrill MVP - Quick Start Guide ⚡

Get up and running in 5 minutes!

## Requirements Checklist

- ✅ Python 3.9+
- ✅ PostgreSQL 14+ with pgvector extension
- ✅ OpenAI API Key (GPT-4 access needed)

## 30-Second Setup

### Windows
```bash
# Run the setup script
setup.bat

# Edit .env with your OpenAI API key
# Then start backend:
cd backend
uvicorn main:app --reload
```

### macOS/Linux
```bash
# Run the setup script
bash setup.sh

# Edit .env with your OpenAI API key
# Then start backend:
cd backend
uvicorn main:app --reload
```

## What Each File Does

### Backend (Python)

| File | Purpose |
|------|---------|
| `main.py` | **FastAPI server** - All endpoints here (extract offer, generate interview, submit answer, get summary) |
| `models.py` | **Database schema** - Tables for sessions, questions, answers |
| `database.py` | **DB connection** - Handles PostgreSQL setup and pgvector |
| `rag.py` | **Semantic search** - Finds similar questions using embeddings |
| `interview.py` | **LLM logic** - GPT-4 for generating questions and evaluating answers |
| `seed_db.py` | **Data seeding** - Populates database with 24 sample questions |

### Frontend (Web)

| File | Purpose |
|------|---------|
| `index.html` | **Single-page app** - HTML + CSS + vanilla JavaScript, no frameworks |

### Config

| File | Purpose |
|------|---------|
| `requirements.txt` | **Dependencies** - pip install -r requirements.txt |
| `.env.example` | **Secrets template** - Copy to .env and fill in YOUR keys |
| `.gitignore` | **Git config** - Ignores venv, __pycache__, .env |
| `README.md` | **Full docs** - Detailed setup and API reference |

## API Endpoints

All endpoints return JSON.

```bash
# Extract job info from offer text
POST /extract-offer
{
  "job_offer_text": "We're hiring a Senior Python Developer..."
}

# Generate 7 personalized interview questions
POST /generate-interview?session_id=1&num_questions=7

# Submit answer for evaluation
POST /submit-answer
{
  "session_id": 1,
  "question_id": 42,
  "answer_text": "I would use a hash table because..."
}

# Get final results and summary
GET /summary/1

# Get full session with all Q&A
GET /session/1
```

## User Flow Diagram

```
1. Paste Job Offer (HTML form)
   ↓ POST /extract-offer
2. Backend extracts: company, role, tech stack, seniority
   ↓
3. User clicks "Start Interview"
   ↓ POST /generate-interview
4. Backend generates 7 questions using RAG + GPT-4
   ↓
5. User answers all 7 questions
   ↓ POST /submit-answer (7 times)
6. Backend evaluates each answer with GPT-4
   ↓
7. User clicks "Get Results"
   ↓ GET /summary/1
8. Shows overall score, category breakdown, feedback
   ↓
9. User can view detailed feedback per question
```

## Database Schema Quick View

**interview_sessions**
- id, company_name, job_role, tech_stack, seniority_level, overall_score

**sample_questions** (24 pre-seeded)
- id, question_text, category, difficulty, tech_stack, embedding (vector)

**interview_questions** (generated)
- id, session_id, question_text, category, question_number

**user_answers** (scored)
- id, session_id, question_id, answer_text, score (0-10), feedback

## RAG System (How It Works)

1. **Embedding**: Convert text → vector (OpenAI API)
2. **Search**: Use pgvector cosine distance to find similar questions
3. **Generate**: GPT-4 creates new questions inspired by similar ones
4. **Evaluate**: GPT-4 scores answers based on context

Example: Job requires "Python + React" → System finds Python+React questions → Generates similar new questions → Evaluates answers

## Performance Notes

- Seeding DB: ~15 seconds (generates 24 embeddings)
- Generating interview: ~10 seconds (7 questions with semantic search)
- Evaluating answers: ~30 seconds (7 answers scored)
- **Total per interview: ~45-60 seconds**

## Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| "Connection refused" (DB) | Start PostgreSQL: `sudo systemctl start postgresql` |
| "pgvector not found" | `psql -d offerdrill -c "CREATE EXTENSION vector;"` |
| CORS errors | Use `python -m http.server 8001` for frontend |
| "No OpenAI key" | Add OPENAI_API_KEY to .env |
| Module import errors | `pip install -r requirements.txt` again |

## Tips & Tricks

✅ **Pro Tips**:
- Generate 2-3 different interviews from same job offer to compare
- Use the feedback to research and practice weak areas
- Paste real job offers for realistic practice
- Interview takes 45 min total (5 min per question + evaluation)

⚠️ **Important**:
- Make sure PostgreSQL is running before starting backend
- Don't commit .env to git (has API keys)
- Test with small job offers first to see system in action
- Each interview costs ~$0.10 in OpenAI API usage

## Next Steps After Setup

1. ✅ Backend running on http://localhost:8000
2. ✅ Open frontend at http://localhost:8001 (or file://frontend/index.html)
3. ✅ Paste a job offer
4. ✅ Take a mock interview
5. ✅ Review your score and feedback
6. ✅ Iterate and improve!

---

**Questions?** Check the full README.md for detailed documentation.

**Ready?** Let's drill! 🎯
