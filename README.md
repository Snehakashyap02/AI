# AI LifeOS - Smart Productivity and Knowledge Hub

A comprehensive AI-powered web application for intelligent task management, focused productivity tracking, knowledge base management, study planning, and advanced analytics.

## Features

### 🎯 Phase 1: Authentication System
- User registration and login with secure password hashing
- Session management with remember-me functionality
- User profile management with customizable settings
- Daily focus goals and theme preferences

### 📋 Phase 2: Smart Task Management
- Create, edit, delete, and track tasks
- AI-powered priority suggestions based on deadline and difficulty
- Task filtering and sorting by status, priority, category
- Estimated vs. actual time tracking
- Task completion rate analytics

### ⏱️ Phase 3: Focus Timer & Productivity Tracking
- Built-in Pomodoro focus timer (customizable duration)
- Session history and detailed statistics
- Focus score calculation based on completion quality
- Interruption tracking
- Daily focus time dashboard

### 📚 Phase 4: Personal Knowledge Base with AI
- Upload and process PDF, TXT, DOCX, MD files
- AI-powered content summarization
- Intelligent Q&A chat interface
- Automatic flashcard generation
- Favorite notes and categorization

### 🎓 Phase 5: AI Study Planner
- Create optimized study plans based on deadline and difficulty
- AI-generated daily study schedules
- Auto-convert study plans to actionable tasks
- Study progress tracking

### 🤖 Phase 6: AI Assistant & Smart Recommendations
- Personalized daily recommendations
- Burnout detection based on workload patterns
- Productivity insights and tips
- Streak tracking for consecutive productive days
- Smart task prioritization suggestions

### 📊 Phase 7: Advanced Analytics
- Productivity trends over 30 days
- Task completion statistics
- Focus time distribution by category
- Priority breakdown charts
- Weekly productivity reports
- Study plan progress tracking

### 🎨 Phase 8: Modern UI with Responsive Design
- Fully responsive Bootstrap-based design
- Dark/light theme support
- Smooth animations and transitions
- Interactive charts with Chart.js
- Mobile-optimized navigation

### 🚀 Phase 9: Integrated System
- Centralized dashboard combining all modules
- Complete local deployment support
- One-click setup and initialization
- Comprehensive documentation

## Tech Stack

### Backend
- **Framework**: Flask 2.3.3
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with Werkzeug security
- **File Processing**: PyPDF2 for PDF extraction

### Frontend
- **Framework**: Bootstrap 5.3
- **Charts**: Chart.js 4.4
- **Icons**: Font Awesome 6.4
- **Frontend Logic**: Vanilla JavaScript

### AI/ML
- **Text Processing**: NLTK 3.8.1
- **Summarization**: Extractive summarization
- **Q&A**: Keyword matching and sentence extraction
- **Scheduling**: Custom scheduling algorithms

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git (optional)

### Step 1: Clone or Download the Project

```bash
# If cloning from repository
git clone <repository-url>
cd Ai

# Or extract from ZIP file
cd /path/to/Ai
```

### Step 2: Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Initialize Database

```bash
# The database will be created automatically when you first run the app
# But you can pre-initialize it:
python
>>> from app import create_app, db
>>> app = create_app()
>>> with app.app_context():
>>>     db.create_all()
>>>     print("Database initialized!")
>>> exit()
```

### Step 5: Run the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

## Usage Guide

### First Time Setup

1. **Create Account**
   - Go to `http://localhost:5000/auth/signup`
   - Enter your name, email, and password
   - Click "Sign Up"

2. **Log In**
   - Go to `http://localhost:5000/auth/login`
   - Enter your credentials
   - Check "Remember me" to stay logged in

3. **Update Profile**
   - Click your name in the top-right corner
   - Click "Profile"
   - Set your daily focus goal, theme preference, and notification settings

### Managing Tasks

1. **Create a Task**
   - Go to Tasks > Add New Task
   - Fill in the task details
   - The AI will automatically suggest priority based on deadline and difficulty
   - Click "Create Task"

2. **View and Filter Tasks**
   - Go to Tasks
   - Use the filters for status, priority, and sorting
   - Click on a task to edit or delete it

3. **Complete a Task**
   - Click the "Complete" button on any task
   - The task will move to completed status

### Using the Focus Timer

1. **Start a Focus Session**
   - Go to Focus Timer
   - Optionally select a task to focus on
   - Choose your session duration (25, 45, 60, or 90 minutes)
   - Click "Start"

2. **End a Session**
   - Click "Stop" when done
   - The system calculates your focus score
   - Session is logged to your history

3. **View Statistics**
   - Go to Focus > Statistics
   - See your focus trends, completion rates, and average scores

### Knowledge Base Management

1. **Upload Documents**
   - Go to Knowledge Base > Upload Document
   - Select a PDF, TXT, DOCX, or MD file
   - Enter a title and category
   - The AI will automatically:
     - Extract text
     - Generate a summary
     - Extract key points
     - Create flashcards

2. **Chat with Your Documents**
   - Go to your note
   - Click "Chat" button
   - Ask questions about the content
   - AI will provide answers based on the document

3. **Study with Flashcards**
   - Go to your note
   - Click "Flashcards" button
   - Click cards to reveal answers
   - Use navigation buttons to move through cards

### Study Planning

1. **Create a Study Plan**
   - Go to Study Plans > Create Plan
   - Enter subject, deadline, difficulty level
   - Set daily available hours
   - Click "Create Plan"

2. **View Generated Schedule**
   - The AI generates an optimized daily study schedule
   - View topics and time allocations for each day

3. **Convert to Tasks**
   - Click "Convert to Tasks"
   - Study sessions are automatically created in your task list

### Analytics Dashboard

1. **View Productivity Trends**
   - Go to Analytics
   - See 30-day productivity trends
   - Track focus hours and task completion rates

2. **Generate Reports**
   - View task status pie chart
   - See focus distribution by category
   - Check weekly productivity report

### AI Assistant

1. **Get Personalized Recommendations**
   - Go to Dashboard or AI Assistant
   - View AI-powered daily recommendations
   - See your productivity score and streak

2. **Weekly Insights**
   - Check weekly task creation and completion rates
   - Find your most productive day
   - Track burnout risks

## Configuration

### Environment Variables

Create a `.env` file in the root directory (optional):

```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///lifeOS.db
```

### Settings

Edit `config.py` to customize:
- Maximum upload file size
- Session timeout duration
- Allowed file extensions
- Database URI

## Database Schema

### Users Table
- `id` (Primary Key)
- `name`, `email`, `password_hash`
- `daily_goal_hours`, `theme`, `notifications_enabled`
- `bio`, `created_at`, `updated_at`

### Tasks Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `title`, `description`
- `deadline`, `priority`, `difficulty`
- `status`, `category`, `tags`
- `estimated_hours`, `actual_hours`
- `created_at`, `updated_at`, `completed_at`

### Focus Sessions Table
- `id` (Primary Key)
- `user_id` (Foreign Key), `task_id` (Foreign Key)
- `duration_minutes`, `actual_duration_minutes`
- `completed`, `focus_score`
- `start_time`, `end_time`
- `interruptions`, `notes`

### Notes Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `title`, `content`, `source_file`
- `category`, `tags`, `is_favorite`
- `summary`, `key_points`, `flashcards`
- `created_at`, `updated_at`

### Study Plans Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `title`, `subject`, `description`
- `deadline`, `difficulty_level`, `daily_available_hours`
- `schedule`, `progress_percentage`
- `is_active`, `created_at`, `updated_at`
- `started_at`, `completed_at`

### Achievements Table
- `id` (Primary Key)
- `user_id` (Foreign Key)
- `badge_name`, `description`
- `achievement_type`, `current_value`, `target_value`
- `points`, `is_completed`, `earned_at`

## API Endpoints

### Authentication
- `POST /auth/signup` - Register new user
- `POST /auth/login` - Log in user
- `GET /auth/logout` - Log out user
- `GET /auth/profile` - View profile
- `POST /auth/profile/update` - Update profile

### Tasks
- `GET /tasks/` - List all tasks
- `POST /tasks/add` - Create new task
- `GET /tasks/<id>/edit` - Edit task
- `POST /tasks/<id>/delete` - Delete task
- `POST /tasks/<id>/toggle` - Toggle task completion

### Focus Timer
- `GET /focus/` - Open timer
- `POST /focus/session/start` - Start session
- `POST /focus/session/<id>/end` - End session
- `GET /focus/history` - View history
- `GET /focus/stats` - View statistics

