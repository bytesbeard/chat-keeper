# Chat Keeper API Documentation

Complete API reference for the Chat Keeper REST API.

## Base URL

```
http://localhost:5000/api
```

## Endpoints

### Conversations

#### List All Conversations

```http
GET /api/conversations
```

**Response:**
```json
{
    "conversations": [
        {
            "id": "uuid-string",
            "title": "Conversation Title",
            "tags": ["tag1", "tag2"],
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-01-15T11:45:00Z",
            "message_count": 5
        }
    ]
}
```

#### Create Conversation

```http
POST /api/conversations
Content-Type: application/json
```

**Request Body:**
```json
{
    "title": "New Conversation",
    "tags": ["optional", "tags"]
}
```

**Response:** `201 Created`
```json
{
    "id": "generated-uuid",
    "title": "New Conversation",
    "tags": ["optional", "tags"],
    "created_at": "2024-01-15T10:30:00Z",
    "messages": []
}
```

#### Get Conversation

```http
GET /api/conversations/:id
```

**Response:**
```json
{
    "id": "uuid-string",
    "title": "Conversation Title",
    "tags": ["tag1"],
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T11:45:00Z",
    "messages": [
        {
            "id": "message-uuid",
            "role": "user",
            "content": "Hello!",
            "timestamp": "2024-01-15T10:30:00Z"
        }
    ]
}
```

#### Delete Conversation

```http
DELETE /api/conversations/:id
```

**Response:** `204 No Content`

### Messages

#### Add Message to Conversation

```http
POST /api/conversations/:id/messages
Content-Type: application/json
```

**Request Body:**
```json
{
    "role": "user",
    "content": "Message content here"
}
```

**Valid roles:** `user`, `assistant`, `system`

**Response:** `201 Created`
```json
{
    "id": "message-uuid",
    "role": "user",
    "content": "Message content here",
    "timestamp": "2024-01-15T10:30:00Z"
}
```

### Search

#### Search Conversations

```http
GET /api/search?q=query&tags=tag1,tag2&start_date=2024-01-01&end_date=2024-12-31
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | string | Search query (searches title and message content) |
| `tags` | string | Comma-separated list of tags to filter by |
| `start_date` | string | Filter conversations after this date (ISO format) |
| `end_date` | string | Filter conversations before this date (ISO format) |

**Response:**
```json
{
    "results": [
        {
            "conversation": { ... },
            "relevance_score": 0.85,
            "matching_messages": [0, 3, 5]
        }
    ],
    "total": 10
}
```

### Export

#### Export Conversations

```http
GET /api/export?format=markdown&conversation_id=optional-uuid
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `format` | string | Export format: `markdown` or `json` |
| `conversation_id` | string | Optional: Export specific conversation only |

**Response (markdown):**
```
Content-Type: text/markdown
Content-Disposition: attachment; filename="export.md"
```

**Response (json):**
```
Content-Type: application/json
Content-Disposition: attachment; filename="export.json"
```

## Error Responses

All errors return JSON with the following structure:

```json
{
    "error": "Error type",
    "message": "Detailed error message"
}
```

### Common Status Codes

| Code | Description |
|------|-------------|
| `400` | Bad Request - Invalid input |
| `404` | Not Found - Resource doesn't exist |
| `500` | Internal Server Error |
