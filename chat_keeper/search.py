"""Search and filtering functionality for conversations."""

from datetime import datetime
from typing import List, Optional
from chat_keeper.models import Conversation, Message
from chat_keeper.storage import ConversationStorage


class ConversationSearch:
    """Search and filter conversations."""
    
    def __init__(self, storage: ConversationStorage):
        self.storage = storage
    
    def search_by_text(
        self,
        query: str,
        case_sensitive: bool = False
    ) -> List[Conversation]:
        """Search conversations by text content."""
        conversations = self.storage.list_conversations()
        results = []
        
        search_query = query if case_sensitive else query.lower()
        
        for conv in conversations:
            if self._conversation_matches_text(conv, search_query, case_sensitive):
                results.append(conv)
        
        return results
    
    def _conversation_matches_text(
        self,
        conversation: Conversation,
        query: str,
        case_sensitive: bool
    ) -> bool:
        """Check if conversation contains the search query."""
        # Check title
        title = conversation.title if case_sensitive else conversation.title.lower()
        if query in title:
            return True
        
        # Check messages
        for message in conversation.messages:
            content = message.content if case_sensitive else message.content.lower()
            if query in content:
                return True
        
        return False
    
    def filter_by_tags(
        self,
        tags: List[str],
        match_all: bool = False
    ) -> List[Conversation]:
        """Filter conversations by tags."""
        conversations = self.storage.list_conversations()
        results = []
        
        tags_set = set(tag.lower() for tag in tags)
        
        for conv in conversations:
            conv_tags = set(tag.lower() for tag in conv.tags)
            
            if match_all:
                if tags_set.issubset(conv_tags):
                    results.append(conv)
            else:
                if tags_set & conv_tags:
                    results.append(conv)
        
        return results
    
    def filter_by_date_range(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Conversation]:
        """Filter conversations by date range."""
        conversations = self.storage.list_conversations()
        results = []
        
        for conv in conversations:
            if start_date and conv.created_at < start_date:
                continue
            if end_date and conv.created_at > end_date:
                continue
            results.append(conv)
        
        return results
    
    def combined_search(
        self,
        text_query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        match_all_tags: bool = False
    ) -> List[Conversation]:
        """Perform a combined search with multiple filters."""
        # Start with all conversations
        results = self.storage.list_conversations()
        
        # Apply text search
        if text_query:
            text_results = self.search_by_text(text_query)
            results = [c for c in results if c in text_results]
        
        # Apply tag filter
        if tags:
            tag_results = self.filter_by_tags(tags, match_all_tags)
            results = [c for c in results if c in tag_results]
        
        # Apply date filter
        if start_date or end_date:
            date_results = self.filter_by_date_range(start_date, end_date)
            results = [c for c in results if c in date_results]
        
        return results
    
    def get_all_tags(self) -> List[str]:
        """Get all unique tags from all conversations."""
        conversations = self.storage.list_conversations()
        tags = set()
        
        for conv in conversations:
            tags.update(conv.tags)
        
        return sorted(list(tags))
    
    def get_statistics(self) -> dict:
        """Get statistics about stored conversations."""
        conversations = self.storage.list_conversations()
        
        total_messages = sum(len(c.messages) for c in conversations)
        all_tags = self.get_all_tags()
        
        return {
            "total_conversations": len(conversations),
            "total_messages": total_messages,
            "unique_tags": len(all_tags),
            "tags": all_tags
        }
