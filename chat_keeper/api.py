"""Flask API for chat-keeper."""

from datetime import datetime
from flask import Flask, request, jsonify
from .models import Conversation, Message
from .storage import ConversationStorage
from .search import ConversationSearch
import uuid

app = Flask(__name__)
storage = ConversationStorage()
search = ConversationSearch(storage)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route('/conversations', methods=['POST'])
def create_conversation():
    """Create a new conversation."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        # Validate messages if provided
        messages = []
        if data.get('messages'):
            if not isinstance(data['messages'], list):
                return jsonify({"error": "Messages must be a list"}), 400
            
            for msg_data in data['messages']:
                if not isinstance(msg_data, dict):
                    return jsonify({"error": "Each message must be an object"}), 400
                if not msg_data.get('role') or not msg_data.get('content'):
                    return jsonify({"error": "Each message must have role and content"}), 400
                
                messages.append(Message(
                    role=str(msg_data['role']),
                    content=str(msg_data['content']),
                    timestamp=datetime.now()
                ))
        
        # Validate tags if provided
        tags = []
        if data.get('tags'):
            if not isinstance(data['tags'], list):
                return jsonify({"error": "Tags must be a list"}), 400
            tags = [str(t).strip() for t in data['tags'] if t and str(t).strip()]
        
        conversation = Conversation(
            id=str(uuid.uuid4()),
            title=str(data.get('title', 'Untitled'))[:200],  # Limit title length
            tags=tags[:20],  # Limit number of tags
            created_at=datetime.now(),
            updated_at=datetime.now(),
            messages=messages
        )
        
        conversation_id = storage.save(conversation)
        
        return jsonify({
            "id": conversation_id,
            "message": "Conversation created successfully"
        }), 201
        
    except Exception as e:
        return jsonify({"error": f"Failed to create conversation: {str(e)}"}), 500


@app.route('/conversations', methods=['GET'])
def list_conversations():
    """List all conversations."""
    try:
        conversations = storage.list_all()
        
        return jsonify({
            "conversations": [
                {
                    "id": conv.id,
                    "title": conv.title,
                    "tags": conv.tags or [],
                    "created_at": conv.created_at.isoformat() if conv.created_at else None,
                    "message_count": len(conv.messages) if conv.messages else 0
                }
                for conv in conversations
            ]
        })
    except Exception as e:
        return jsonify({"error": f"Failed to list conversations: {str(e)}"}), 500


@app.route('/conversations/<conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """Get a specific conversation."""
    try:
        if not conversation_id:
            return jsonify({"error": "Conversation ID is required"}), 400
        
        conversation = storage.load(conversation_id)
        
        if not conversation:
            return jsonify({"error": "Conversation not found"}), 404
        
        return jsonify({
            "id": conversation.id,
            "title": conversation.title,
            "tags": conversation.tags or [],
            "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
            "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat() if msg.timestamp else None
                }
                for msg in (conversation.messages or [])
            ]
        })
    except Exception as e:
        return jsonify({"error": f"Failed to get conversation: {str(e)}"}), 500


@app.route('/conversations/<conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """Delete a conversation."""
    try:
        if not conversation_id:
            return jsonify({"error": "Conversation ID is required"}), 400
        
        if storage.delete(conversation_id):
            return jsonify({"message": "Conversation deleted successfully"})
        else:
            return jsonify({"error": "Conversation not found"}), 404
    except Exception as e:
        return jsonify({"error": f"Failed to delete conversation: {str(e)}"}), 500


@app.route('/conversations/<conversation_id>/messages', methods=['POST'])
def add_message(conversation_id):
    """Add a message to an existing conversation."""
    try:
        if not conversation_id:
            return jsonify({"error": "Conversation ID is required"}), 400
        
        conversation = storage.load(conversation_id)
        
        if not conversation:
            return jsonify({"error": "Conversation not found"}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        if not data.get('role') or not data.get('content'):
            return jsonify({"error": "Message must have role and content"}), 400
        
        message = Message(
            role=str(data['role']),
            content=str(data['content']),
            timestamp=datetime.now()
        )
        
        if conversation.messages is None:
            conversation.messages = []
        conversation.messages.append(message)
        conversation.updated_at = datetime.now()
        
        storage.save(conversation)
        
        return jsonify({"message": "Message added successfully"}), 201
    except Exception as e:
        return jsonify({"error": f"Failed to add message: {str(e)}"}), 500


@app.route('/search', methods=['GET'])
def search_conversations():
    """Search conversations."""
    try:
        query = request.args.get('q', '').strip()
        tags = request.args.getlist('tag')
        
        # Parse limit with validation
        try:
            limit = int(request.args.get('limit', 50))
        except ValueError:
            limit = 50
        
        results = search.search(
            query=query if query else None,
            tags=tags if tags else None,
            limit=limit
        )
        
        return jsonify({
            "results": [
                {
                    "id": r.conversation.id,
                    "title": r.conversation.title,
                    "tags": r.conversation.tags or [],
                    "score": r.score,
                    "matches": r.matches
                }
                for r in results
            ]
        })
    except Exception as e:
        return jsonify({"error": f"Search failed: {str(e)}"}), 500


@app.route('/tags', methods=['GET'])
def get_tags():
    """Get all unique tags."""
    try:
        tags = search.get_all_tags()
        return jsonify({"tags": tags})
    except Exception as e:
        return jsonify({"error": f"Failed to get tags: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
