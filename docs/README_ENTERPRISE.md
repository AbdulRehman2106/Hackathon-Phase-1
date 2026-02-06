# 🚀 Enterprise Todo CLI - Complete Feature List

## Overview
A professional-grade command-line todo application with **15 advanced enterprise features** across 3 implementation phases.

---

## ✨ Features by Phase

### **PHASE 1: Core Productivity (5 Features)**

#### 1. 📊 **Analytics Dashboard**
- Track completion rates over time
- Productivity scoring system (0-100)
- Category and priority breakdowns
- Time tracking summaries
- **Usage**: Select option `2` from main menu

#### 2. 🔁 **Recurring Tasks**
- Daily, weekly, or monthly recurring patterns
- Auto-generation of task instances
- Tracks last recurrence date
- **Usage**: Enable when adding a task

#### 3. ⏱️ **Pomodoro Timer**
- Built-in 25-minute work timer
- 5-minute break timer
- Track time spent per task
- Quick custom timers
- **Usage**: Option `3` from main menu

#### 4. 🔔 **Smart Reminders**
- Startup reminder notifications
- Overdue task alerts (RED)
- Due today alerts (YELLOW)
- Due tomorrow alerts
- **Usage**: Auto-displays on startup

#### 5. 📦 **Backup & Restore**
- Auto-backup on changes
- Manual backup creation
- Keep last 10 backups
- One-click restore
- **Usage**: Option `7` from main menu

---

### **PHASE 2: Power Features (5 Features)**

#### 6. 🔍 **Advanced Filtering**
- Multi-criteria filtering (priority + category + status + tags)
- Saved filter presets ("Urgent", "Today", "Work")
- Search across multiple fields
- **Usage**: Option `6` from main menu

#### 7. 🎨 **Custom Themes**
- 4 predefined themes: Dark, Light, Matrix, Ocean
- Custom color schemes
- Theme preview
- **Usage**: Settings > Change Theme

#### 8. 📝 **Task Notes & Attachments**
- Long-form notes per task
- File attachment references
- Notes editor
- **Usage**: Built into task model

#### 9. 🎯 **Task Dependencies**
- Link tasks together
- Block completion until dependencies met
- Dependency chain visualization
- **Usage**: Set during task creation/update

#### 10. 📧 **Email Integration**
- Send task reports via email
- HTML-formatted reports
- Email reminders for overdue tasks
- **Usage**: Requires `.env` configuration

---

### **PHASE 3: Enterprise Features (5 Features)**

#### 11. 👥 **Multi-User Support**
- Create multiple user profiles
- Switch between users
- Separate task lists per user
- User management menu
- **Usage**: Option `5` from main menu

#### 12. 🗂️ **Project Management**
- Group tasks by project
- Project-level tracking
- Create/delete projects
- **Usage**: Option `4` from main menu

#### 13. 🔐 **Password Protection**
- Master password lock
- Bcrypt password hashing
- 3-attempt lockout
- **Usage**: Settings > Set Password

#### 14. ☁️ **Cloud Sync (Basic)**
- File-based synchronization
- Push/pull to shared folder
- Sync status monitoring
- **Usage**: Configure in settings

#### 15. 📱 **REST API**
- FastAPI-powered API server
- Full CRUD operations
- JSON responses
- **Usage**: Run `uvicorn src.api.server:app --reload`

---

## 🚀 Quick Start

### Installation
```bash
# Install dependencies
uv sync

# Or using pip
pip install rich bcrypt python-dotenv apscheduler plyer fastapi uvicorn
```

### Run the App
```bash
# Enterprise version (all features)
uv run python src/main_enterprise.py

# Legacy version (basic features)
uv run python src/main.py
```

### Optional: Email Setup
```bash
# Copy .env template
cp .env.example .env

# Edit .env and add your email credentials
nano .env
```

### Optional: API Server
```bash
# Start REST API on localhost:8000
uvicorn src.api.server:app --reload

# Test API
curl http://localhost:8000/tasks
```

---

## 📖 Usage Guide

### Main Menu Options
```
1. Tasks      - CRUD operations for tasks
2. Analytics  - Productivity dashboard
3. Timer      - Pomodoro & quick timers
4. Projects   - Project management
5. Users      - Multi-user system
6. Search     - Advanced filtering
7. Backup     - Backup/restore operations
8. Settings   - Configuration & themes
Q. Quit       - Exit application
```

### Adding a Task (All Options)
1. Description (required)
2. Category (default: "General")
3. Priority (Low/Medium/High)
4. Due Date (YYYY-MM-DD format)
5. Recurring (daily/weekly/monthly)
6. Tags (comma-separated)

### Keyboard Shortcuts
- `Ctrl+C` - Stop timer early
- Enter key - Confirm selections

---

## 🗂️ File Structure

```
Phase_1/
├── src/
│   ├── models/          # Data models (Task, User, Project)
│   ├── managers/        # Business logic (Todo, Analytics, Backup, User, Project)
│   ├── services/        # Feature services (Email, Timer, Recurring, Search, Sync)
│   ├── ui/              # (Reserved for future UI modules)
│   ├── api/             # REST API server
│   ├── config/          # Settings & themes
│   ├── utils/           # Auth & utilities
│   ├── main_enterprise.py  # Enterprise app (15 features)
│   └── main.py          # Legacy app (10 features)
├── data/
│   ├── tasks.json       # Task storage
│   ├── users.json       # User profiles
│   ├── projects.json    # Project data
│   └── backups/         # Auto-backups
├── config/
│   ├── app_config.json  # App settings
│   └── .auth            # Password hash (if enabled)
└── .env                 # Email/API credentials (optional)
```

---

## 🎨 Themes

### Dark (Default)
- Primary: Bright Cyan
- Success: Bright Green
- Warning: Bright Yellow
- Error: Bright Red

### Light
- Primary: Blue
- Success: Green
- Warning: Yellow

### Matrix
- Primary: Bright Green
- Success: Bright White
- All text: Green tones

### Ocean
- Primary: Bright Cyan
- Success: Bright Blue
- Info: Blue

---

## 📊 Analytics Metrics

- **Productivity Score**: 0-100 based on:
  - Completion rate (40%)
  - Recent activity (30%)
  - On-time completion (30%)

- **Time Tracking**: Total hours, average per task

- **Category Breakdown**: Completion percentage by category

---

## 🔒 Security Features

- **Password Protection**: Bcrypt-hashed master password
- **Auto-Backup**: Protects against data loss
- **User Isolation**: Separate task lists per user
- **No Cloud Credentials**: Email/API keys in `.env` only

---

## 🌐 API Endpoints

```
GET    /               - API info
GET    /tasks          - List all tasks
GET    /tasks/{id}     - Get specific task
POST   /tasks          - Create task
PUT    /tasks/{id}     - Update task
DELETE /tasks/{id}     - Delete task
GET    /stats          - Task statistics
```

---

## ⚙️ Configuration

### Settings (config/app_config.json)
```json
{
  "theme": "dark",
  "notifications_enabled": true,
  "auto_backup": true,
  "backup_count": 10,
  "pomodoro_work_mins": 25,
  "pomodoro_break_mins": 5,
  "current_user": null,
  "multi_user_enabled": false,
  "password_protected": false
}
```

---

## 🐛 Troubleshooting

### Email not working?
- Check `.env` file exists and has correct SMTP settings
- For Gmail: Use "App Password" not regular password
- Enable "Less secure app access" if needed

### Backup fails?
- Ensure `data/backups/` directory exists
- Check disk space
- Verify file permissions

### API won't start?
- Check port 8000 is not in use
- Install FastAPI: `pip install fastapi uvicorn`
- Run from project root directory

---

## 📝 Development

### Adding New Features
1. Create service/manager in appropriate folder
2. Update `main_enterprise.py` to import
3. Add menu option in appropriate submenu
4. Update this README

### Testing
```bash
# Run app
python src/main_enterprise.py

# Test API
uvicorn src.api.server:app --reload
curl http://localhost:8000/stats
```

---

## 📜 License
MIT License - Feel free to use and modify

## 🤝 Contributing
This is a demonstration project showcasing enterprise CLI development patterns.

---

**Built with**: Python 3.13+, Rich, Bcrypt, FastAPI, APScheduler
**Total Features**: 15 advanced enterprise capabilities
**Lines of Code**: ~3500+ across 30+ files
