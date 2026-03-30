# Quick Start Guide - AI LifeOS

## 🚀 Get Started in 5 Minutes

### Step 1: Prepare Environment (1 minute)
```bash
# Navigate to project directory
cd path/to/Ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies (2 minutes)
```bash
pip install -r requirements.txt
```

### Step 3: Run Application (30 seconds)
```bash
python run.py
```

### Step 4: Access in Browser (30 seconds)
- Open: http://localhost:5000
- Create account with signup
- Start using!

---

## 📋 Default Account (for Testing)

When you first run the app, create your own account or use these credentials to test:

- **Email**: test@example.com
- **Password**: password123

(Create this account manually through signup)

---

## 🎯 Quick Tour

### Dashboard (Home)
- See today's focus time
- View pending tasks
- Check AI recommendations
- Track productivity score

### Add Your First Task
1. Click "Add Task" button
2. Fill in task details
3. AI automatically sets priority
4. Click "Create Task"

### Start Focus Timer
1. Go to "Focus Timer"
2. Select a task (optional)
3. Choose 25 or 45 minutes
4. Click "Start"

### Upload Knowledge
1. Go to "Knowledge Base"
2. Click "Upload Document"
3. Select PDF or text file
4. Chat with AI or create flashcards

### Create Study Plan
1. Go to "Study Plans"
2. Click "Create Plan"
3. Enter subject and deadline
4. AI generates optimized schedule

### View Analytics
1. Go to "Analytics"
2. See productivity charts
3. View weekly report
4. Track progress

---

## ⌚ Key Shortcuts

- **Add Task**: Dashboard → Add Task button
- **Focus Timer**: Focus Timer in navbar
- **View Tasks**: Tasks in navbar
- **Check Analytics**: Analytics in navbar
- **Profile Settings**: Click your name → Profile

---

## 🔧 Troubleshooting Quick Fixes

### App won't start
```bash
# Try reinstalling dependencies
pip install -r requirements.txt --force-reinstall
python run.py
```

### Port 5000 already in use
```bash
# Windows: Find and kill process
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :5000
kill -9 <PID>
```

### Database corrupted
```bash
# Delete and recreate
rm lifeOS.db
python run.py
```

---

## 💡 Pro Tips

1. **Set Daily Goal**: Go to Profile and set your daily focus goal hours
2. **Use Categories**: Organize tasks by category for better filtering
3. **Enable Notifications**: Check "Enable Notifications" in profile
4. **Regular Backups**: Backup your `lifeOS.db` file regularly
5. **Archive Tasks**: Delete completed tasks to keep dashboard clean

---

## 📚 Learn More

- Check full README.md for detailed documentation
- Explore features one by one
- Try AI features (Priority suggestions, Flashcards, Chat)
- View analytics to understand your patterns

---

## 🆘 Need Help?

1. Check README.md Troubleshooting section
2. Review error messages in console
3. Ensure all dependencies installed: `pip list`
4. Check Flask version: `python -m flask --version`

---

## 🎉 You're All Set!

Your AI LifeOS is ready to boost your productivity!

Start with:
1. Create a task
2. Run a focus session
3. Upload a study material
4. Check your dashboard

Happy productivity! 🚀
