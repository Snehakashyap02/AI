# Undo Login & Make Website Fully Workable - Progress Tracker

## Plan Status: ✅ Approved by User

### Step 1: Create this TODO.md [COMPLETED]

### Step 2: Edit app/__init__.py - Disable auth & mock current_user [✅ COMPLETED]
- Comment login_manager.login_view
- Add AnonymousUserMixin class
- Monkey-patch current_user proxy to always return guest

### Step 3: Ensure Demo User (ID=1) [✅ COMPLETED]
- Create if not exists

### Step 4: Edit app/routes/main.py [PENDING]
- Remove @login_required from dashboard
- Replace current_user.id with 1 in queries

### Step 5: Edit app/templates/base.html [PENDING]
- Always show navbar
- Conditional profile/logout

### Step 6: Edit app/templates/dashboard.html [PENDING]
- Handle demo data gracefully

### Step 7: Create create_demo_data.py [✅ COMPLETED]
- Seed tasks, notes, etc. for user_id=1

### Step 8: Edit other routes (task.py, focus.py, etc.) [PENDING]
- Remove @login_required
- Use demo user_id=1

### Step 9: Test & Complete [PENDING]
- Run app
- Verify /dashboard shows demo data
- All features accessible

**Next Action**: Run `python create_demo_data.py` then `python run.py` and test /dashboard. Note: No need to remove decorators as bypassed. Mark Step 9 ✅ when tested.

