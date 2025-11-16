"""
Memory service for managing user chat history in Supabase
"""

import os
from typing import List, Dict, Any
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialize Supabase client
supabase: Client = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def _check_client():
    """Check if Supabase client is initialized"""
    if supabase is None:
        raise ValueError("Supabase configuration is missing. Check SUPABASE_URL and SUPABASE_KEY in .env")
    return True


def get_user_history(user_id: str, limit: int = 50) -> List[Dict[str, str]]:
    """
    Retrieve chat history for a specific user from Supabase
    
    Args:
        user_id: User ID (can be UUID string or any identifier)
        limit: Maximum number of messages to retrieve
        
    Returns:
        List of message dictionaries with 'role' and 'content'
        Sorted by creation time (oldest first)
    """
    _check_client()
    
    try:
        # Query user_chats table
        result = supabase.table("user_chats") \
            .select("role, content, created_at") \
            .eq("user_id", user_id) \
            .order("created_at", desc=False) \
            .limit(limit) \
            .execute()
        
        if not result.data:
            return []
        
        # Convert to simple format
        history = []
        for msg in result.data:
            history.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })
        
        return history
        
    except Exception as e:
        print(f"Error retrieving user history: {str(e)}")
        # Return empty history on error rather than failing
        return []


def save_user_message(user_id: str, role: str, content: str) -> bool:
    """
    Save a chat message to Supabase
    
    Args:
        user_id: User ID
        role: Message role ('user' or 'assistant')
        content: Message content
        
    Returns:
        True if successful, False otherwise
    """
    _check_client()
    
    if role not in ['user', 'assistant']:
        raise ValueError("Role must be either 'user' or 'assistant'")
    
    if not content or not content.strip():
        raise ValueError("Content cannot be empty")
    
    try:
        # Insert message into user_chats table
        result = supabase.table("user_chats").insert({
            "user_id": user_id,
            "role": role,
            "content": content,
            "created_at": datetime.utcnow().isoformat()
        }).execute()
        
        return True
        
    except Exception as e:
        print(f"Error saving message: {str(e)}")
        return False


def clear_user_history(user_id: str) -> bool:
    """
    Clear all chat history for a user
    
    Args:
        user_id: User ID
        
    Returns:
        True if successful, False otherwise
    """
    _check_client()
    
    try:
        result = supabase.table("user_chats") \
            .delete() \
            .eq("user_id", user_id) \
            .execute()
        
        return True
        
    except Exception as e:
        print(f"Error clearing user history: {str(e)}")
        return False


def get_conversation_count(user_id: str) -> int:
    """
    Get the total number of messages for a user
    
    Args:
        user_id: User ID
        
    Returns:
        Number of messages
    """
    _check_client()
    
    try:
        result = supabase.table("user_chats") \
            .select("id", count="exact") \
            .eq("user_id", user_id) \
            .execute()
        
        return result.count if result.count else 0
        
    except Exception as e:
        print(f"Error getting conversation count: {str(e)}")
        return 0


def get_recent_users(limit: int = 10) -> List[str]:
    """
    Get list of users who have recent chat activity
    
    Args:
        limit: Maximum number of users to return
        
    Returns:
        List of user IDs
    """
    _check_client()
    
    try:
        result = supabase.table("user_chats") \
            .select("user_id") \
            .order("created_at", desc=True) \
            .limit(limit) \
            .execute()
        
        if not result.data:
            return []
        
        # Get unique user IDs
        user_ids = list(set(msg["user_id"] for msg in result.data))
        return user_ids
        
    except Exception as e:
        print(f"Error getting recent users: {str(e)}")
        return []
