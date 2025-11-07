"""Utility functions for Chat Keeper."""

import re
from datetime import datetime
from typing import List, Optional, Any, Dict


def validate_tag(tag: str) -> str:
    """Validate and normalize a tag.
    
    Args:
        tag: The tag to validate
        
    Returns:
        Normalized tag (lowercase, stripped)
        
    Raises:
        ValueError: If tag is invalid
    """
    if not tag or not isinstance(tag, str):
        raise ValueError("Tag must be a non-empty string")
    
    normalized = tag.strip().lower()
    
    if len(normalized) > 50:
        raise ValueError("Tag must be 50 characters or less")
    
    if not re.match(r'^[a-z0-9][a-z0-9_-]*$', normalized):
        raise ValueError("Tag must start with alphanumeric and contain only letters, numbers, hyphens, and underscores")
    
    return normalized


def validate_tags(tags: List[str]) -> List[str]:
    """Validate and normalize a list of tags.
    
    Args:
        tags: List of tags to validate
        
    Returns:
        List of normalized, unique tags
    """
    if not tags:
        return []
    
    validated = []
    seen = set()
    
    for tag in tags:
        try:
            normalized = validate_tag(tag)
            if normalized not in seen:
                validated.append(normalized)
                seen.add(normalized)
        except ValueError:
            continue
    
    return validated


def format_timestamp(dt: datetime, format_style: str = "full") -> str:
    """Format a datetime object for display.
    
    Args:
        dt: Datetime object to format
        format_style: One of 'full', 'date', 'time', 'iso'
        
    Returns:
        Formatted datetime string
    """
    formats = {
        "full": "%Y-%m-%d %H:%M:%S",
        "date": "%Y-%m-%d",
        "time": "%H:%M:%S",
        "iso": "%Y-%m-%dT%H:%M:%SZ",
        "human": "%B %d, %Y at %I:%M %p"
    }
    
    fmt = formats.get(format_style, formats["full"])
    return dt.strftime(fmt)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length before truncation
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)].rstrip() + suffix


def sanitize_filename(filename: str) -> str:
    """Sanitize a string for use as a filename.
    
    Args:
        filename: The filename to sanitize
        
    Returns:
        Sanitized filename
    """
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')
    # Limit length
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    
    return sanitized or "unnamed"


def parse_search_query(query: str) -> Dict[str, Any]:
    """Parse a search query for special operators.
    
    Supports:
        - tag:tagname - Search by tag
        - role:assistant - Search by role
        - Regular text search
    
    Args:
        query: The search query string
        
    Returns:
        Dictionary with parsed query components
    """
    result = {
        "text": [],
        "tags": [],
        "roles": []
    }
    
    tokens = query.split()
    
    for token in tokens:
        if token.startswith("tag:"):
            tag_value = token[4:]
            if tag_value:
                result["tags"].append(tag_value.lower())
        elif token.startswith("role:"):
            role_value = token[5:]
            if role_value in ["user", "assistant", "system"]:
                result["roles"].append(role_value)
        else:
            result["text"].append(token)
    
    result["text"] = " ".join(result["text"])
    
    return result


def estimate_tokens(text: str) -> int:
    """Rough estimation of token count for a text.
    
    Uses a simple heuristic of ~4 characters per token.
    
    Args:
        text: The text to estimate tokens for
        
    Returns:
        Estimated token count
    """
    if not text:
        return 0
    
    # Rough approximation: ~4 characters per token
    return len(text) // 4
