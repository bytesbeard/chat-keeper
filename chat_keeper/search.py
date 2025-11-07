"""Search functionality for Chat Keeper."""

from datetime import datetime
from typing import List, Optional, Dict, Any

from .models import Conversation, Message
from .storage import ConversationStorage
from .utils import parse_search_query, truncate_text


class SearchEngine:
    """Search engine for finding conversations and messages."""
    
    def __init__(self, storage: ConversationStorage):
        """Initialize search engine with storage backend.
        
        Args:
            storage: The conversation storage instance
        """
        self.storage = storage
    
    def search(
        self,
        query: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Search conversations by text content.
        
        Args:
            query: Search query string (supports tag: and role: operators)
            start_date: Optional start date filter
            end_date: Optional end date filter
            limit: Maximum number of results
            
        Returns:
            List of matching conversation summaries with context
        """
        parsed = parse_search_query(query)
        results = []
        
        for conv_summary in self.storage.list_conversations():
            # Apply date filters
            conv_date = datetime.fromisoformat(conv_summary["created_at"])
            
            if start_date and conv_date < start_date:
                continue
            if end_date and conv_date > end_date:
                continue
            
            # Apply tag filter from parsed query
            if parsed["tags"]:
                conv_tags = [t.lower() for t in conv_summary.get("tags", [])]
                if not any(tag in conv_tags for tag in parsed["tags"]):
                    continue
            
            # Load full conversation for text search
            conversation = self.storage.load(conv_summary["id"])
            if not conversation:
                continue
            
            # Search in messages
            matching_messages = self._search_messages(
                conversation.messages,
                parsed["text"],
                parsed["roles"]
            )
            
            if matching_messages or not parsed["text"]:
                results.append({
                    "id": conversation.id,
                    "title": conversation.title,
                    "created_at": conv_summary["created_at"],
                    "tags": conversation.tags,
                    "message_count": len(conversation.messages),
                    "matches": matching_messages[:3],
                    "relevance_score": len(matching_messages)
                })
            
            if len(results) >= limit:
                break
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return results
    
    def _search_messages(
        self,
        messages: List[Message],
        query_text: str,
        roles: List[str]
    ) -> List[Dict[str, Any]]:
        """Search within messages for matching content.
        
        Args:
            messages: List of messages to search
            query_text: Text to search for
            roles: List of roles to filter by
            
        Returns:
            List of matching message snippets
        """
        matches = []
        query_lower = query_text.lower() if query_text else ""
        
        for i, msg in enumerate(messages):
            # Apply role filter
            if roles and msg.role not in roles:
                continue
            
            # Apply text filter
            if query_lower and query_lower not in msg.content.lower():
                continue
            
            # Find context around match
            snippet = self._extract_snippet(msg.content, query_lower)
            
            matches.append({
                "index": i,
                "role": msg.role,
                "snippet": snippet,
                "timestamp": msg.timestamp.isoformat()
            })
        
        return matches
    
    def _extract_snippet(
        self,
        content: str,
        query: str,
        context_chars: int = 100
    ) -> str:
        """Extract a snippet around the query match.
        
        Args:
            content: Full message content
            query: Query to find
            context_chars: Characters of context on each side
            
        Returns:
            Snippet with context
        """
        if not query:
            return truncate_text(content, max_length=150)
        
        lower_content = content.lower()
        pos = lower_content.find(query)
        
        if pos == -1:
            return truncate_text(content, max_length=150)
        
        start = max(0, pos - context_chars)
        end = min(len(content), pos + len(query) + context_chars)
        
        snippet = content[start:end]
        
        if start > 0:
            snippet = "..." + snippet
        if end < len(content):
            snippet = snippet + "..."
        
        return snippet
    
    def find_similar(
        self,
        conversation_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Find conversations similar to a given one based on tags.
        
        Args:
            conversation_id: ID of the reference conversation
            limit: Maximum number of similar conversations
            
        Returns:
            List of similar conversation summaries
        """
        conversation = self.storage.load(conversation_id)
        if not conversation or not conversation.tags:
            return []
        
        ref_tags = set(t.lower() for t in conversation.tags)
        candidates = []
        
        for conv_summary in self.storage.list_conversations():
            if conv_summary["id"] == conversation_id:
                continue
            
            conv_tags = set(t.lower() for t in conv_summary.get("tags", []))
            overlap = len(ref_tags & conv_tags)
            
            if overlap > 0:
                candidates.append({
                    **conv_summary,
                    "similarity_score": overlap / len(ref_tags | conv_tags)
                })
        
        candidates.sort(key=lambda x: x["similarity_score"], reverse=True)
        
        return candidates[:limit]
