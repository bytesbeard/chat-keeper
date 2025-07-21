"""Flask API for chat-keeper."""

from datetime import datetime
from flask import Flask, request, jsonify
from chat_keeper.storage import ConversationStorage
from chat_keeper.models import Conversation, Message
from chat_keeper.search import ConversationSearch


def create_app(storage_path: str = "conversations") -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    storage = ConversationStorage(storage_path)
    search = ConversationSearch(storage)
    
    @app.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({"status": "healthy", "service": "chat-keeper"})
    
    @app.route("/conversations", methods=["POST"])
    def create_conversation():
        """Create a new conversation."""
        data = request.get_json()
        
        if not data or "title" not in data:
            return jsonify({"error": "Title is required"}), 400
        
        conversation = Conversation(
            title=data["title"],
            tags=data.get("tags", [])
        )
        
        # Add initial messages if provided
        for msg_data in data.get("messages", []):
            message = Message(
                role=msg_data.get("role", "user"),
                content=msg_data.get("content", "")
            )
            conversation.add_message(message)
        
        storage.save_conversation(conversation)
        
        return jsonify({
            "id": conversation.id,
            "message": "Conversation created successfully"
        }), 201
    
    @app.route("/conversations", methods=["GET"])
    def list_conversations():
        """List all conversations."""
        conversations = storage.list_conversations()
        return jsonify({
            "conversations": [
                {
                    "id": c.id,
                    "title": c.title,
                    "tags": c.tags,
                    "created_at": c.created_at.isoformat(),
                    "message_count": len(c.messages)
                }
                for c in conversations
            ]
        })
    
    @app.route("/conversations/<conversation_id>", methods=["GET"])
    def get_conversation(conversation_id: str):
        """Get a specific conversation."""
        conversation = storage.get_conversation(conversation_id)
        
        if not conversation:
            return jsonify({"error": "Conversation not found"}), 404
        
        return jsonify(conversation.to_dict())
    
    @app.route("/conversations/<conversation_id>/messages", methods=["POST"])
    def add_message(conversation_id: str):
        """Add a message to a conversation."""
        conversation = storage.get_conversation(conversation_id)
        
        if not conversation:
            return jsonify({"error": "Conversation not found"}), 404
        
        data = request.get_json()
        
        if not data or "content" not in data:
            return jsonify({"error": "Content is required"}), 400
        
        message = Message(
            role=data.get("role", "user"),
            content=data["content"]
        )
        
        conversation.add_message(message)
        storage.save_conversation(conversation)
        
        return jsonify({
            "id": message.id,
            "message": "Message added successfully"
        }), 201
    
    @app.route("/conversations/<conversation_id>", methods=["DELETE"])
    def delete_conversation(conversation_id: str):
        """Delete a conversation."""
        success = storage.delete_conversation(conversation_id)
        
        if not success:
            return jsonify({"error": "Conversation not found"}), 404
        
        return jsonify({"message": "Conversation deleted successfully"})
    
    @app.route("/search", methods=["GET"])
    def search_conversations():
        """Search conversations with various filters."""
        text_query = request.args.get("q")
        tags = request.args.getlist("tag")
        start_date_str = request.args.get("start_date")
        end_date_str = request.args.get("end_date")
        match_all_tags = request.args.get("match_all", "false").lower() == "true"
        
        start_date = None
        end_date = None
        
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str)
            except ValueError:
                return jsonify({"error": "Invalid start_date format"}), 400
        
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str)
            except ValueError:
                return jsonify({"error": "Invalid end_date format"}), 400
        
        results = search.combined_search(
            text_query=text_query,
            tags=tags if tags else None,
            start_date=start_date,
            end_date=end_date,
            match_all_tags=match_all_tags
        )
        
        return jsonify({
            "results": [
                {
                    "id": c.id,
                    "title": c.title,
                    "tags": c.tags,
                    "created_at": c.created_at.isoformat(),
                    "message_count": len(c.messages)
                }
                for c in results
            ],
            "count": len(results)
        })
    
    @app.route("/tags", methods=["GET"])
    def get_all_tags():
        """Get all unique tags."""
        tags = search.get_all_tags()
        return jsonify({"tags": tags})
    
    @app.route("/statistics", methods=["GET"])
    def get_statistics():
        """Get conversation statistics."""
        stats = search.get_statistics()
        return jsonify(stats)
    
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
