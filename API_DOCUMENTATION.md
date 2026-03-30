# AI LifeOS - API Documentation

## Overview

AI LifeOS provides a RESTful API for all core functionalities. All endpoints require authentication except for auth endpoints.

## Authentication

### Login
```
POST /auth/login
Content-Type: application/x-www-form-urlencoded

email=user@example.com&password=password123
```

Response:
```json
{
  "success": true,
  "user_id": 1,
  "name": "John Doe"
}
```

### Logout
```
GET /auth/logout
```

## Task API

### List Tasks
```
GET /tasks/?status=pending&priority=high&sort=deadline
```

Query Parameters:
- `status`: pending, in_progress, completed, cancelled
- `priority`: low, medium, high, urgent
- `sort`: deadline, priority, created

Response:
```json
[
  {
    "id": 1,
    "title": "Task Title",
    "deadline": "2026-02-28T10:00:00",
    "priority": "high",
    "difficulty": "medium",
    "status": "pending"
  }
]
```

### Create Task
```
POST /tasks/add
Content-Type: application/x-www-form-urlencoded

title=My Task&difficulty=medium&priority=high&deadline=2026-02-28T10:00:00
```

### Get Task
```
GET /tasks/<task_id>/edit
```

### Update Task
```
POST /tasks/<task_id>/edit
Content-Type: application/x-www-form-urlencoded

title=Updated Title&status=completed
```

### Delete Task
```
POST /tasks/<task_id>/delete
```

### Toggle Task
```
POST /tasks/<task_id>/toggle
Content-Type: application/json

{}
```

Response:
```json
{
  "success": true,
  "status": "completed"
}
```

## Focus Session API

### Start Session
```
POST /focus/session/start
Content-Type: application/json

{
  "task_id": 1,
  "duration": 25
}
```

Response:
```json
{
  "success": true,
  "session_id": 1,
  "start_time": "2026-02-22T10:00:00"
}
```

### End Session
```
POST /focus/session/<session_id>/end
Content-Type: application/json

{
  "completed": true,
  "interruptions": 0
}
```

Response:
```json
{
  "success": true,
  "actual_duration": 25,
  "focus_score": 85.5
}
```

### Get History
```
GET /focus/history
```

Response:
```json
[
  {
    "id": 1,
    "duration_minutes": 25,
    "actual_duration_minutes": 24,
    "completed": true,
    "start_time": "2026-02-22T10:00:00",
    "end_time": "2026-02-22T10:25:00",
    "focus_score": 96.0,
    "interruptions": 0
  }
]
```

## Knowledge Base API

### List Notes
```
GET /knowledge/
```

Response:
```json
[
  {
    "id": 1,
    "title": "Note Title",
    "content": "Note content...",
    "category": "Study",
    "created_at": "2026-02-22T10:00:00",
    "summary": "Note summary..."
  }
]
```

### Upload Document
```
POST /knowledge/upload
Content-Type: multipart/form-data

file=<file>&title=My Document&category=Study
```

### Get Note
```
GET /knowledge/note/<note_id>
```

### Chat with Note
```
POST /knowledge/note/<note_id>/chat
Content-Type: application/json

{
  "question": "What is the main topic?"
}
```

Response:
```json
{
  "success": true,
  "question": "What is the main topic?",
  "answer": "The main topic is..."
}
```

### Generate Flashcards
```
GET /knowledge/note/<note_id>/flashcards
```

### Delete Note
```
POST /knowledge/note/<note_id>/delete
```

## Study Plan API

### List Plans
```
GET /study/
```

Response:
```json
{
  "active_plans": [
    {
      "id": 1,
      "title": "Study Plan",
      "subject": "Mathematics",
      "deadline": "2026-03-01T00:00:00",
      "difficulty_level": "medium",
      "daily_available_hours": 4.0,
      "progress_percentage": 25.0
    }
  ],
  "completed_plans": []
}
```

### Create Plan
```
POST /study/create
Content-Type: application/x-www-form-urlencoded

title=Study Plan&subject=Math&difficulty_level=medium&daily_available_hours=4&deadline=2026-03-01T00:00:00
```

