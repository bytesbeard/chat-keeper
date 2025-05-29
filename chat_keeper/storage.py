"""Storage backend for chat conversations."""

import json
import os
from pathlib import Path
from typing import List, Optional

from .models import Conversation


class ConversationStorage:
    """Handles persistent storage of conversations."""
    
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.conversations_file = self.storage_dir / "conversations.json"
        self._conversations: dict[str, Conversation] = {}
        self._load()
    
    def _load(self) -> None:
        """Load conversations from disk."""
        if self.conversations_file.exists():
            with open(self.conversations_file, "r") as f:
                data = json.load(f)
                self._conversations = {
                    conv_id: Conversation.from_dict(conv_data)
                    for conv_id, conv_data in data.items()
                }
    
    def _save(self) -> None:
        """Persist conversations to disk."""
        data = {
            conv_id: conv.to_dict()
            for conv_id, conv in self._conversations.items()
        }
        with open(self.conversations_file, "w") as f:
            json.dump(data, f, indent=2)
    
    def create(self, title: str = "", tags: Optional[List[str]] = None) -> Conversation:
        """Create a new conversation."""
        conversation = Conversation(title=title, tags=tags or [])
        self._conversations[conversation.id] = conversation
        self._save()
        return conversation
    
    def get(self, conversation_id: str) -> Optional[Conversation]:
        """Retrieve a conversation by ID."""
        return self._conversations.get(conversation_id)
    
    def get_all(self) -> List[Conversation]:
        """Get all conversations, sorted by updated_at descending."""
        return sorted(
            self._conversations.values(),
            key=lambda c: c.updated_at,
            reverse=True
        )
    
    def update(self, conversation: Conversation) -> bool:
        """Update an existing conversation."""
        if conversation.id in self._conversations:
            self._conversations[conversation.id] = conversation
            self._save()
            return True
        return False
    
    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation by ID."""
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            self._save()
            return True
        return False
    
    def search_by_tag(self, tag: str) -> List[Conversation]:
        """Find all conversations with a specific tag."""
        return [
            conv for conv in self._conversations.values()
            if tag in conv.tags
        ]
    
    def search_by_content(self, query: str) -> List[Conversation]:
        """Search conversations by message content."""
        query_lower = query.lower()
        results = []
        for conv in self._conversations.values():
            for message in conv.messages:
                if query_lower in message.content.lower():
                    results.append(conv)
                    break
        return results
