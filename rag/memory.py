"""
Memory management for conversational RAG chat system
"""

from typing import List, Dict


def slice_history(history: List[Dict[str, str]], limit: int = 10) -> List[Dict[str, str]]:
    """
    Get the last N messages from chat history
    
    Args:
        history: List of message dictionaries with 'role' and 'content'
        limit: Maximum number of messages to return
        
    Returns:
        Last N messages from history
    """
    if not history:
        return []
    
    return history[-limit:] if len(history) > limit else history


def summarize_memory(history: List[Dict[str, str]]) -> str:
    """
    Create a compact summary of chat history for context
    
    Args:
        history: List of message dictionaries with 'role' and 'content'
        
    Returns:
        Formatted string summarizing the conversation history
    """
    if not history:
        return "No previous conversation."
    
    # Get recent history (last 10 messages)
    recent = slice_history(history, limit=10)
    
    # Format as conversation
    summary_lines = []
    for msg in recent:
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')
        
        # Truncate very long messages
        if len(content) > 200:
            content = content[:200] + "..."
        
        if role == 'user':
            summary_lines.append(f"User: {content}")
        elif role == 'assistant':
            summary_lines.append(f"Assistant: {content}")
    
    return "\n".join(summary_lines)


def build_final_prompt(memory: str, context: str, user_message: str) -> str:
    """
    Build the final prompt combining memory, RAG context, and user message
    
    Args:
        memory: Summarized conversation history
        context: Retrieved RAG context from vector store
        user_message: Current user message
        
    Returns:
        Complete prompt ready for LLM
    """
    prompt_parts = []
    
    # Add system instruction
    prompt_parts.append(
        "You are a helpful meal planning and nutrition assistant for SmartCart. "
        "Use the conversation history and knowledge base context to provide accurate, "
        "personalized responses."
    )
    
    # Add conversation memory if available
    if memory and memory != "No previous conversation.":
        prompt_parts.append("\n--- Conversation History ---")
        prompt_parts.append(memory)
    
    # Add RAG context if available
    if context:
        prompt_parts.append("\n--- Knowledge Base Context ---")
        prompt_parts.append(context)
    
    # Add current user message
    prompt_parts.append("\n--- Current Question ---")
    prompt_parts.append(f"User: {user_message}")
    
    # Add instruction
    prompt_parts.append(
        "\nProvide a helpful response based on the conversation history and knowledge base. "
        "Be concise but informative. If you're continuing a previous topic, acknowledge it."
    )
    
    return "\n".join(prompt_parts)


def format_memory_summary(history: List[Dict[str, str]]) -> str:
    """
    Create a short summary of what topics were discussed
    
    Args:
        history: List of message dictionaries
        
    Returns:
        Short summary for API response
    """
    if not history:
        return "No previous conversation"
    
    user_messages = [msg['content'] for msg in history if msg.get('role') == 'user']
    
    if not user_messages:
        return "No previous questions"
    
    # Get topics from recent user messages
    recent_topics = []
    for msg in user_messages[-3:]:  # Last 3 user messages
        # Extract first few words
        words = msg.split()[:5]
        topic = " ".join(words)
        if len(msg.split()) > 5:
            topic += "..."
        recent_topics.append(topic)
    
    if len(recent_topics) == 1:
        return f"Previous topic: {recent_topics[0]}"
    else:
        return f"Recent topics: {', '.join(recent_topics)}"


def format_context_summary(contexts: List[str]) -> str:
    """
    Create a summary of what RAG contexts were used
    
    Args:
        contexts: List of retrieved context chunks
        
    Returns:
        Short summary for API response
    """
    if not contexts:
        return "No knowledge base context used"
    
    # Count total words in contexts
    total_words = sum(len(ctx.split()) for ctx in contexts)
    
    return f"Used {len(contexts)} knowledge chunks ({total_words} words)"
