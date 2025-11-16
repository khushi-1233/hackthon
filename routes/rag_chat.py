"""
Conversational RAG chat endpoint with memory and context
"""

import os
from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
from dotenv import load_dotenv

# Import RAG and memory functions
from rag.rag import retrieve
from rag.memory import summarize_memory, build_final_prompt, format_memory_summary, format_context_summary
from services.memory_service import get_user_history, save_user_message

load_dotenv()

router = APIRouter()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# Request model
class ChatRequest(BaseModel):
    user_id: str
    message: str


def call_groq_chat(prompt: str) -> str:
    """
    Call Groq API for chat completion
    
    Args:
        prompt: Complete prompt with memory + context + user message
        
    Returns:
        Assistant's response
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not found in environment")
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "llama3-8b-8192",
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful meal planning and nutrition assistant for SmartCart. "
                          "Provide personalized, accurate advice based on conversation history and knowledge base."
            },
            {
                "role": "user",
                "content": prompt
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


def call_openai_chat(prompt: str) -> str:
    """
    Fallback to OpenAI API for chat completion
    
    Args:
        prompt: Complete prompt with memory + context + user message
        
    Returns:
        Assistant's response
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not found in environment")
    
    url = "https://api.openai.com/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "gpt-3.5-turbo",
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful meal planning and nutrition assistant."
            },
            {
                "role": "user",
                "content": prompt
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


@router.post("/chat")
async def chat_with_rag(request: ChatRequest) -> Dict[str, Any]:
    """
    Conversational RAG chat endpoint with memory
    
    Process:
    1. Fetch user's chat history from Supabase
    2. Retrieve RAG context based on current message
    3. Combine memory + RAG context + user message
    4. Call LLM (Groq or OpenAI)
    5. Save user message and assistant reply to Supabase
    6. Return response with summaries
    
    Args:
        request: ChatRequest with user_id and message
        
    Returns:
        {
            "reply": "<assistant_response>",
            "memory_used": "<summary>",
            "rag_used": "<summary>",
            "user_id": "<user_id>"
        }
    """
    
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )
    
    if not request.user_id or not request.user_id.strip():
        raise HTTPException(
            status_code=400,
            detail="User ID cannot be empty"
        )
    
    try:
        # Step 1: Fetch user's chat history
        print(f"Fetching history for user: {request.user_id}")
        chat_history = get_user_history(request.user_id, limit=50)
        
        # Step 2: Retrieve RAG context
        print(f"Retrieving RAG context for: {request.message[:50]}...")
        rag_contexts = retrieve(request.message, top_k=3)
        
        # Step 3: Build prompt components
        memory_summary = summarize_memory(chat_history)
        context_text = "\n\n".join(rag_contexts) if rag_contexts else ""
        
        # Step 4: Build final prompt
        final_prompt = build_final_prompt(
            memory=memory_summary,
            context=context_text,
            user_message=request.message
        )
        
        # Step 5: Call LLM
        assistant_reply = None
        llm_used = None
        
        if GROQ_API_KEY:
            try:
                print("Calling Groq LLM...")
                assistant_reply = call_groq_chat(final_prompt)
                llm_used = "groq"
            except Exception as e:
                print(f"Groq failed: {str(e)}, trying OpenAI...")
        
        if not assistant_reply and OPENAI_API_KEY:
            try:
                print("Calling OpenAI LLM...")
                assistant_reply = call_openai_chat(final_prompt)
                llm_used = "openai"
            except Exception as e:
                print(f"OpenAI failed: {str(e)}")
        
        if not assistant_reply:
            raise HTTPException(
                status_code=500,
                detail="Both Groq and OpenAI APIs failed. Please check your API keys."
            )
        
        # Step 6: Save messages to Supabase
        print("Saving messages to database...")
        
        # Save user message
        user_saved = save_user_message(
            user_id=request.user_id,
            role="user",
            content=request.message
        )
        
        # Save assistant reply
        assistant_saved = save_user_message(
            user_id=request.user_id,
            role="assistant",
            content=assistant_reply
        )
        
        if not user_saved or not assistant_saved:
            print("Warning: Failed to save messages to database")
        
        # Step 7: Return response with summaries
        return {
            "reply": assistant_reply,
            "memory_used": format_memory_summary(chat_history),
            "rag_used": format_context_summary(rag_contexts),
            "user_id": request.user_id,
            "llm_used": llm_used,
            "history_length": len(chat_history)
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except ValueError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Chat processing failed: {str(e)}"
        )


@router.get("/chat/history/{user_id}")
async def get_chat_history(user_id: str, limit: int = 20) -> Dict[str, Any]:
    """
    Get chat history for a specific user
    
    Args:
        user_id: User ID
        limit: Maximum number of messages to return
        
    Returns:
        {
            "user_id": "<user_id>",
            "history": [...],
            "total": <count>
        }
    """
    try:
        history = get_user_history(user_id, limit=limit)
        
        return {
            "user_id": user_id,
            "history": history,
            "total": len(history)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve history: {str(e)}"
        )


@router.delete("/chat/history/{user_id}")
async def clear_chat_history(user_id: str) -> Dict[str, Any]:
    """
    Clear all chat history for a user
    
    Args:
        user_id: User ID
        
    Returns:
        {
            "status": "cleared",
            "user_id": "<user_id>"
        }
    """
    try:
        from services.memory_service import clear_user_history
        
        success = clear_user_history(user_id)
        
        if success:
            return {
                "status": "cleared",
                "user_id": user_id
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to clear history"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear history: {str(e)}"
        )


@router.get("/chat/stats")
async def get_chat_stats() -> Dict[str, Any]:
    """
    Get overall chat system statistics
    
    Returns:
        {
            "recent_users": [...],
            "total_users": <count>
        }
    """
    try:
        from services.memory_service import get_recent_users
        
        recent_users = get_recent_users(limit=10)
        
        return {
            "recent_users": recent_users,
            "total_users": len(recent_users)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )
