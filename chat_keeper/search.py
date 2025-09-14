"""Search functionality for chat conversations."""

from datetime import datetime
from typing import List, Optional
from .models import Conversation, SearchResult
from .storage import ConversationStorage


class ConversationSearch:
    """Search and filter conversations."""
    
    def __init__(self, storage: ConversationStorage):
        self.storage = storage
    
    def search(
        self,
        query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 50
    ) -> List[SearchResult]:
        """Search conversations by text, tags, or date range."""
        # Validate limit
        if limit <= 0:
            limit = 50
        elif limit > 500:
            limit = 500
        
        conversations = self.storage.list_all()
        results = []
        
        # Normalize query
        query_lower = query.lower().strip() if query else None
        
        # Normalize tags
        normalized_tags = None
        if tags:
            normalized_tags = [t.lower().strip() for t in tags if t and t.strip()]
            if not normalized_tags:
                normalized_tags = None
        
        for conv in conversations:
            if not conv:
                continue
                
            score = 0.0
            matches = []
            
            # Date filtering with safe comparison
            conv_date = conv.created_at or datetime.min
            if start_date and conv_date < start_date:
                continue
            if end_date and conv_date > end_date:
                continue
            
            # Tag filtering
            if normalized_tags:
                conv_tags_lower = [t.lower() for t in (conv.tags or [])]
                matching_tags = set(normalized_tags) & set(conv_tags_lower)
                if not matching_tags:
                    continue
                score += len(matching_tags) * 10
                matches.extend([f"tag:{t}" for t in matching_tags])
            
            # Text search
            if query_lower:
                # Search in title
                title = conv.title or ""
                if query_lower in title.lower():
                    score += 20
                    matches.append("title")
                
                # Search in messages
                message_matches = 0
                for msg in (conv.messages or []):
                    content = msg.content or ""
                    if query_lower in content.lower():
                        message_matches += 1
                
                if message_matches > 0:
                    score += min(message_matches * 5, 30)  # Cap message score
                    matches.append(f"messages:{message_matches}")
                
                # Skip if no text matches when query provided
                if not matches:
                    continue
            
            # If no query or tags, include all (after date filtering)
            if not query_lower and not normalized_tags:
                score = 1.0
            
            if score > 0:
                results.append(SearchResult(
                    conversation=conv,
                    score=score,
                    matches=matches
                ))
        
        # Sort by score descending
        results.sort(key=lambda r: r.score, reverse=True)
        
        return results[:limit]
    
    def get_all_tags(self) -> List[str]:
        """Get all unique tags across conversations."""
        tags = set()
        conversations = self.storage.list_all()
        
        for conv in conversations:
            if conv and conv.tags:
                for tag in conv.tags:
                    if tag and tag.strip():
                        tags.add(tag.strip())
        
        return sorted(tags, key=str.lower)
    
    def get_by_tag(self, tag: str) -> List[Conversation]:
        """Get all conversations with a specific tag."""
        if not tag or not tag.strip():
            return []
            
        tag_lower = tag.lower().strip()
        conversations = self.storage.list_all()
        
        return [
            conv for conv in conversations
            if conv and conv.tags and any(t.lower() == tag_lower for t in conv.tags)
        ]
