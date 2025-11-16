"""
RAG-powered Q&A endpoint for meal planning
"""

import os
from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
from dotenv import load_dotenv

# Import RAG functions
from rag.rag import retrieve, load_docs, reindex_all, get_collection_stats

load_dotenv()

router = APIRouter()

# Load documents when module is imported
print("Loading RAG documents on startup...")
try:
    load_docs()
except Exception as e:
    print(f"Warning: Failed to load RAG documents: {str(e)}")


# Request model
class QueryRequest(BaseModel):
    query: str


# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def call_groq_llm(prompt: str, context: str) -> str:
    """
    Call Groq API with context and prompt
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not found in environment")
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Construct the full prompt with context
    full_prompt = f"""You are a helpful meal planning assistant. Use the following context to answer the user's question.

Context:
{context}

User Question: {prompt}

Please provide a detailed, helpful answer based on the context above. If the context doesn't contain enough information, use your general knowledge about meal planning and nutrition."""

    payload = {
        "model": "llama3-8b-8192",
        "messages": [
            {
                "role": "system",
                "content": "You are a knowledgeable meal planning and nutrition assistant. Provide helpful, accurate advice about meals, groceries, budgets, and dietary preferences."
            },
            {
                "role": "user",
                "content": full_prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1024
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        return data['choices'][0]['message']['content']
        
    except Exception as e:
        raise Exception(f"Groq API error: {str(e)}")


def call_openai_llm(prompt: str, context: str) -> str:
    """
    Fallback to OpenAI API
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not found in environment")
    
    url = "https://api.openai.com/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    full_prompt = f"""You are a helpful meal planning assistant. Use the following context to answer the user's question.

Context:
{context}

User Question: {prompt}

Please provide a detailed, helpful answer based on the context above."""

    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {
                "role": "system",
                "content": "You are a knowledgeable meal planning and nutrition assistant."
            },
            {
                "role": "user",
                "content": full_prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1024
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        return data['choices'][0]['message']['content']
        
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")


@router.post("/ask")
async def ask_question(request: QueryRequest) -> Dict[str, Any]:
    """
    RAG-powered Q&A endpoint
    
    Retrieves relevant context from the knowledge base and generates
    an answer using Groq (or OpenAI as fallback)
    """
    try:
        # Retrieve relevant context from RAG system
        print(f"Processing query: {request.query}")
        contexts = retrieve(request.query, top_k=3)
        
        if not contexts:
            return {
                "answer": "I don't have enough information to answer that question. Please try rephrasing or ask about meal planning, grocery budgets, or dietary preferences.",
                "context_found": False
            }
        
        # Combine contexts into a single string
        combined_context = "\n\n".join(contexts)
        
        print(f"Retrieved {len(contexts)} relevant chunks")
        
        # Try Groq first, fallback to OpenAI
        answer = None
        llm_used = None
        
        if GROQ_API_KEY:
            try:
                answer = call_groq_llm(request.query, combined_context)
                llm_used = "groq"
            except Exception as e:
                print(f"Groq failed: {str(e)}, trying OpenAI...")
        
        if not answer and OPENAI_API_KEY:
            try:
                answer = call_openai_llm(request.query, combined_context)
                llm_used = "openai"
            except Exception as e:
                print(f"OpenAI failed: {str(e)}")
        
        if not answer:
            raise HTTPException(
                status_code=500,
                detail="Both Groq and OpenAI APIs failed. Please check your API keys."
            )
        
        return {
            "answer": answer,
            "context_found": True,
            "llm_used": llm_used,
            "num_contexts": len(contexts)
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Check if RAG system is healthy
    """
    try:
        from rag.rag import collection
        
        doc_count = collection.count() if collection else 0
        
        return {
            "status": "healthy",
            "documents_loaded": doc_count,
            "groq_available": bool(GROQ_API_KEY),
            "openai_available": bool(OPENAI_API_KEY)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.post("/reindex")
async def reindex_documents():
    """
    Rebuild the entire vector database from docs.txt
    
    This will delete all existing embeddings and recreate them
    from the current docs.txt file.
    
    Use this after making manual changes to docs.txt or if
    the vector store becomes corrupted.
    """
    try:
        doc_count = reindex_all()
        
        return {
            "status": "success",
            "message": "Vector database rebuilt successfully",
            "documents_loaded": doc_count
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reindex failed: {str(e)}"
        )


@router.get("/stats")
async def get_stats():
    """
    Get statistics about the RAG system
    """
    try:
        stats = get_collection_stats()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )
