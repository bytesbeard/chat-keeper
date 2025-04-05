# Chat Keeper

A simple conversation logger that stores and browses AI chat histories. Helps users save, organize, and search through their AI assistant conversations for future reference and learning.

## Features

- Save chat conversations with timestamps and tags via REST API
- Browse and search past conversations through Streamlit dashboard
- Export conversation history to markdown or JSON formats

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/chat-keeper.git
cd chat-keeper

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start the API Server

```bash
python -m chat_keeper.api
```

The Flask API runs on `http://localhost:5000`.

### Start the Dashboard

```bash
streamlit run chat_keeper/dashboard.py
```

The Streamlit dashboard opens at `http://localhost:8501`.

### API Examples

```bash
# Save a conversation
curl -X POST http://localhost:5000/conversations \
  -H "Content-Type: application/json" \
  -d '{"title": "Python Help", "messages": [{"role": "user", "content": "How do I read a file?"}], "tags": ["python", "basics"]}'

# List all conversations
curl http://localhost:5000/conversations

# Search conversations
curl "http://localhost:5000/conversations?search=python&tag=basics"

# Export to JSON
curl http://localhost:5000/export?format=json -o chats.json

# Export to Markdown
curl http://localhost:5000/export?format=markdown -o chats.md
```

## Project Structure

```
chat-keeper/
├── chat_keeper/
│   ├── __init__.py
│   ├── api.py          # Flask REST API
│   ├── dashboard.py    # Streamlit UI
│   └── storage.py      # Data persistence
├── data/               # Stored conversations
├── requirements.txt
└── README.md
```

## License

MIT License