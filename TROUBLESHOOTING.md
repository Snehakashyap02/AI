# 🆘 Troubleshooting Guide

## Common Issues & Solutions

### 1. Signup Button Not Working

**Symptom**: Click "Create Account" but nothing happens

**Solutions**:
1. Check browser console for errors (F12 → Console)
2. Verify all form fields are filled
3. Password must be at least 6 characters
4. Passwords must match
5. Email might already be registered
6. Restart Flask server: `python run.py`

**If still not working**:
```
bash
# Check if Flask is running
# Should see: "Running on http://127.0.0.1:5000"

# Check for errors
# Look for red text in terminal

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Restart
python run.py
```

---

### 2. Login Doesn't Go to Dashboard

**Symptom**: Click "Log In" but stays on login page

**Solutions**:
1. Clear browser cookies
2. Verify email/username exists
3. Verify password is correct
4. Try with email instead of username (or vice versa)
5. Check that Flask-Login is installed: `pip list | find Flask-Login`

**Test it**:
```
bash
# Signup first with known credentials
# Then try login with those credentials
```

---

### 3. Email Validation Error

**Symptom**: "Invalid email or password" but email is correct

**Solutions**:
1. Try login with username instead of email
2. Username is the full name entered during signup
3. Email is case-insensitive, try it anyway
4. Check for extra spaces before/after

**Example**:
```
Signup with: "John Doe" as name
Can login with: "John Doe" OR email address
```

---

### 4. Colors Look Wrong

**Symptom**: Signup/Login page shows wrong colors

**Solutions**:
1. Clear browser cache: `Ctrl+F5` (or `Cmd+Shift+R` on Mac)
2. Restart Flask server: `Ctrl+C` then `python run.py`
3. Check CSS file exists: `app/static/css/style.css`
4. Check CSS is linked in HTML: `<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">`

