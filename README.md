# OfferDrill MVP 🎯

An AI-powered mock interview generator that analyzes job offers and creates personalized technical interviews using semantic search and LLM evaluation.

## Features

- 📄 **Job Offer Analysis**: Extracts company, role, tech stack, and seniority from raw job offers
- 🤖 **AI-Generated Questions**: Uses GPT-4 to create personalized interview questions
- 🔍 **Semantic Search (RAG)**: pgvector-powered semantic search to find relevant interview questions from a pre-seeded database
- ⭐ **Intelligent Evaluation**: LLM-based answer scoring (0-10) with detailed feedback  
- 📊 **Comprehensive Summary**: Category-wise breakdown, strengths, and improvement areas
- 🎨 **Clean Frontend**: Simple, responsive HTML/JS interface (no frameworks)

## Tech Stack

- **Backend**: Python + FastAPI
- **Database**: PostgreSQL + pgvector (for semantic search)
- **AI**: OpenAI API (GPT-4 + text-embedding)
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **Server**: Uvicorn

## Project Structure

```
OfferDrill/
├── backend/
│   ├── main.py              # FastAPI application with all endpoints
│   ├── models.py            # SQLAlchemy ORM models
│   ├── database.py          # DB connection and initialization
│   ├── rag.py               # RAG pipeline using pgvector
│   ├── interview.py         # LLM logic for questions & evaluation
│   └── seed_db.py           # Database seeding script (24 questions)
├── frontend/
│   └── index.html           # Single-page application
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Prerequisites

Before starting, ensure you have:

1. **Python 3.9+** installed
2. **PostgreSQL 14+** with pgvector extension
3. **OpenAI API Key** (GPT-4 access required)

### Installing PostgreSQL with pgvector

**Windows (using WSL or native PostgreSQL):**
```bash
# If using WSL:
sudo apt-get install postgresql postgresql-contrib

# Enable pgvector extension
sudo -u postgres psql -c "CREATE EXTENSION IF NOT EXISTS vector;"

# Or if using native PostgreSQL installer, connect to postgres and run:
CREATE EXTENSION vector;
```

**macOS (using Homebrew):**
```bash
brew install postgresql
brew services start postgresql

# Create database
createdb offerdrill

# Connect and enable pgvector
psql offerdrill
```

Then in psql:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

## Setup Instructions

### 1. Clone and Navigate to Project

```bash
cd OfferDrill
```

### 2. Create Python Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and update with your credentials:

```bash
# Copy the template
cp .env.example .env

# Edit .env with your details:
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/offerdrill
OPENAI_API_KEY=sk-...your-key-here...
DEBUG=True
HOST=127.0.0.1
PORT=8000
```

### 5. Create PostgreSQL Database

```bash
# Using PostgreSQL command line
createdb offerdrill

# Or using psql:
psql -U postgres -c "CREATE DATABASE offerdrill;"
```

### 6. Seed the Interview Database

Run the seeding script to populate 24 pre-made interview questions with embeddings:

```bash
cd backend
python seed_db.py
```

You should see output like:
```
🔧 Initializing database...
✓ Database initialized successfully
📚 Seeding interview questions...
  [1/24] Processing: Implement a function to find the longest...
  ...
✅ Successfully seeded 24 interview questions!

📊 Seeding Summary:
  - Algorithms: 5
  - System Design: 5
  - Databases: 5
  - APIs: 5
  - Behavioral: 4
  - Total: 24

✨ Database is ready to use!
```

## Running the Application

### Start the Backend Server

```bash
cd backend
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
✓ OfferDrill API is running
```

### Open the Frontend

1. **Option 1**: Open `frontend/index.html` directly in your browser
2. **Option 2**: Use a local server (recommended to avoid CORS issues):
   ```bash
   # Using Python
   cd frontend
   python -m http.server 8001
   # Then visit http://localhost:8001
   ```

## How to Use

### Step 1: Paste Job Offer
- Go to the app and paste a complete job offer or job description
- Click "Process Job Offer & Create Interview"

### Step 2: Review Interview Details
- The system extracts:
  - Company name
  - Job role
  - Technology stack
  - Seniority level
- Click "Start Interview" to begin

### Step 3: Answer Questions
- You'll get 7 personalized technical questions
- Categories include: Algorithms, System Design, Databases, APIs, Behavioral
- Answer each question thoroughly (take 5-10 min per question)
- Click "Submit All Answers & Get Results"

### Step 4: Review Results
- **Overall Score**: 0-10 scale
- **Category Breakdown**: Scores per topic
- **Assessment**: AI-generated overall impression
- **Strengths**: What you did well
- **Areas for Improvement**: Focus areas
- **Recommendations**: Next steps

### Step 5: View Detailed Feedback
- Click "View All Answers" to see each answer with scored feedback
- Use feedback to practice and improve

## API Endpoints

### POST `/extract-offer`
Extract job information from offer text
```bash
curl -X POST http://localhost:8000/extract-offer \
  -H "Content-Type: application/json" \
  -d '{"job_offer_text": "..."}'
