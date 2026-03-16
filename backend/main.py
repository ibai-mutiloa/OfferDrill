"""
FastAPI main application for OfferDrill MVP.
Endpoints:
- POST /extract-offer - Extract job info and create interview session
- GET /interview/{session_id} - Get interview questions
- POST /submit-answer - Submit answer to a question
- GET /summary/{session_id} - Get final interview summary
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Import our modules
from database import init_db, get_db, engine
from models import Base, InterviewSession, InterviewQuestion, UserAnswer
from interview import extract_job_info, generate_interview_questions, evaluate_answer, generate_interview_summary
import rag

load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="OfferDrill",
    description="AI-powered mock interview generator",
    version="0.1.0"
)

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response
class JobOfferRequest(BaseModel):
    job_offer_text: str


class AnswerSubmission(BaseModel):
    session_id: int
    question_id: int
    answer_text: str


class InterviewQuestionResponse(BaseModel):
    id: int
    question_number: int
    question_text: str
    category: str


class AnswerEvaluation(BaseModel):
    question_id: int
    score: float
    feedback: str


class InterviewSessionResponse(BaseModel):
    id: int
    company_name: str
    job_role: str
    tech_stack: List[str]
    seniority_level: str
    questions: List[InterviewQuestionResponse]


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    init_db()
    print("✓ OfferDrill API is running")


@app.get("/")
async def root():
    """Health check"""
    return {
        "name": "OfferDrill MVP",
        "status": "running",
        "version": "0.1.0"
    }


@app.post("/extract-offer")
async def extract_offer(request: JobOfferRequest, db: Session = Depends(get_db)):
    """
    Extract information from job offer and create interview session.
    
    Returns:
    - session_id: Created interview session ID
    - company, role, tech_stack, seniority info
    """
    
    try:
        # Extract job information using GPT
        extracted = extract_job_info(request.job_offer_text)
        
        # Create interview session
        session = InterviewSession(
            job_offer_text=request.job_offer_text,
            company_name=extracted.get("company", "Unknown"),
            job_role=extracted.get("role", "Unknown"),
            tech_stack=extracted.get("tech_stack", []),
            seniority_level=extracted.get("seniority_level", "Mid")
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return {
            "session_id": session.id,
            "company": session.company_name,
            "role": session.job_role,
            "tech_stack": session.tech_stack,
            "seniority_level": session.seniority_level,
            "message": "Job offer processed. Ready to generate interview."
        }
    
    except Exception as e:
        print(f"Error extracting offer: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/generate-interview")
async def generate_interview(session_id: int, num_questions: int = 7, db: Session = Depends(get_db)):
    """
    Generate personalized interview questions for a session.
    Uses RAG to find relevant questions from the database.
    
    Returns:
    - List of interview questions
    """
    
    try:
        # Get the session
        session = db.query(InterviewSession).filter(
            InterviewSession.id == session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Interview session not found")
        
        # Generate questions (max 7)
        num_questions = min(num_questions, 7)
        questions = generate_interview_questions(db, session, num_questions)
        
        return {
            "session_id": session_id,
            "total_questions": len(questions),
            "questions": [
                {
                    "id": q.id,
                    "number": q.question_number,
                    "text": q.question_text,
                    "category": q.category
                }
                for q in questions
            ]
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error generating interview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/submit-answer")
async def submit_answer(request: AnswerSubmission, db: Session = Depends(get_db)):
    """
    Submit an answer to an interview question.
    Evaluates the answer using GPT and stores result.
    
    Returns:
    - score (0-10)
    - feedback
    """
    
    try:
        # Get the question
        question = db.query(InterviewQuestion).filter(
            InterviewQuestion.id == request.question_id
        ).first()
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        # Get the session for context
        session = db.query(InterviewSession).filter(
            InterviewSession.id == request.session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Evaluate answer using LLM
        context = f"Position: {session.job_role} at {session.company_name}. Tech stack: {', '.join(session.tech_stack)}"
        score, feedback = evaluate_answer(
            question.question_text,
            request.answer_text,
            context
        )
        
        # Store answer in database
        user_answer = UserAnswer(
            session_id=request.session_id,
            question_id=request.question_id,
            answer_text=request.answer_text,
            score=score,
            feedback=feedback
        )
        
        db.add(user_answer)
        db.flush()  # Flush so the new answer is visible in the next query
        
        # Update session overall score: compute true mean across all submitted answers
        scores = db.query(UserAnswer.score).filter(
            UserAnswer.session_id == request.session_id,
            UserAnswer.score != None
        ).all()
        session.overall_score = sum(s[0] for s in scores) / len(scores)
        db.commit()
        
        return {
            "question_id": request.question_id,
            "score": round(score, 2),
            "feedback": feedback,
            "message": "Answer evaluated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error evaluating answer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/summary/{session_id}")
async def get_summary(session_id: int, db: Session = Depends(get_db)):
    """
    Get final interview summary with score and feedback.
    Includes strengths, areas for improvement, and recommendations.
    
    Returns:
    - overall_score
    - category_scores
    - assessment
    - strengths
    - areas_for_improvement
    - recommendation
    """
    
    try:
        session = db.query(InterviewSession).filter(
            InterviewSession.id == session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Generate comprehensive summary
        summary = generate_interview_summary(db, session)
        
        return summary
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error generating summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/session/{session_id}")
async def get_session(session_id: int, db: Session = Depends(get_db)):
    """
    Get full session details with questions and answers.
    """
    
    try:
        session = db.query(InterviewSession).filter(
            InterviewSession.id == session_id
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get all questions and answers
        questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.session_id == session_id
        ).all()
        
        answers = db.query(UserAnswer).filter(
            UserAnswer.session_id == session_id
        ).all()
        
        # Format response
        questions_data = []
        for q in questions:
            answer = next((a for a in answers if a.question_id == q.id), None)
            questions_data.append({
                "id": q.id,
                "number": q.question_number,
                "text": q.question_text,
                "category": q.category,
                "answer": {
                    "text": answer.answer_text if answer else None,
                    "score": answer.score if answer else None,
                    "feedback": answer.feedback if answer else None
                } if answer else None
            })
        
        return {
            "session_id": session.id,
            "company": session.company_name,
            "role": session.job_role,
            "tech_stack": session.tech_stack,
            "seniority": session.seniority_level,
            "overall_score": round(session.overall_score, 2),
            "questions": questions_data,
            "total_questions": len(questions),
            "answered_questions": len([a for a in answers if a.score is not None])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error retrieving session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "True") == "True"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug
    )
