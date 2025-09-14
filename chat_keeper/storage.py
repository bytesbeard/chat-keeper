"""Storage module for persisting chat conversations."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from .models import Conversation, Message


class ConversationStorage:
    """Handles persistence of chat conversations to disk."""
    
    def __init__(self, storage_dir: str = "data/conversations"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_filepath(self, conversation_id: str) -> Path:
        """Get the file path for a conversation."""
        # Sanitize conversation_id to prevent path traversal
        safe_id = conversation_id.replace("..", "").replace("/", "_").replace("\\", "_")
        return self.storage_dir / f"{safe_id}.json"
    
    def save(self, conversation: Conversation) -> str:
        """Save a conversation to storage."""
        if not conversation.id:
            raise ValueError("Conversation must have an ID")
        
        filepath = self._get_filepath(conversation.id)
        data = {
            "id": conversation.id,
            "title": conversation.title or "Untitled",
            "tags": conversation.tags or [],
            "created_at": conversation.created_at.isoformat() if conversation.created_at else datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat() if msg.timestamp else datetime.now().isoformat()
                }
                for msg in (conversation.messages or [])
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return conversation.id
    
    def load(self, conversation_id: str) -> Optional[Conversation]:
        """Load a conversation from storage."""
        if not conversation_id:
            return None
            
        filepath = self._get_filepath(conversation_id)
        
        if not filepath.exists():
            return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            messages = [
                Message(
                    role=msg.get("role", "unknown"),
                    content=msg.get("content", ""),
                    timestamp=datetime.fromisoformat(msg["timestamp"]) if msg.get("timestamp") else None
                )
                for msg in data.get("messages", [])
            ]
            
            return Conversation(
                id=data.get("id", conversation_id),
                title=data.get("title", "Untitled"),
                tags=data.get("tags", []),
                created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
                updated_at=datetime.fromisoformat(data["updated_at"]) if data.get("updated_at") else None,
                messages=messages
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            # Log error and return None for corrupted files
            print(f"Error loading conversation {conversation_id}: {e}")
            return None
    
    def list_all(self) -> List[Conversation]:
        """List all stored conversations."""
        conversations = []
        
        if not self.storage_dir.exists():
            return conversations
        
        for filepath in self.storage_dir.glob("*.json"):
            conversation_id = filepath.stem
            conversation = self.load(conversation_id)
            if conversation:
                conversations.append(conversation)
        
        # Sort by updated_at, most recent first
        conversations.sort(
            key=lambda c: c.updated_at or c.created_at or datetime.min,
            reverse=True
        )
        
        return conversations
    
    def delete(self, conversation_id: str) -> bool:
        """Delete a conversation from storage."""
        if not conversation_id:
            return False
            
        filepath = self._get_filepath(conversation_id)
        
        if filepath.exists():
            filepath.unlink()
            return True
        
        return False
