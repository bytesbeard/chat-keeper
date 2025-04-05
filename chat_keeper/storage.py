"""Storage module for persisting and retrieving conversations."""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
import uuid


class ConversationStorage:
    """Handles persistence of chat conversations to JSON files."""

    def __init__(self, data_dir: str = "data"):
        """Initialize storage with the specified data directory."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.index_file = self.data_dir / "index.json"
        self._load_index()

    def _load_index(self) -> None:
        """Load the conversation index from disk."""
        if self.index_file.exists():
            with open(self.index_file, "r") as f:
                self.index = json.load(f)
        else:
            self.index = {"conversations": []}
            self._save_index()

    def _save_index(self) -> None:
        """Save the conversation index to disk."""
        with open(self.index_file, "w") as f:
            json.dump(self.index, f, indent=2)

    def save_conversation(
        self,
        title: str,
        messages: list[dict],
        tags: Optional[list[str]] = None
    ) -> str:
        """Save a new conversation and return its ID."""
        conversation_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().isoformat()

        conversation = {
            "id": conversation_id,
            "title": title,
            "timestamp": timestamp,
            "tags": tags or [],
            "messages": messages
        }

        # Save conversation file
        conv_file = self.data_dir / f"{conversation_id}.json"
        with open(conv_file, "w") as f:
            json.dump(conversation, f, indent=2)

        # Update index
        self.index["conversations"].append({
            "id": conversation_id,
            "title": title,
            "timestamp": timestamp,
            "tags": tags or [],
            "message_count": len(messages)
        })
        self._save_index()

        return conversation_id

    def get_conversation(self, conversation_id: str) -> Optional[dict]:
        """Retrieve a conversation by ID."""
        conv_file = self.data_dir / f"{conversation_id}.json"
        if conv_file.exists():
            with open(conv_file, "r") as f:
                return json.load(f)
        return None

    def list_conversations(
        self,
        search: Optional[str] = None,
        tag: Optional[str] = None
    ) -> list[dict]:
        """List all conversations, optionally filtered by search term or tag."""
        results = self.index["conversations"]

        if tag:
            results = [c for c in results if tag in c.get("tags", [])]

        if search:
            search_lower = search.lower()
            results = [
                c for c in results
                if search_lower in c["title"].lower()
            ]

        # Sort by timestamp, newest first
        results.sort(key=lambda x: x["timestamp"], reverse=True)
        return results

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation by ID."""
        conv_file = self.data_dir / f"{conversation_id}.json"
        if conv_file.exists():
            conv_file.unlink()
            self.index["conversations"] = [
                c for c in self.index["conversations"]
                if c["id"] != conversation_id
            ]
            self._save_index()
            return True
        return False

    def export_all(self, format: str = "json") -> str:
        """Export all conversations to the specified format."""
        conversations = []
        for entry in self.index["conversations"]:
            conv = self.get_conversation(entry["id"])
            if conv:
                conversations.append(conv)

        if format == "markdown":
            return self._to_markdown(conversations)
        return json.dumps(conversations, indent=2)

    def _to_markdown(self, conversations: list[dict]) -> str:
        """Convert conversations to markdown format."""
        lines = ["# Chat History Export\n"]

        for conv in conversations:
            lines.append(f"## {conv['title']}\n")
            lines.append(f"*{conv['timestamp']}*\n")
            if conv.get("tags"):
                lines.append(f"Tags: {', '.join(conv['tags'])}\n")
            lines.append("")

            for msg in conv["messages"]:
                role = msg["role"].capitalize()
                content = msg["content"]
                lines.append(f"**{role}:** {content}\n")

            lines.append("---\n")

        return "\n".join(lines)