```

### POST `/generate-interview`
Generate interview questions for a session
```bash
curl -X POST http://localhost:8000/generate-interview?session_id=1&num_questions=7
```

### POST `/submit-answer`
Submit an answer for evaluation
```bash
curl -X POST http://localhost:8000/submit-answer \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": 1,
    "question_id": 1,
    "answer_text": "..."
  }'
```

### GET `/summary/{session_id}`
Get comprehensive interview summary
```bash
curl http://localhost:8000/summary/1
```

### GET `/session/{session_id}`
Get full session data with all questions and answers
```bash
curl http://localhost:8000/session/1
```

## Database Schema

### Tables

**interview_sessions**: Main interview records
- session_id, company_name, job_role, tech_stack, seniority_level, overall_score

**sample_questions**: Pre-seeded questions with embeddings
- id, question_text, category, difficulty, tech_stack, embedding (pgvector)

**interview_questions**: Generated questions for each session
- id, session_id, question_text, category, question_number

**user_answers**: User answers and evaluations
- id, session_id, question_id, answer_text, score, feedback

## RAG System Details

The RAG (Retrieval-Augmented Generation) pipeline works as follows:

1. **Vector Embeddings**: Job offer extracts and questions are converted to embeddings using OpenAI's `text-embedding-3-small` model
2. **Semantic Search**: Uses pgvector's cosine distance to find similar questions from the 24 pre-seeded questions
3. **Question Generation**: GPT-4 uses retrieved similar questions as context to generate new, personalized questions
4. **Answer Evaluation**: GPT-4 evaluates answers based on question context, role, and tech stack

## Sample Categories

Pre-seeded questions cover:

- 🔢 **Algorithms** (5): Strings, arrays, trees, search, sorting
- 🏗️ **System Design** (5): Rate limiting, URL shortening, real-time chat, CDN, analytics
- 🗄️ **Databases** (5): CAP theorem, indexing, transactions, schema design, SQL vs NoSQL
- 🔌 **APIs** (5): REST design, GraphQL, versioning, authentication, file uploads
- 🤝 **Behavioral** (4): Problem-solving, learning, conflicts, failures

## Troubleshooting

### "Connection refused" when connecting to PostgreSQL
- Ensure PostgreSQL is running: `sudo systemctl start postgresql` (Linux)
- Check DATABASE_URL is correct in .env

### "pgvector extension not found"
```sql
-- Connect to your database and run:
CREATE EXTENSION IF NOT EXISTS vector;
```

### "Invalid OpenAI API key"
- Verify OPENAI_API_KEY in .env is correct
- Ensure you have GPT-4 access (paid tier required)

### CORS errors in frontend
- Use a local HTTP server instead of file:// protocol
- Modify FastAPI CORS settings in `main.py` if needed

### "No module named 'pgvector'"
```bash
pip install pgvector
```

## Configuration

### Adjusting Interview Parameters

In `backend/interview.py`, modify `generate_interview_questions()`:

```python
# Change number of questions
generate_interview_questions(db, session, num_questions=10)

# Change question categories
categories = ["algorithms", "system_design"]  # Custom selection
```

### Changing Embedding Model

In `backend/rag.py`, update:
```python
EMBEDDING_MODEL = "text-embedding-3-large"  # More powerful but slower/costlier
```

### Adjusting Similarity Threshold

In `backend/rag.py`, `search_similar_questions()`:
```python
similarity_threshold=0.6  # Higher = more strict matching
```

## Cost Estimation

**Per Interview Average**:
- Job offer extraction: ~$0.01
- Embedding generation (7 questions + processing): ~$0.03
- LLM evaluation (answer scoring + feedback): ~$0.05
- **Total: ~$0.09 per full interview**

Using [OpenAI Pricing](https://openai.com/pricing):
- GPT-4: $0.03/1K input tokens
- Embeddings: $0.02/1M tokens

## Future Enhancements

- 🔐 User authentication and interview history
- 🌐 Deploy to cloud (Heroku, Render)
- 📈 Analytics dashboard
- 🎤 Voice input/output support
- 🤖 Multi-LLM support (Claude, Gemini)
- 💾 Export results as PDF
- 🌍 Multi-language interviews

## Contributing

This is an MVP. Feel free to extend it!

## License

MIT License - Use freely for personal projects

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API response status codes
3. Check logs in FastAPI terminal output

---

**Made with ❤️ using FastAPI + OpenAI + pgvector**
