"""
Interview generation and evaluation logic using GPT-4.
Handles: generating personalized questions, evaluating answers, creating summaries.
"""

import os
import json
import re
from typing import List, Dict, Tuple
from sqlalchemy.orm import Session, joinedload
from openai import OpenAI
from models import InterviewSession, InterviewQuestion, UserAnswer, SampleQuestion
from rag import search_similar_questions, get_questions_by_category
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def extract_job_info(job_offer_text: str) -> Dict:
    """
    Use GPT to extract key information from job offer.
    Returns: company, role, tech_stack, seniority_level
    """
    prompt = f"""
    Extract key information from this job offer. Return a JSON with these exact fields:
    - company: Company name (string)
    - role: Job title (string)
    - tech_stack: List of technologies/languages mentioned (array of strings)
    - seniority_level: Junior/Mid/Senior (string)
    - key_requirements: Brief list of main requirements (array)

    Job offer:
    {job_offer_text}

    Return ONLY valid JSON, no extra text.
    """
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=500
    )
    
    try:
        # Extract JSON from response
        result_text = response.choices[0].message.content.strip()
        # Try to find JSON in the response
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            extracted = json.loads(json_match.group())
        else:
            extracted = json.loads(result_text)
        return extracted
    except json.JSONDecodeError:
        # Fallback if JSON parsing fails
        return {
            "company": "Unknown",
            "role": "Unknown",
            "tech_stack": [],
            "seniority_level": "Mid",
            "key_requirements": []
        }


def generate_interview_questions(
    db: Session,
    session: InterviewSession,
    num_questions: int = 7
) -> List[InterviewQuestion]:
    """
    Generate personalized interview questions based on job offer.
    Uses RAG to find relevant sample questions as inspiration.
    """
    
    questions_list = []
    categories = ["algorithms", "system_design", "databases", "apis", "behavioral"]
    
    for i, category in enumerate(categories):
        if len(questions_list) >= num_questions:
            break
        
        # Search for relevant questions using RAG
        similar_questions = search_similar_questions(
            db,
            query_text=f"{session.job_role} requires {category}",
            tech_stack=session.tech_stack,
            limit=2
        )
        
        # If no results from semantic search, try category filter
        if not similar_questions:
            similar_questions = get_questions_by_category(
                db,
                category=category,
                tech_stack=session.tech_stack,
                limit=2
            )
        
        # Generate personalized question based on context
        context = f"""
        Job Role: {session.job_role}
        Company: {session.company_name}
        Tech Stack: {', '.join(session.tech_stack)}
        Seniority: {session.seniority_level}
        Category: {category}
        """
        
        similar_context = ""
        if similar_questions:
            similar_context = f"\nSimilar interview questions for reference:\n"
            for idx, q in enumerate(similar_questions[:2], 1):
                similar_context += f"{idx}. {q.question_text}\n"
        
        prompt = f"""
        Generate a technical interview question for this position.
        
        {context}
        {similar_context}
        
        Create ONE original question that:
        1. Is relevant to the role and tech stack
        2. Fits the {category} category
        3. Is appropriate for a {session.seniority_level} level
        4. Is practical and realistic
        5. Takes ~10-15 minutes to answer
        
        Return ONLY the question text, nothing else.
        """
        
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300
        )
        
        question_text = response.choices[0].message.content.strip()
        
        # Save to database
        db_question = InterviewQuestion(
            session_id=session.id,
            question_number=len(questions_list) + 1,
            question_text=question_text,
            category=category
        )
        db.add(db_question)
        questions_list.append(db_question)
    
    db.commit()
    return questions_list


def evaluate_answer(
    question_text: str,
    user_answer: str,
    context: str = ""
) -> Tuple[float, str]:
    """
    Use GPT to evaluate a user's answer to an interview question.
    Returns: (score: 0-10, feedback: str)
    """
    
    prompt = f"""
    Evaluate this interview answer. Be constructive but realistic.
    
    Question: {question_text}
    
    Answer: {user_answer}
    
    Additional context: {context}
    
    Provide evaluation in JSON format with:
    - score: Number from 0-10 (0=no attempt, 10=excellent, industry-ready)
    - feedback: Brief constructive feedback (2-3 sentences)
    - strengths: What was good (1-2 points)
    - improvements: What could be better (1-2 points)
    
    Return ONLY valid JSON, no extra text.
    """
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=300
    )
    
    try:
        result_text = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            evaluation = json.loads(json_match.group())
        else:
            evaluation = json.loads(result_text)
        
        score = float(evaluation.get("score", 5))
        feedback = evaluation.get("feedback", "No feedback provided")
        
        return score, feedback
    except (json.JSONDecodeError, ValueError):
        return 5.0, "Unable to evaluate - please check your answer format"


def generate_interview_summary(
    db: Session,
    session: InterviewSession
) -> Dict:
    """
    Generate a comprehensive summary of the interview with insights.
    """
    
    # Get all answers for this session, eagerly loading the question relationship
    # to avoid lazy loading / N+1 queries when accessing answer.question.category
    answers = db.query(UserAnswer).options(
        joinedload(UserAnswer.question)
    ).filter(
        UserAnswer.session_id == session.id
    ).all()
    
    if not answers:
        return {"error": "No answers found for this session"}
    
    # Calculate statistics
    scores = [a.score for a in answers if a.score is not None]
    overall_score = sum(scores) / len(scores) if scores else 0
    
    # Group by category
    by_category = {}
    for answer in answers:
        cat = answer.question.category
        if cat not in by_category:
            by_category[cat] = []
        if answer.score:
            by_category[cat].append(answer.score)
    
    category_scores = {}
    for cat, scores_list in by_category.items():
        category_scores[cat] = sum(scores_list) / len(scores_list) if scores_list else 0
    
    # Generate AI summary
    answers_summary = "\n".join([
        f"Q: {a.question.question_text}\nA: {a.answer_text}\nScore: {a.score}/10\nFeedback: {a.feedback}\n"
        for a in answers
    ])
    
    prompt = f"""
    Create a professional interview summary for:
    
    Position: {session.job_role} at {session.company_name}
    Tech Stack: {', '.join(session.tech_stack)}
    Seniority: {session.seniority_level}
    Overall Score: {overall_score:.1f}/10
    
    All Answers:
    {answers_summary}
    
    Provide JSON with:
    - overall_assessment: Brief summary (3-4 sentences)
    - strengths: List of 3 main strengths
    - areas_for_improvement: List of 3 areas to work on
    - recommendation: Next steps/suggestions
    
    Return ONLY valid JSON.
    """
    
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=500
    )
    
    try:
        result_text = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            summary = json.loads(json_match.group())
        else:
            summary = json.loads(result_text)
    except json.JSONDecodeError:
        summary = {
            "overall_assessment": "Interview completed",
            "strengths": ["Participated in interview"],
            "areas_for_improvement": ["Review feedback for each answer"],
            "recommendation": "Continue practicing"
        }
    
    # Add scores to summary
    summary["overall_score"] = round(overall_score, 2)
    summary["category_scores"] = {k: round(v, 2) for k, v in category_scores.items()}
    summary["interview_id"] = session.id
    
    return summary
