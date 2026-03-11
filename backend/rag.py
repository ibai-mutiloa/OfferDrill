"""
RAG (Retrieval-Augmented Generation) pipeline using pgvector for semantic search.
Finds similar interview questions based on job stack and interview requirements.
"""

import os
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from openai import OpenAI
from models import SampleQuestion
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# OpenAI embedding model
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1536


def get_embedding(text: str) -> List[float]:
    """
    Generate embedding for text using OpenAI API.
    Returns a 1536-dimensional vector.
    """
    try:
        response = client.embeddings.create(
            input=text,
            model=EMBEDDING_MODEL
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Error generating embedding: {e}")
        raise


def search_similar_questions(
    db: Session,
    query_text: str,
    tech_stack: List[str] = None,
    limit: int = 5,
    similarity_threshold: float = 0.5
) -> List[SampleQuestion]:
    """
    Search for semantically similar questions using pgvector.
    
    Args:
        db: Database session
        query_text: Text to search (usually job description excerpt)
        tech_stack: List of technologies to weight results
        limit: Number of results to return
        similarity_threshold: Minimum cosine similarity (0-1)
    
    Returns:
        List of similar SampleQuestion objects
    """
    
    # Get embedding for query
    query_embedding = get_embedding(query_text)
    
    # Build SQL query with pgvector cosine distance
    # pgvector uses <-> operator for cosine distance (smaller = more similar)
    sql_query = """
    SELECT id, question_text, category, difficulty, tech_stack, embedding
    FROM sample_questions
    WHERE (embedding <-> :embedding) < :distance_threshold
    """
    
    # Add tech_stack filtering if provided
    if tech_stack:
        sql_query += " AND tech_stack && :tech_stack"
    
    sql_query += f" ORDER BY embedding <-> :embedding LIMIT {limit}"
    
    params = {
        "embedding": query_embedding,
        "distance_threshold": 1 - similarity_threshold,  # Convert similarity to distance
    }
    
    if tech_stack:
        params["tech_stack"] = tech_stack
    
    # Execute query
    results = db.execute(
        text(sql_query),
        params
    ).fetchall()
    
    # Convert results to SampleQuestion objects
    questions = []
    for row in results:
        q = SampleQuestion()
        q.id = row.id
        q.question_text = row.question_text
        q.category = row.category
        q.difficulty = row.difficulty
        q.tech_stack = row.tech_stack
        questions.append(q)
    
    return questions


def get_questions_by_category(
    db: Session,
    category: str,
    tech_stack: List[str] = None,
    limit: int = 3
) -> List[SampleQuestion]:
    """
    Get questions filtered by category and optionally by tech stack.
    Useful for ensuring diversity in generated interviews.
    """
    query = db.query(SampleQuestion).filter(
        SampleQuestion.category == category
    )
    
    if tech_stack:
        # Filter questions that have relevant tech stack
        query = query.filter(
            SampleQuestion.tech_stack.overlap(tech_stack)
        )
    
    return query.limit(limit).all()


def store_embedding(
    db: Session,
    question_text: str,
    category: str,
    difficulty: str,
    tech_stack: List[str] = None
) -> SampleQuestion:
    """
    Store a new question with its embedding in the database.
    Used during seeding and when adding new questions.
    """
    embedding = get_embedding(question_text)
    
    new_question = SampleQuestion(
        question_text=question_text,
        category=category,
        difficulty=difficulty,
        tech_stack=tech_stack or [],
        embedding=embedding
    )
    
    db.add(new_question)
    db.commit()
    db.refresh(new_question)
    
    return new_question
