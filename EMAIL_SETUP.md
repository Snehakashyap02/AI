# Email Notifications Setup Guide

## Overview
Your AI LifeOS application now sends email notifications on signup and login! 🎉

---

## ✨ What's New

### Signup Page (GREEN Theme 🟢)
- **Color**: Bright neon green (#00ff88) with cyan accents
- **Features**:
  - Beautiful form with animated placeholders
  - Input validation with helpful tips
  - Welcome email sent on signup with account details
  - **Auto-redirect to dashboard** after successful signup
  - Features list showing what you get

### Login Page (BLUE Theme 🔵)
- **Color**: Bright cyan (#0099ff) with blue accents
- **Features**:
  - Accept **both email AND username** for login
  - Email notification on every login
  - 7-day "Remember me" option
  - Security tips in the alert box
  - Demo credentials hint

### Email Notifications
**Signup Email Includes:**
- 🎉 Welcome message
- 📧 Account email confirmation
- ✨ Features list
- ⏰ Registration timestamp
- 🚀 Call-to-action to explore features

**Login Email Includes:**
- 🔐 Login confirmation
- ⏰ Login timestamp
- 🌐 IP address of login
- ⚠️ Security warning if unauthorized
- 🚀 Productivity boost message

---

## 🔧 Configuration

### Option 1: Using Gmail (Recommended for Testing)

#### Step 1: Create a Gmail App Password
1. Go to https://myaccount.google.com/security
2. Enable 2-Factor Authentication (if not already done)
3. Go to "App Passwords"
4. Select "Mail" and "Windows Computer"
5. Generate password (you'll get a 16-character password)

#### Step 2: Set Environment Variables
Create a `.env` file in your project root:

```env
# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password-16-chars
MAIL_DEFAULT_SENDER=noreply@ailifeos.com
```

#### Step 3: Restart the Application
```bash
python run.py
```

---

### Option 2: Using Other Email Providers

#### Gmail
```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

#### Outlook/Hotmail
```env
MAIL_SERVER=smtp-mail.outlook.com
MAIL_PORT=587
MAIL_USERNAME=your-email@outlook.com
MAIL_PASSWORD=your-password
```

#### Yahoo
```env
MAIL_SERVER=smtp.mail.yahoo.com
MAIL_PORT=587
MAIL_USERNAME=your-email@yahoo.com
MAIL_PASSWORD=your-app-password
```

#### Custom SMTP Server
```env
MAIL_SERVER=your-smtp-server.com
MAIL_PORT=587
MAIL_USERNAME=your-username
MAIL_PASSWORD=your-password
```

---

### Option 3: Development Mode (No Real Emails)

If you want to test without sending actual emails, add this to `config.py`:

```python
# In DevelopmentConfig class
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False
    # Suppress email sending in development
    MAIL_SUPPRESS_SEND = True  # Emails won't be sent but logged
```

Check terminal output to see what would be sent.

---

## 📝 How to Set Up Environment Variables

### Windows (PowerShell)
```powershell
$env:MAIL_SERVER = "smtp.gmail.com"
$env:MAIL_PORT = "587"
$env:MAIL_USE_TLS = "True"
$env:MAIL_USERNAME = "your-email@gmail.com"
$env:MAIL_PASSWORD = "your-app-password"
$env:MAIL_DEFAULT_SENDER = "noreply@ailifeos.com"
```

### Windows (Command Prompt)
```cmd
set MAIL_SERVER=smtp.gmail.com
set MAIL_PORT=587
set MAIL_USE_TLS=True
set MAIL_USERNAME=your-email@gmail.com
set MAIL_PASSWORD=your-app-password
set MAIL_DEFAULT_SENDER=noreply@ailifeos.com
```

### macOS/Linux
```bash
export MAIL_SERVER="smtp.gmail.com"
export MAIL_PORT="587"
export MAIL_USE_TLS="True"
export MAIL_USERNAME="your-email@gmail.com"
export MAIL_PASSWORD="your-app-password"
export MAIL_DEFAULT_SENDER="noreply@ailifeos.com"
```

### Using .env File (Recommended)
Create `.env` file:
```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@ailifeos.com
```

Then load it with python-dotenv (already in requirements):
```python
from dotenv import load_dotenv
load_dotenv()
```

---

## 🔐 Security Tips

### Best Practices
1. **Never commit credentials** - Add `.env` to `.gitignore` ✅ (already done)
2. **Use app passwords** - Don't use your main password
3. **Enable 2FA** - Use two-factor authentication on your email
4. **Limit permissions** - Use app-specific passwords with limited scope
5. **Rotate passwords** - Change them periodically
6. **Use environment variables** - Don't hardcode in the app

### For Production
```python
# In ProductionConfig class
MAIL_USE_TLS = True  # Always use TLS
SESSION_COOKIE_SECURE = True  # Only send over HTTPS
```

---

## 🧪 Testing Email Functionality

### Method 1: Use the App
1. Go to http://localhost:5000/auth/signup
2. Create a test account with a real email
3. Check your email inbox (check spam folder too!)

### Method 2: Test Directly in Python
```python
from app import create_app, mail
from flask_mail import Message

app = create_app('development')
with app.app_context():
    msg = Message('Test Email', recipients=['your-email@gmail.com'])
    msg.body = 'This is a test email'
    mail.send(msg)
    print('Email sent successfully!')
```

### Method 3: Check Terminal Output
With `MAIL_SUPPRESS_SEND = True`:
- Emails won't be sent
- Check terminal for "Email message..." logs
- Useful for development without spam

---

## ❌ Troubleshooting

### "SMTPAuthenticationError"
**Problem**: Wrong email/password
**Solution**: 
- Double-check credentials
- For Gmail, use App Password, not regular password
- Make sure 2FA is enabled on Gmail

### "SMTPServerDisconnected"
**Problem**: Wrong MAIL_SERVER or PORT
**Solution**:
- Verify MAIL_SERVER spelling
- Check MAIL_PORT (usually 587 or 465)
- Test: `telnet smtp.gmail.com 587`

### "Connection timed out"
**Problem**: Firewall blocking SMTP
**Solution**:
- Check firewall settings
- Try different port (465 instead of 587)
- Contact your IT if on corporate network

### "No such module: flask_mail"
**Problem**: Flask-Mail not installed
**Solution**:
```bash
pip install Flask-Mail
pip install -r requirements.txt
```

### Emails not arriving
**Problem**: Emails sent but not received
**Solution**:
- Check spam/junk folder
- Check email logs in `config.py`
- Verify recipient email is correct
- Check MAIL_DEFAULT_SENDER format

---

## 📊 Email Features

### Customization
Edit email templates in `app/routes/auth.py`:

```python
# Signup email (lines ~35-70)
msg = Message(
    subject='Welcome to AI LifeOS!',  # Change subject
    recipients=[email],
    html=f"""<custom HTML here>"""  # Customize template
)

# Login email (lines ~100-135)
msg = Message(
    subject='Login Notification - AI LifeOS',
    recipients=[user.email],
    html=f"""<custom HTML here>"""
)
```

### Available Variables
- **Signup**: `name`, `email`, `datetime.now()`
- **Login**: `user.name`, `user.email`, `datetime.now()`, `request.remote_addr`

### Email Styling
Current emails use:
- Dark theme styling (#0a0e27 background)
- Cyan/neon green accents
- Responsive design
- Security warnings

---

## ✅ Verification Checklist

After setup, verify:

- [ ] Environment variables configured
- [ ] Flask-Mail installed (`pip list | grep Flask-Mail`)
- [ ] Server running without errors
- [ ] Signup page shows with green theme
- [ ] Login page shows with blue theme
- [ ] Can create new account
- [ ] Auto-redirect to dashboard after signup
- [ ] Can login with email OR username
- [ ] Receive signup email
- [ ] Receive login email
- [ ] Email contains account details
- [ ] Email contains security info

---

## 📚 Additional Resources

- [Flask-Mail Documentation](https://pythonhosted.org/Flask-Mail/)
- [Gmail App Passwords](https://support.google.com/accounts/answer/185833)
- [SMTP Ports Reference](https://en.wikipedia.org/wiki/Simple_Mail_Transfer_Protocol#Ports)
- [Python-dotenv Docs](https://python-dotenv.readthedocs.io/)

---

## 🎯 Summary

Your authentication system now includes:

✅ Beautiful signup page (GREEN) - auto-redirects to dashboard
✅ Beautiful login page (BLUE) - accepts email or username
✅ Signup confirmation email with welcome message
✅ Login notification email with security details
✅ Email configuration with multiple provider support
✅ Security best practices built-in
✅ Easy troubleshooting guide

**Your AI LifeOS app is now production-ready with professional email notifications!** 🚀