### Get Plan
```
GET /study/plan/<plan_id>
```

### Convert to Tasks
```
POST /study/plan/<plan_id>/convert
```

Response:
```json
{
  "success": true,
  "tasks_created": 10
}
```

## Analytics API

### Productivity Trends
```
GET /analytics/api/productivity-trends
```

Response:
```json
{
  "dates": ["2026-01-23", "2026-01-24", ...],
  "focus_hours": [2.5, 3.0, ...],
  "tasks_completed": [1, 2, ...]
}
```

### Task Statistics
```
GET /analytics/api/task-statistics
```

Response:
```json
{
  "completed": 10,
  "pending": 5,
  "in_progress": 2,
  "cancelled": 1,
  "total": 18,
  "completion_rate": 55.56
}
```

### Focus Distribution
```
GET /analytics/api/focus-distribution
```

Response:
```json
{
  "labels": ["Work", "Study", "Personal"],
  "data": [10.5, 8.2, 5.1]
}
```

### Weekly Report
```
GET /analytics/api/weekly-report
```

Response:
```json
[
  {
    "day": "Monday",
    "focus_hours": 4.5,
    "tasks_completed": 3,
    "date": "2026-02-22"
  },
  ...
]
```

## AI Assistant API

### Get Recommendations
```
GET /ai/api/recommendations
```

Response:
```json
[
  {
    "type": "urgent",
    "icon": "⚡",
    "title": "Urgent Tasks",
    "message": "You have 2 urgent task(s)",
    "action": "View Tasks"
  },
  ...
]
```

### Get Productivity Score
```
GET /ai/api/productivity-score
```

Response:
```json
{
  "score": 72.5,
  "level": "Good",
  "streak": 5,
  "completed_tasks": 3,
  "focus_hours": 2.5,
  "goal_hours": 4.0
}
```

### Get Insights
```
GET /ai/api/insights
```

Response:
```json
{
  "weekly_tasks_created": 12,
  "weekly_tasks_completed": 8,
  "completion_rate": 66.67,
  "weekly_focus_hours": 18.5,
  "average_daily_focus": 2.64,
  "most_productive_day": "Wednesday"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "Missing required field: title"
}
```

### 401 Unauthorized
```json
{
  "error": "Please log in first"
}
```

### 403 Forbidden
```json
{
  "error": "Unauthorized access"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "An unexpected error occurred"
}
```

## Rate Limiting

No rate limiting implemented by default. For production, add:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)
```

## CORS Configuration

For frontend integrations, configure CORS:

```python
from flask_cors import CORS

CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type"]
    }
})
```

## Pagination

For list endpoints, implement pagination:

```
GET /tasks/?page=1&per_page=20
```

## Sorting

Sort by multiple fields:

```
GET /tasks/?sort=priority,-deadline
```

## Filtering

Use advanced filtering:

```
GET /tasks/?difficulty=hard&priority__gte=medium&created_at__gte=2026-01-01
```

## API Testing

### Using cURL
```bash
curl -X POST http://localhost:5000/tasks/add \
  -d "title=Test Task&difficulty=medium" \
  -H "Content-Type: application/x-www-form-urlencoded"
```

### Using Python Requests
```python
import requests

response = requests.post('http://localhost:5000/tasks/add', data={
    'title': 'Test Task',
    'difficulty': 'medium'
})

print(response.json())
```

### Using JavaScript Fetch
```javascript
fetch('http://localhost:5000/tasks/add', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
    },
    body: 'title=Test Task&difficulty=medium'
})
.then(r => r.json())
.then(data => console.log(data))
```

## API Versioning

Current version: **v1.0.0**

Future versions will be prefixed: `/api/v2/...`

## Webhooks

Future enhancement to notify external services of events:
- Task created
- Focus session completed
- Study plan milestone reached

## Support

For API questions and issues:
1. Check this documentation
2. Review code in `app/routes/`
3. Check error messages
4. Enable debug mode in development

Debug mode:
```python
app.config['DEBUG'] = True
app.run(debug=True)
```

Happy coding! 🚀
