"""
Utility functions for handling conversation history
"""

def format_conversation_context(history: list, max_messages: int = 6) -> str:
    """
    Format conversation history into a context string for the LLM.
    
    Args:
        history: List of message dicts with 'role' and 'content'
        max_messages: Maximum number of recent messages to include
        
    Returns:
        Formatted conversation context string
    """
    if not history:
        return ""
    
    # Take only recent messages
    recent = history[-max_messages:] if len(history) > max_messages else history
    
    # Format into readable context
    context_lines = []
    for msg in recent:
        role = "User" if msg["role"] == "user" else "Assistant"
        context_lines.append(f"{role}: {msg['content']}")
    
    return "\n".join(context_lines)


def build_contextualized_prompt(current_prompt: str, history: list = None) -> str:
    """
    Build a prompt that includes conversation history for better context.
    
    Args:
        current_prompt: The current user message
        history: Previous conversation history
        
    Returns:
        Contextualized prompt
    """
    if not history or len(history) <= 1:
        return current_prompt
    
    context = format_conversation_context(history, max_messages=6)
    
    return f"""Previous conversation:
{context}

Current user message: {current_prompt}

Please respond to the current message while being aware of the conversation context."""


def extract_last_user_query(history: list) -> str:
    """
    Extract the last user query from conversation history.
    
    Args:
        history: Conversation history
        
    Returns:
        Last user message content or empty string
    """
    if not history:
        return ""
    
    # Find last user message
    for msg in reversed(history):
        if msg["role"] == "user":
            return msg["content"]
    
    return ""


def clean_llm_response(response: str) -> str:
    """
    Remove common LLM meta-commentary and top comments.
    
    Args:
        response: Raw LLM response
        
    Returns:
        Cleaned response without meta-commentary
    """
    if not response:
        return response
    
    lines = response.split('\n')
    cleaned_lines = []
    skip_mode = True  # Skip initial meta-commentary
    
    for line in lines:
        stripped = line.strip()
        
        # Detect meta-commentary patterns
        meta_patterns = [
            "**plan**",
            "**okay**",
            "**clarify**",
            "**revise**",
            "**acknowledge**",
            "# **",
            "* **",
        ]
        
        # Check if line is meta-commentary
        is_meta = any(
            stripped.lower().startswith(pattern.lower()) 
            for pattern in meta_patterns
        )
        
        # Once we hit substantial content, stop skipping
        if not is_meta and len(stripped) > 30:
            skip_mode = False
        
        # Add line if not in skip mode
        if not skip_mode:
            cleaned_lines.append(line)
    
    cleaned = '\n'.join(cleaned_lines).strip()
    
    # If we removed everything, return original
    return cleaned if cleaned else response