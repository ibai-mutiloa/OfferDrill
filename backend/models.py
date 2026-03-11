"""
SQLAlchemy models for OfferDrill MVP
Handles: interviews, questions, answers, and embeddings
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from datetime import datetime

Base = declarative_base()


class InterviewSession(Base):
    """Stores individual interview sessions"""
    __tablename__ = "interview_sessions"
    
    id = Column(Integer, primary_key=True)
    job_offer_text = Column(Text, nullable=False)
    company_name = Column(String(255))
    job_role = Column(String(255))
    tech_stack = Column(JSON)  # List of technologies
    seniority_level = Column(String(50))  # Junior, Mid, Senior
    overall_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    questions = relationship("InterviewQuestion", back_populates="session", cascade="all, delete-orphan")
    answers = relationship("UserAnswer", back_populates="session", cascade="all, delete-orphan")


class SampleQuestion(Base):
    """Pre-seeded interview questions with embeddings for RAG"""
    __tablename__ = "sample_questions"
    
    id = Column(Integer, primary_key=True)
    question_text = Column(Text, nullable=False)
    category = Column(String(50))  # algorithms, system_design, databases, apis, behavioral
    difficulty = Column(String(20))  # easy, medium, hard
    tech_stack = Column(JSON)  # List of relevant technologies
    embedding = Column(Vector(1536))  # OpenAI embedding vector (1536 dimensions for GPT models)
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewQuestion(Base):
    """Personalized questions generated for a specific interview session"""
    __tablename__ = "interview_questions"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    question_number = Column(Integer)
    question_text = Column(Text, nullable=False)
    category = Column(String(50))
    source_sample_id = Column(Integer, ForeignKey("sample_questions.id"))  # Optionally track which sample inspired this
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("InterviewSession", back_populates="questions")
    answers = relationship("UserAnswer", back_populates="question", cascade="all, delete-orphan")
    source_question = relationship("SampleQuestion")


class UserAnswer(Base):
    """User answers to generated interview questions"""
    __tablename__ = "user_answers"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("interview_questions.id"), nullable=False)
    answer_text = Column(Text, nullable=False)
    score = Column(Float)  # 0-10 score
    feedback = Column(Text)  # LLM evaluation feedback
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("InterviewSession", back_populates="answers")
    question = relationship("InterviewQuestion", back_populates="answers")