### Knowledge Base
- `GET /knowledge/` - View library
- `POST /knowledge/upload` - Upload document
- `GET /knowledge/note/<id>` - View note
- `POST /knowledge/note/<id>/chat` - Chat with note
- `GET /knowledge/note/<id>/flashcards` - Generate flashcards
- `POST /knowledge/note/<id>/delete` - Delete note

### Study Plans
- `GET /study/` - View plans
- `POST /study/create` - Create plan
- `GET /study/plan/<id>` - View plan
- `POST /study/plan/<id>/convert` - Convert to tasks
- `POST /study/plan/<id>/delete` - Delete plan

### Analytics
- `GET /analytics/` - View dashboard
- `GET /analytics/api/productivity-trends` - Get trends
- `GET /analytics/api/focus-distribution` - Get distribution
- `GET /analytics/api/task-statistics` - Get statistics
- `GET /analytics/api/weekly-report` - Get weekly report
- `GET /analytics/api/priority-breakdown` - Get breakdown
- `GET /analytics/api/study-progress` - Get study progress

### AI Assistant
- `GET /ai/assistant` - View assistant
- `GET /ai/api/recommendations` - Get recommendations
- `GET /ai/api/productivity-score` - Get score
- `GET /ai/api/insights` - Get insights

## Troubleshooting

### Port Already in Use
```bash
# On Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# On macOS/Linux
lsof -i :5000
kill -9 <PID>
```

### Database Issues
```bash
# Delete old database and reinitialize
rm lifeOS.db
python run.py
```

### Module Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### PDF Upload Not Working
- Ensure PyPDF2 is installed: `pip install PyPDF2`
- Check file size (max 50MB)
- Try a different PDF file

## Performance Tips

1. **Database Optimization**
   - Index frequently searched columns
   - Archive old completed tasks regularly
   - Clean up old focus sessions monthly

2. **Frontend Optimization**
   - Use browser caching
   - Minimize CSS/JS files in production
   - Optimize image sizes

3. **Backend Optimization**
   - Use connection pooling
   - Cache frequently accessed data
   - Implement pagination for large datasets

## Security Best Practices

1. **Change Secret Key**
   ```python
   # In config.py, set a strong SECRET_KEY
   SECRET_KEY = 'your-very-secure-random-string-here'
   ```

2. **Enable HTTPS in Production**
   - Use SSL certificates
   - Set `SESSION_COOKIE_SECURE = True`
   - Set `SESSION_COOKIE_HTTPONLY = True`

3. **Regular Backups**
   ```bash
   # Backup database
   cp lifeOS.db lifeOS.db.backup
   ```

## Development

### Project Structure
```
Ai/
├── app/
│   ├── routes/              # Flask blueprints
│   ├── models/              # SQLAlchemy models
│   ├── templates/           # HTML templates
│   ├── static/              # CSS, JS, images
│   ├── ai_modules/          # AI processing modules
│   └── __init__.py
├── config.py                # Configuration
├── run.py                   # Application entry point
├── requirements.txt         # Dependencies
└── README.md               # This file
```

### Adding New Features

1. Create models in `app/models/`
2. Create routes in `app/routes/`
3. Create templates in `app/templates/`
4. Register blueprint in `app/__init__.py`

### Testing

```bash
# Create a test file
# Run tests
python -m pytest
```

## Deployment

### Local Deployment (Development)
```bash
python run.py
```

### Production Deployment

#### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

#### Using Docker
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions:
1. Check the Troubleshooting section
2. Review the code comments
3. Check Flask and SQLAlchemy documentation

## Roadmap

### Future Enhancements
- [ ] Integration with calendar systems (Google Calendar, Outlook)
- [ ] Advanced AI with NLP for better recommendations
- [ ] Mobile app (React Native or Flutter)
- [ ] Cloud sync and backup
- [ ] Social features (team collaboration)
- [ ] Advanced reporting and export features
- [ ] Voice-based task input
- [ ] Integration with popular productivity tools

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Authors

AI LifeOS Development Team - 2026

## Changelog

### Version 1.0.0 (Initial Release)
- All 9 phases implemented
- Complete authentication system
- Task management with AI priority
- Focus timer with analytics
- Knowledge base with AI features
- Study planner system
- AI assistant with recommendations
- Advanced analytics dashboard
- Responsive UI design
