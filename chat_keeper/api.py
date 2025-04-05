"""Flask REST API for managing chat conversations."""

from flask import Flask, request, jsonify, Response
from chat_keeper.storage import ConversationStorage

app = Flask(__name__)
storage = ConversationStorage()


@app.route("/conversations", methods=["GET"])
def list_conversations():
    """List all conversations with optional search and tag filters."""
    search = request.args.get("search")
    tag = request.args.get("tag")
    conversations = storage.list_conversations(search=search, tag=tag)
    return jsonify({"conversations": conversations})


@app.route("/conversations", methods=["POST"])
def create_conversation():
    """Create a new conversation."""
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    title = data.get("title", "Untitled Conversation")
    messages = data.get("messages", [])
    tags = data.get("tags", [])

    if not messages:
        return jsonify({"error": "Messages are required"}), 400

    conversation_id = storage.save_conversation(
        title=title,
        messages=messages,
        tags=tags
    )

    return jsonify({
        "id": conversation_id,
        "message": "Conversation saved successfully"
    }), 201


@app.route("/conversations/<conversation_id>", methods=["GET"])
def get_conversation(conversation_id: str):
    """Retrieve a specific conversation by ID."""
    conversation = storage.get_conversation(conversation_id)

    if not conversation:
        return jsonify({"error": "Conversation not found"}), 404

    return jsonify(conversation)


@app.route("/conversations/<conversation_id>", methods=["DELETE"])
def delete_conversation(conversation_id: str):
    """Delete a conversation by ID."""
    if storage.delete_conversation(conversation_id):
        return jsonify({"message": "Conversation deleted"})
    return jsonify({"error": "Conversation not found"}), 404


@app.route("/export", methods=["GET"])
def export_conversations():
    """Export all conversations to JSON or Markdown format."""
    export_format = request.args.get("format", "json")

    if export_format not in ["json", "markdown"]:
        return jsonify({"error": "Invalid format. Use 'json' or 'markdown'"}), 400

    content = storage.export_all(format=export_format)

    if export_format == "markdown":
        return Response(
            content,
            mimetype="text/markdown",
            headers={"Content-Disposition": "attachment; filename=chats.md"}
        )

    return Response(
        content,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=chats.json"}
    )


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)