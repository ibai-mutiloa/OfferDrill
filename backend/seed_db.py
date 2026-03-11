"""
Database seeding script for OfferDrill MVP.
Pre-populates the database with 20+ sample interview questions across categories.
Must be run AFTER database initialization.

Usage:
    python seed_db.py
"""

import os
import sys
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(__file__))

from database import SessionLocal, engine, init_db
from models import Base, SampleQuestion
from rag import get_embedding

load_dotenv()


def seed_interview_questions():
    """
    Pre-populate database with sample interview questions.
    Covers: algorithms, system design, databases, APIs, and behavioral.
    """
    
    questions_data = [
        # ============= ALGORITHMS (5 questions) =============
        {
            "text": "Implement a function to find the longest substring without repeating characters. Explain your approach and time complexity.",
            "category": "algorithms",
            "difficulty": "medium",
            "tech_stack": ["python", "java", "javascript"]
        },
        {
            "text": "Given a mxn matrix, implement an algorithm to rotate it 90 degrees clockwise in-place. What's the optimal space complexity?",
            "category": "algorithms",
            "difficulty": "medium",
            "tech_stack": ["python", "c++", "java"]
        },
        {
            "text": "How would you implement a binary search tree? Provide code for insertion, deletion, and in-order traversal. Discuss time complexities.",
            "category": "algorithms",
            "difficulty": "medium",
            "tech_stack": ["python", "javascript", "java"]
        },
        {
            "text": "Explain the difference between depth-first search (DFS) and breadth-first search (BFS). When would you use each one? Provide examples.",
            "category": "algorithms",
            "difficulty": "easy",
            "tech_stack": ["python", "java", "javascript"]
        },
        {
            "text": "Solve the 'Two Sum' problem: given an array of integers and a target, find two numbers that add up to the target with O(n) time.",
            "category": "algorithms",
            "difficulty": "easy",
            "tech_stack": ["python", "javascript", "java"]
        },
        
        # ============= SYSTEM DESIGN (5 questions) =============
        {
            "text": "Design a rate-limiting system that can handle millions of requests per second. What data structures would you use?",
            "category": "system_design",
            "difficulty": "hard",
            "tech_stack": ["distributed-systems", "redis", "python"]
        },
        {
            "text": "How would you design a URL shortening service like TinyURL? Consider scalability, caching, and database design.",
            "category": "system_design",
            "difficulty": "hard",
            "tech_stack": ["backend", "databases", "distributed-systems"]
        },
        {
            "text": "Design a real-time chat application. How would you handle message delivery, presence updates, and horizontal scaling?",
            "category": "system_design",
            "difficulty": "hard",
            "tech_stack": ["websockets", "nodejs", "distributed-systems"]
        },
        {
            "text": "Explain how you would build a content delivery network (CDN). What challenges might you face with global distribution?",
            "category": "system_design",
            "difficulty": "hard",
            "tech_stack": ["distributed-systems", "networking", "backend"]
        },
        {
            "text": "Design an analytics system that processes billions of events per day. Consider storage, processing, and querying requirements.",
            "category": "system_design",
            "difficulty": "hard",
            "tech_stack": ["big-data", "python", "databases"]
        },
        
        # ============= DATABASES (5 questions) =============
        {
            "text": "Explain the CAP theorem. Give examples of databases that prioritize each pair of properties (CA, AP, CP).",
            "category": "databases",
            "difficulty": "medium",
            "tech_stack": ["databases", "postgresql", "mongodb"]
        },
        {
            "text": "What are database indexes? Explain B-tree indexes, hash indexes, and when to use each. What are tradeoffs?",
            "category": "databases",
            "difficulty": "medium",
            "tech_stack": ["postgresql", "mysql", "databases"]
        },
        {
            "text": "Explain ACID transactions and eventual consistency. When would you choose one over the other in distributed systems?",
            "category": "databases",
            "difficulty": "medium",
            "tech_stack": ["databases", "distributed-systems"]
        },
        {
            "text": "Design a schema for an e-commerce platform. Consider products, orders, users, inventory. How would you handle transactions?",
            "category": "databases",
            "difficulty": "medium",
            "tech_stack": ["postgresql", "mysql", "databases"]
        },
        {
            "text": "What's the difference between SQL and NoSQL databases? When would you use DynamoDB vs PostgreSQL? Trade-offs?",
            "category": "databases",
            "difficulty": "easy",
            "tech_stack": ["databases", "postgresql", "dynamodb"]
        },
        
        # ============= APIs (5 questions) =============
        {
            "text": "Design a REST API for a blogging platform. Include endpoints for creating, reading, updating, deleting posts. Discuss authentication and pagination.",
            "category": "apis",
            "difficulty": "medium",
            "tech_stack": ["rest", "python", "fastapi"]
        },
        {
            "text": "Explain GraphQL vs REST. What are benefits and drawbacks of each? When would you use GraphQL optimally?",
            "category": "apis",
            "difficulty": "medium",
            "tech_stack": ["graphql", "rest", "nodejs"]
        },
        {
            "text": "How would you implement API versioning? Discuss URL versioning, header versioning, and which approach you prefer and why.",
            "category": "apis",
            "difficulty": "medium",
            "tech_stack": ["rest", "backend", "python"]
        },
        {
            "text": "Design API authentication and authorization. Discuss JWT, OAuth 2.0, and when to use multi-factor authentication.",
            "category": "apis",
            "difficulty": "medium",
            "tech_stack": ["security", "backend", "python"]
        },
        {
            "text": "How would you design an API to handle file uploads efficiently? Discuss chunking, resumability, and virus scanning.",
            "category": "apis",
            "difficulty": "medium",
            "tech_stack": ["backend", "s3", "python"]
        },
        
        # ============= BEHAVIORAL (4 questions) =============
        {
            "text": "Tell me about a complex problem you solved at work. What was your approach, and what did you learn?",
            "category": "behavioral",
            "difficulty": "easy",
            "tech_stack": ["general"]
        },
        {
            "text": "Describe a time when you had to learn a new technology quickly. How did you approach it and what tools/resources did you use?",
            "category": "behavioral",
            "difficulty": "easy",
            "tech_stack": ["general"]
        },
        {
            "text": "Tell me about a time you disagreed with a colleague or manager. How did you handle it and what was the outcome?",
            "category": "behavioral",
            "difficulty": "easy",
            "tech_stack": ["general"]
        },
        {
            "text": "Describe a project where you failed or made a significant mistake. What did you learn and how did you recover?",
            "category": "behavioral",
            "difficulty": "easy",
            "tech_stack": ["general"]
        },
    ]
    
    # Initialize database
    print("🔧 Initializing database...")
    init_db()
    
    # Get database session
    db = SessionLocal()
    
    try:
        print("📚 Seeding interview questions...")
        
        for i, q_data in enumerate(questions_data, 1):
            # Generate embedding for the question
            print(f"  [{i}/{len(questions_data)}] Processing: {q_data['text'][:60]}...")
            
            embedding = get_embedding(q_data['text'])
            
            # Create SampleQuestion object
            sample_question = SampleQuestion(
                question_text=q_data['text'],
                category=q_data['category'],
                difficulty=q_data['difficulty'],
                tech_stack=q_data['tech_stack'],
                embedding=embedding
            )
            
            db.add(sample_question)
        
        # Commit all questions at once
        db.commit()
        print(f"\n✅ Successfully seeded {len(questions_data)} interview questions!")
        
        # Print summary
        print("\n📊 Seeding Summary:")
        algorithms_count = len([q for q in questions_data if q['category'] == 'algorithms'])
        system_design_count = len([q for q in questions_data if q['category'] == 'system_design'])
        databases_count = len([q for q in questions_data if q['category'] == 'databases'])
        apis_count = len([q for q in questions_data if q['category'] == 'apis'])
        behavioral_count = len([q for q in questions_data if q['category'] == 'behavioral'])
        
        print(f"  - Algorithms: {algorithms_count}")
        print(f"  - System Design: {system_design_count}")
        print(f"  - Databases: {databases_count}")
        print(f"  - APIs: {apis_count}")
        print(f"  - Behavioral: {behavioral_count}")
        print(f"  - Total: {len(questions_data)}")
        
        print("\n✨ Database is ready to use!")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_interview_questions()
