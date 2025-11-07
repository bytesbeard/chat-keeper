"""Storage backend for Chat Keeper."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import uuid

from .models import Conversation, Message
from .utils import validate_tags, sanitize_filename


class ConversationStorage:
    """Handles persistence of conversations to disk."""
    
    def __init__(self, storage_dir: str = "./data/conversations"):
        """Initialize storage with a directory path.
        
        Args:
            storage_dir: Directory to store conversation files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._index_file = self.storage_dir / "_index.json"
        self._load_index()
    
    def _load_index(self) -> None:
        """Load the conversation index from disk."""
        if self._index_file.exists():
            with open(self._index_file, 'r') as f:
                self._index = json.load(f)
        else:
            self._index = {}
    
    def _save_index(self) -> None:
        """Save the conversation index to disk."""
        with open(self._index_file, 'w') as f:
            json.dump(self._index, f, indent=2)
    
    def _get_filepath(self, conversation_id: str) -> Path:
        """Get the file path for a conversation."""
        safe_id = sanitize_filename(conversation_id)
        return self.storage_dir / f"{safe_id}.json"
    
    def save(self, conversation: Conversation) -> str:
        """Save a conversation to storage.
        
        Args:
            conversation: The conversation to save
            
        Returns:
            The conversation ID
        """
        if not conversation.id:
            conversation.id = str(uuid.uuid4())
        
        # Validate and normalize tags
        conversation.tags = validate_tags(conversation.tags)
        
        filepath = self._get_filepath(conversation.id)
        
        data = {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "tags": conversation.tags,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in conversation.messages
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        # Update index
        self._index[conversation.id] = {
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "tags": conversation.tags,
            "message_count": len(conversation.messages)
        }
        self._save_index()
        
        return conversation.id
    
    def load(self, conversation_id: str) -> Optional[Conversation]:
        """Load a conversation from storage.
        
        Args:
            conversation_id: The ID of the conversation to load
            
        Returns:
            The conversation or None if not found
        """
        filepath = self._get_filepath(conversation_id)
        
        if not filepath.exists():
            return None
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        messages = [
            Message(
                role=msg["role"],
                content=msg["content"],
                timestamp=datetime.fromisoformat(msg["timestamp"])
            )
            for msg in data["messages"]
        ]
        
        return Conversation(
            id=data["id"],
            title=data["title"],
            created_at=datetime.fromisoformat(data["created_at"]),
            tags=data.get("tags", []),
            messages=messages
        )
    
    def list_conversations(self, tag: Optional[str] = None) -> List[dict]:
        """List all conversations with optional tag filter.
        
        Args:
            tag: Optional tag to filter by
            
        Returns:
            List of conversation summaries
        """
        results = []
        
        for conv_id, info in self._index.items():
            if tag and tag.lower() not in [t.lower() for t in info.get("tags", [])]:
                continue
            
            results.append({
                "id": conv_id,
                "title": info["title"],
                "created_at": info["created_at"],
                "tags": info.get("tags", []),
                "message_count": info.get("message_count", 0)
            })
        
        # Sort by creation date, newest first
        results.sort(key=lambda x: x["created_at"], reverse=True)
        
        return results
    
    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation from storage.
        
        Args:
            conversation_id: The ID of the conversation to delete
            
        Returns:
            True if deleted, False if not found
        """
        filepath = self._get_filepath(conversation_id)
        
        if not filepath.exists():
            return False
        
        os.remove(filepath)
        
        if conversation_id in self._index:
            del self._index[conversation_id]
            self._save_index()
        
        return True
    
    def get_all_tags(self) -> List[str]:
        """Get all unique tags across conversations.
        
        Returns:
            Sorted list of unique tags
        """
        tags = set()
        for info in self._index.values():
            tags.update(info.get("tags", []))
        return sorted(tags)