**Verify colors**:
- Signup page: GREEN border (#00ff88)
- Login page: BLUE border (#0099ff)
- Both: Dark background (#0a0e27)

---

### 5. Email Not Being Sent

**Symptom**: Signup/login works but no email received

**Solutions**:
1. Check spam/junk folder
2. Email sending is OPTIONAL - app works without it
3. If you want emails, see EMAIL_SETUP.md
4. Check terminal for "Failed to send email" message

**To test email**:
1. Follow EMAIL_SETUP.md for Gmail setup
2. Create `.env` file with credentials
3. Restart Flask: `python run.py`
4. Try signup again
5. Check inbox (and spam folder)

---

### 6. "ModuleNotFoundError: No module named 'flask_mail'"

**Symptom**: Error when Flask starts up

**Solution**:
```
bash
# Install Flask-Mail
pip install Flask-Mail

# Or reinstall all dependencies
pip install -r requirements.txt

# Then restart
python run.py
```

---

### 7. Database Errors

**Symptom**: "Database locked" or similar error

**Solutions**:
1. Close all Flask instances: `Ctrl+C`
2. Delete database file in `instance/` folder
3. Restart Flask: `python run.py`
4. Database will auto-create

```
bash
# On Windows - Database is in instance/ folder
rm instance/lifeOS.db
python run.py

# Or delete the file manually from instance/ folder
```

---

### 8. Port 5000 Already in Use

**Symptom**: "Address already in use" error

**Solutions**:
1. Close all Flask windows
2. Check for old processes: `netstat -ano | find 5000`
3. Kill process: `taskkill /PID <PID> /F`
4. Or use different port

```
bash
# Change port in run.py
# Change: app.run(host='0.0.0.0', port=5000)
# To: app.run(host='0.0.0.0', port=5001)
```

---

### 9. Form Validation Always Fails

**Symptom**: Forms show errors even with valid data

**Solutions**:
1. Check form field names match in HTML and Python
2. Verify no JavaScript errors: F12 → Console
3. Check HTML form method is POST: `<form method="POST">`
4. Reload page completely: `Ctrl+F5`

**Form field names must match**:
```
html
<!-- HTML -->
<input name="email">

# Python
email = request.form.get('email')
```

---

### 10. Passwords Not Matching Error

**Symptom**: "Passwords do not match" but they do

**Solutions**:
1. Check for extra spaces
2. Verify caps lock is off
3. Clear and re-enter passwords
4. Try different browser
5. Check that both fields have same value

**Form fields**:
```
html
<input id="password" name="password">
<input id="confirm_password" name="confirm_password">
```

---

### 11. "AttributeError: 'User' object has no attribute 'email'"

**Symptom**: Database error after signup

**Solutions**:
1. Delete database in `instance/` folder
2. Restart Flask: `python run.py`
3. Database will recreate with proper schema

```
bash
rm instance/lifeOS.db
python run.py
```

---

### 12. Page Shows Blank/White Screen

**Symptom**: Just white screen, no form

**Solutions**:
1. Check browser console: F12 → Console
2. Check terminal for errors
3. Refresh page: F5 or Ctrl+F5
4. Restart Flask server
5. Check if Flask is actually running

**Check Flask running**:
```
bash
# Terminal should show:
# Running on http://127.0.0.1:5000
# Running on http://100.127.255.253:5000
```

---

### 13. "TemplateNotFoundError"

**Symptom**: Template file not found error

**Solutions**:
1. Check file exists: `app/templates/auth/signup.html`
2. Check path is correct in Python
3. Check file name spelling (case-sensitive on Linux)
4. Restart Flask

```
bash
# Files should be at:
# app/templates/auth/signup.html
# app/templates/auth/login.html
```

---

### 14. Redirect Not Working

**Symptom**: After login, stays on login page instead of going to dashboard

**Solutions**:
1. Check Flask-Login is installed: `pip list | find Flask-Login`
2. Check current_user.is_authenticated works
3. Check dashboard route exists
4. Clear cookies and try again
5. Restart Flask

**Test it**:
```
bash
# Visit: http://localhost:5000/
# If shows login, not authenticated
# After login, should show dashboard
```

---

### 15. Session Not Persisting

**Symptom**: Logged in but session expires immediately

**Solutions**:
1. Check "Remember me" checkbox during login
2. Cookies must be enabled in browser
3. Check SESSION_COOKIE_HTTPONLY in config
4. Clear old cookies and re-login
5. Restart Flask

**Browser cookies**:
1. Open DevTools: F12
2. Go to Application → Cookies
3. Should see Flask session cookie
4. Verify it has expiration date (7 days)

---

### 16. Mobile View Not Working

**Symptom**: Mobile phone shows wrong layout

**Solutions**:
1. Verify viewport meta tag exists in base.html (it should have: `<meta name="viewport" content="width=device-width, initial-scale=1.0">`)
2. Bootstrap is already included and responsive
3. Test with DevTools mobile view: F12 → Responsive Design Mode
4. Clear browser cache: `Ctrl+F5`
5. Restart Flask server

**Note**: The app already has proper mobile support with Bootstrap 5.3 and correct viewport settings.

---

## 🆘 Feature-Specific Issues

### 17. AI Assistant Not Responding

**Symptom**: Chat with AI feature shows no response or errors

**Solutions**:
1. Check browser console for JavaScript errors
2. Verify the AI route exists: `app/routes/ai.py`
3. Check Flask terminal for Python errors
4. Restart Flask server

**Files to check**:
- app/routes/ai.py
- app/templates/ai/assistant.html

---

### 18. SRS (Spaced Repetition) Not Working

**Symptom**: Cannot create or study flashcards

**Solutions**:
1. Check database has srs_cards table
2. Delete database and restart if needed
3. Verify SRS routes exist: `app/routes/srs.py`
4. Check browser console for errors
5. Try creating a new card

**Files to check**:
- app/models/srs.py
- app/routes/srs.py
- app/templates/srs/

---

### 19. Soundscape/Focus Music Not Playing

**Symptom**: Ambient sounds don't play or timer doesn't sync

**Solutions**:
1. Check browser supports audio playback
2. Verify soundscape files exist
3. Check browser console for errors
4. Try different browser
5. Restart Flask server

**Files to check**:
- app/routes/soundscape.py
- app/templates/soundscape/

---

### 20. Knowledge Base Upload Fails

**Symptom**: Cannot upload PDF, DOCX, or text files

**Solutions**:
1. Check file size (max 50MB)
2. Verify file type is allowed: pdf, txt, docx, md
3. Check uploads folder exists
4. Check terminal for processing errors
5. Delete database and restart if model issue

**Allowed extensions**:
- .pdf
- .txt
- .docx
- .md

---

### 21. Study Plans Not Saving

**Symptom**: Created study plan disappears after refresh

**Solutions**:
1. Check database has study_plans table
2. Verify user is logged in
3. Check database is not locked
4. Delete database and restart if needed

**Files to check**:
- app/models/study_plan.py
- app/routes/study.py

---

### 22. Analytics Dashboard Shows No Data

**Symptom**: Charts are empty or show errors

**Solutions**:
1. Check if data exists (tasks, focus sessions, etc.)
2. Verify analytics route works
3. Check browser console for chart errors
4. Restart Flask server

**Files to check**:
- app/routes/analytics.py
- app/templates/analytics/dashboard.html

---

### 23. Focus Timer Not Tracking

**Symptom**: Timer runs but sessions not saved

**Solutions**:
1. Verify user is logged in
2. Check database has focus_sessions table
3. Check browser console for errors
4. Try completing a full session

**Files to check**:
- app/models/focus_session.py
- app/routes/focus.py
- app/templates/focus/

---

### 24. Task Management Issues

**Symptom**: Cannot add, edit, or delete tasks

**Solutions**:
1. Verify user is logged in
2. Check database has tasks table
3. Check form is submitting via POST
4. Verify JavaScript is working
5. Check browser console for errors

---

## 🆘 Advanced Debugging

### Check Flask Debug Info

```
bash
# In terminal where Flask is running:
# Should see all requests:
# 127.0.0.1 - - [23/Feb/2026 12:28:00] "GET /auth/signup HTTP/1.1" 200 -
# 127.0.0.1 - - [23/Feb/2026 12:28:01] "POST /auth/signup HTTP/1.1" 302 -

# Status codes:
# 200 = OK
# 302 = Redirect (expected after form submit)
# 400 = Bad request
# 404 = Not found
# 500 = Server error
```

### Check Browser Console

1. Press F12
2. Click "Console" tab
3. Look for red errors
4. Look for orange warnings
5. Copy error and search online

### Check Flask Server Output

```
bash
# Look for:
# [ERROR] ... = Red errors to fix
# [WARNING] ... = Yellow warnings
# INFO messages = Blue info (usually OK)
```

### Enable Debug Mode

```
python
# In config.py, set:
DEBUG = True  # More detailed error messages
```

### Check Database

```
bash
# Database file location
# On Windows: instance/lifeOS.db

# If corrupted, delete it:
# rm instance/lifeOS.db
# Flask will recreate on startup
```

---

## 📋 Quick Checklist Before Asking for Help

- [ ] Tried clearing browser cache: `Ctrl+F5`
- [ ] Tried restarting Flask: `Ctrl+C` then `python run.py`
- [ ] Checked browser console for errors: `F12`
- [ ] Checked Flask terminal for errors
- [ ] Verified all files exist
- [ ] Checked pip list for required packages
- [ ] Tried on different browser
- [ ] Verified form data is correct
- [ ] Tried incognito/private mode
- [ ] Deleted database and restarted

---

## 📞 Getting Help

If issue persists:

1. **Check Documentation**:
   - AUTH_FEATURES.md - Feature overview
   - AUTH_VISUAL_GUIDE.md - Design details
   - EMAIL_SETUP.md - Email configuration
   - README.md - General help

2. **Check Error Message**:
   - Copy exact error message
   - Search in this file
   - Search online with error

3. **Enable Logging**:
   - Set DEBUG = True in config
   - Run Flask again
   - Note all error messages

4. **Provide Info**:
   - Exact error message
   - What you were doing
   - Which page/button
   - Browser (Chrome, Firefox, etc)
   - Operating system

---

## 🎯 Most Common Issues

### "Dashboard shows blank"
→ Delete database in `instance/` folder and restart Flask

### "Signup doesn't work"
→ Clear browser cache with `Ctrl+F5`

### "Login shows wrong colors"
→ Reload page with `Ctrl+F5`

### "Email not sending"
→ This is OK, app works without email. See EMAIL_SETUP.md if you want emails.

### "Port already in use"
→ Use different port (5001) or close Flask windows

### "Something broke"
→ Delete `instance/lifeOS.db`, restart Flask, try again

---

## ✅ Testing Checklist

Before declaring issue fixed:

1. [ ] Signup page loads (green theme)
2. [ ] Signup form accepts input
3. [ ] Can create account
4. [ ] Auto-redirects to dashboard
5. [ ] Login page loads (blue theme)
6. [ ] Can login with email
7. [ ] Can login with username
8. [ ] Auto-redirects to dashboard
9. [ ] Mobile view works
10. [ ] All colors are correct
11. [ ] AI Assistant loads
12. [ ] SRS flashcards work
13. [ ] Soundscape plays
14. [ ] Knowledge Base uploads work
15. [ ] Focus timer tracks sessions

---

## 🚀 Going Live - Production Deployment

### Quick Deploy Options

#### Option 1: Direct Python (Quick Test)
```
bash
# Set production environment
set FLASK_ENV=production
python run.py
```

#### Option 2: Gunicorn (Recommended)
```
bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn (4 workers)
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

#### Option 3: Docker
```
bash
# Build and run
docker build -t neuroflow .
docker run -p 5000:5000 neuroflow
```

### Pre-Deployment Checklist

- [ ] Update SECRET_KEY in config.py
- [ ] Set FLASK_ENV=production
- [ ] Enable SESSION_COOKIE_SECURE=True (for HTTPS)
- [ ] Back up database
- [ ] Test all features in production mode

### Database Location (Production)
- SQLite: `instance/lifeOS.db`
- Backup: `cp instance/lifeOS.db backups/`

### Common Production Issues

| Error | Solution |
|-------|----------|
| Port 5000 in use | `taskkill /F /IM python.exe` then restart |
| Database locked | Delete `instance/lifeOS.db` and restart |
| Static files not loading | Check `app/static/` folder exists |
| Session expires immediately | Enable cookies, check SESSION_COOKIE_SECURE |

### Security Checklist

1. Change SECRET_KEY in config.py
2. Use HTTPS in production
3. Set SESSION_COOKIE_SECURE = True
4. Configure proper CORS if needed
5. Regular database backups

### Support
- Check DEPLOYMENT.md for full guide
- Check README.md for features
- Review application logs

---

**Last Updated**: February 23, 2026
**Version**: 1.2.0
**App Name**: NeuroFlow
