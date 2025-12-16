# TimeGenie Technical Documentation

Technical architecture, API reference, and developer guide for TimeGenie.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Technology Stack](#technology-stack)
3. [Database Schema](#database-schema)
4. [Backend Components](#backend-components)
5. [REST API Reference](#rest-api-reference)
6. [Frontend Architecture](#frontend-architecture)
7. [Development Guide](#development-guide)
8. [Deployment](#deployment)

---

## Architecture Overview

TimeGenie follows a **three-tier architecture**:

```
┌─────────────────────────────────────────────────┐
│                 Presentation Layer              │
│  ┌──────────────┐         ┌─────────────────┐  │
│  │  CLI (Click) │         │  Web Dashboard  │  │
│  │              │         │  (HTML/JS/D3)   │  │
│  └──────────────┘         └─────────────────┘  │
└─────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────┐
│              Application Layer                  │
│  ┌──────────────────────────────────────────┐  │
│  │         Flask REST API                   │  │
│  │  (Endpoints for tasks, goals, stats)     │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────┐
│                 Data Layer                      │
│  ┌──────────────────────────────────────────┐  │
│  │         SQLite Database                  │  │
│  │  (Tasks, Goals, with indexes)            │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

### Design Principles

- **Local-First**: All data stored locally, no external dependencies
- **CLI-First**: Quick task entry via terminal, dashboard for analysis
- **Separation of Concerns**: Clear boundaries between layers
- **RESTful API**: Stateless HTTP interface for frontend
- **Responsive Design**: Works on desktop and mobile browsers

---

## Technology Stack

### Backend
- **Python 3.10+**: Core language
- **Flask 3.0+**: Web framework for REST API
- **Click 8.0+**: CLI framework
- **SQLite 3**: Embedded database

### Frontend
- **Vanilla JavaScript**: No framework dependencies
- **D3.js v7**: Data visualization
- **HTML5/CSS3**: Responsive layout
- **Modern CSS Variables**: Theming system

### Development Tools
- **Python type hints**: Static type checking
- **Dataclasses**: Structured data models
- **Context managers**: Safe resource handling

---

## Database Schema

### ERD (Entity Relationship Diagram)

```
┌─────────────────────────┐       ┌─────────────────────────┐
│        tasks            │       │         goals           │
├─────────────────────────┤       ├─────────────────────────┤
│ id (PK)                 │       │ id (PK)                 │
│ date                    │       │ target_hours            │
│ description             │       │ period                  │
│ tag                     │       │ active                  │
│ hours                   │       │ created_at              │
│ work_type               │       └─────────────────────────┘
│ created_at              │
└─────────────────────────┘
```

### Tasks Table

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL,
    description TEXT NOT NULL,
    tag TEXT NOT NULL,
    hours REAL NOT NULL,
    work_type TEXT NOT NULL CHECK(work_type IN ('deep', 'shallow')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_date ON tasks(date);
CREATE INDEX idx_tasks_tag ON tasks(tag);
CREATE INDEX idx_tasks_work_type ON tasks(work_type);
```

**Columns:**
- `id`: Auto-incrementing primary key
- `date`: Task date (YYYY-MM-DD format)
- `description`: Task description text
- `tag`: Category/tag (user-defined)
- `hours`: Time spent (decimal hours, e.g., 2.5)
- `work_type`: Either 'deep' or 'shallow'
- `created_at`: Timestamp when entry was created

**Indexes:**
- `date`: For date-range queries
- `tag`: For tag aggregation
- `work_type`: For deep/shallow filtering

### Goals Table

```sql
CREATE TABLE goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_hours REAL NOT NULL,
    period TEXT NOT NULL CHECK(period IN ('week', 'month')),
    active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Columns:**
- `id`: Auto-incrementing primary key
- `target_hours`: Target deep work hours
- `period`: 'week' or 'month'
- `active`: Boolean flag (only one active goal at a time)
- `created_at`: Timestamp when goal was set

**Business Rules:**
- Only one active goal at a time
- Setting new goal deactivates previous ones
- Goals are never deleted (historical record)

---

## Backend Components

### 1. Data Models (`app/models.py`)

Python dataclasses representing domain entities:

```python
@dataclass
class Task:
    id: Optional[int] = None
    date: Optional[date] = None
    description: str = ""
    tag: str = ""
    hours: float = 0.0
    work_type: str = ""
    created_at: Optional[datetime] = None

@dataclass
class Goal:
    id: Optional[int] = None
    target_hours: float = 0.0
    period: str = ""
    active: bool = True
    created_at: Optional[datetime] = None

@dataclass
class TaskStats:
    total_hours: float
    deep_hours: float
    shallow_hours: float
    task_count: int

@dataclass
class WeeklyStats:
    week_start: date
    deep_hours: float
    shallow_hours: float
    total_hours: float
    goal_progress: Optional[float] = None

@dataclass
class MonthlyStats:
    month: date
    deep_hours: float
    shallow_hours: float
    total_hours: float
    goal_progress: Optional[float] = None

@dataclass
class YearlyStats:
    year: int
    monthly_totals: list
    total_deep: float
    total_shallow: float
    total_hours: float
```

### 2. Database Layer (`app/db.py`)

`TimeTrackerDB` class handles all database operations:

**Key Methods:**

| Method | Description |
|--------|-------------|
| `init_db()` | Create tables and indexes |
| `add_task(task)` | Insert new task, return ID |
| `get_tasks_by_date(date)` | Fetch tasks for specific date |
| `get_tasks_by_date_range(start, end)` | Fetch tasks in range |
| `get_today_stats()` | Calculate today's statistics |
| `get_weekly_stats(week_start)` | Calculate weekly stats |
| `get_monthly_stats(month_date)` | Calculate monthly stats |
| `get_yearly_stats(year)` | Calculate yearly stats |
| `set_goal(goal)` | Set new goal (deactivates others) |
| `get_active_goal()` | Fetch current active goal |
| `get_tasks_by_tag(start, end)` | Aggregate hours by tag |
| `count_tasks_by_date(date)` | Count tasks for specific date |
| `count_tasks_by_week(year, week)` | Count tasks for ISO week (Mon-Fri) |
| `count_all_tasks()` | Count all tasks in database |
| `delete_tasks_by_date(date)` | Delete tasks for specific date |
| `delete_tasks_by_week(year, week)` | Delete tasks for ISO week (Mon-Fri) |
| `delete_all_tasks()` | Delete all tasks from database |

**Example:**

```python
from app.db import TimeTrackerDB
from app.models import Task
from datetime import date

db = TimeTrackerDB()

# Add task
task = Task(
    description="Build feature X",
    tag="coding",
    hours=3.0,
    work_type="deep",
    date=date.today()
)
task_id = db.add_task(task)

# Get stats
stats = db.get_today_stats()
print(f"Deep work: {stats.deep_hours}h")

# Delete operations
count = db.count_tasks_by_date(date(2025, 12, 16))
if count > 0:
    deleted = db.delete_tasks_by_date(date(2025, 12, 16))
    print(f"Deleted {deleted} tasks")
```

### 3. CLI Interface (`main.py`)

Click-based command-line interface. Commands are defined as decorated functions.

**Command Structure:**

```python
@cli.command()
@click.option('--desc', help='Task description')
@click.option('--tag', help='Task tag')
@click.option('--hours', type=float, help='Hours spent')
@click.option('--type', 'work_type', type=click.Choice(['deep', 'shallow']))
@click.option('--date', 'date_str', help='Date (YYYY-MM-DD)')
def add(desc, tag, hours, work_type, date_str):
    """Add a new task"""
    # Implementation
```

### 4. REST API (`app/api.py`)

Flask application serving both API and static files.

**Initialization:**

```python
app = Flask(__name__)
db = TimeTrackerDB()
```

**Helper Functions:**

```python
def task_to_dict(task):
    """Convert Task object to JSON-serializable dict"""
    
def goal_to_dict(goal):
    """Convert Goal object to JSON-serializable dict"""
```

---

## REST API Reference

Base URL: `http://localhost:5000`

### Tasks Endpoints

#### GET /api/tasks

Get tasks with optional filtering.

**Query Parameters:**
- `date` (optional): Specific date (YYYY-MM-DD)
- `start_date` (optional): Range start
- `end_date` (optional): Range end

**Response:**
```json
[
  {
    "id": 1,
    "date": "2025-12-16",
    "description": "Built API endpoints",
    "tag": "coding",
    "hours": 2.5,
    "work_type": "deep",
    "created_at": "2025-12-16 14:30:00"
  }
]
```

**Example:**
```bash
curl http://localhost:5000/api/tasks?date=2025-12-16
curl http://localhost:5000/api/tasks?start_date=2025-12-01&end_date=2025-12-31
```

#### POST /api/tasks

Add a new task.

**Request Body:**
```json
{
  "description": "Code review",
  "tag": "coding",
  "hours": 1.5,
  "work_type": "deep",
  "date": "2025-12-16"
}
```

**Response:**
```json
{
  "id": 2,
  "message": "Task added successfully"
}
```

**Example:**
```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"description":"Test","tag":"coding","hours":2,"work_type":"deep"}'
```

### Goal Endpoints

#### GET /api/goal

Get current active goal.

**Response:**
```json
{
  "id": 1,
  "target_hours": 25.0,
  "period": "week",
  "active": true,
  "created_at": "2025-12-16 10:00:00"
}
```

If no active goal:
```json
null
```

#### POST /api/goal

Set a new goal.

**Request Body:**
```json
{
  "target_hours": 25,
  "period": "week"
}
```

**Response:**
```json
{
  "id": 2,
  "message": "Goal set successfully"
}
```

### Statistics Endpoints

#### GET /api/stats/today

Get today's statistics.

**Response:**
```json
{
  "date": "2025-12-16",
  "total_hours": 5.5,
  "deep_hours": 2.5,
  "shallow_hours": 3.0,
  "task_count": 3
}
```

#### GET /api/stats/weekly

Get current week's statistics.

**Response:**
```json
{
  "week_start": "2025-12-15",
  "week_end": "2025-12-21",
  "total_hours": 5.5,
  "deep_hours": 2.5,
  "shallow_hours": 3.0,
  "goal_progress": 10.0,
  "daily_breakdown": [
    {
      "date": "2025-12-15",
      "day_name": "Mon",
      "deep_hours": 0,
      "shallow_hours": 0,
      "total_hours": 0
    },
    {
      "date": "2025-12-16",
      "day_name": "Tue",
      "deep_hours": 2.5,
      "shallow_hours": 3.0,
      "total_hours": 5.5
    }
  ]
}
```

#### GET /api/stats/monthly

Get current month's statistics.

**Response:**
```json
{
  "month": "2025-12",
  "first_day": "2025-12-01",
  "last_day": "2025-12-31",
  "total_hours": 5.5,
  "deep_hours": 2.5,
  "shallow_hours": 3.0,
  "goal_progress": 2.5,
  "daily_breakdown": [ /* array of daily stats */ ]
}
```

#### GET /api/stats/yearly

Get current year's statistics.

**Response:**
```json
{
  "year": 2025,
  "total_hours": 5.5,
  "total_deep": 2.5,
  "total_shallow": 3.0,
  "monthly_totals": [
    {
      "month": 1,
      "total_hours": 0,
      "deep_hours": 0,
      "shallow_hours": 0
    }
  ]
}
```

#### GET /api/stats/tags

Get statistics by tag.

**Query Parameters:**
- `start_date` (optional): Range start (defaults to current month)
- `end_date` (optional): Range end

**Response:**
```json
{
  "start_date": "2025-12-01",
  "end_date": "2025-12-16",
  "tag_breakdown": {
    "coding": 2.5,
    "meetings": 1.0,
    "admin": 2.0
  }
}
```

### Static File Endpoints

#### GET /

Serves the main dashboard (`web/index.html`)

#### GET /<path:path>

Serves static assets from `web/` directory:
- `/css/style.css`
- `/js/app.js`
- `/js/charts.js`

---

## Frontend Architecture

### Application Class (`web/js/app.js`)

**TimeGenieApp** - Main application controller

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `init()` | Initialize app, load data, setup listeners |
| `loadAllData()` | Fetch all statistics from API |
| `updateSummaryCards()` | Update dashboard summary cards |
| `updateGoal()` | Update goal display and progress bar |
| `updateCharts()` | Render charts based on current view |
| `addTask()` | Submit new task via API |
| `setGoal()` | Submit new goal via API |
| `showAddTaskModal()` | Display add task modal |
| `showGoalModal()` | Display set goal modal |

**Event Handling:**

```javascript
// View selector change
document.getElementById('view-select').addEventListener('change', (e) => {
    this.currentView = e.target.value;
    this.updateCharts();
});

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    switch(e.key.toLowerCase()) {
        case 'a': this.showAddTaskModal(); break;
        case 'g': this.showGoalModal(); break;
        case '1': this.currentView = 'weekly'; break;
        // etc.
    }
});
```

### Charts Class (`web/js/charts.js`)

**TimeGenieCharts** - D3.js visualization controller

**Chart Rendering Methods:**

| Method | Chart Type | Description |
|--------|-----------|-------------|
| `renderWeeklyChart()` | Stacked Bar | 7-day deep/shallow breakdown |
| `renderMonthlyChart()` | Area Chart | 30-day trend |
| `renderYearlyChart()` | Stacked Bar | 12-month overview |
| `renderTagsChart()` | Bar Chart | Hours by tag |
| `renderTagDistribution()` | Pie Chart | Tag proportions |
| `renderTrendChart()` | Line Chart | Cumulative deep work |

**D3.js Pattern:**

```javascript
renderWeeklyChart(data) {
    // 1. Clear previous chart
    this.clearChart('main-chart');
    
    // 2. Get dimensions
    const dims = this.getChartDimensions('main-chart');
    
    // 3. Create SVG
    const svg = d3.select('#main-chart')
        .append('svg')
        .attr('width', dims.width + margins)
        .attr('height', dims.height + margins);
    
    // 4. Define scales
    const x = d3.scaleBand()...
    const y = d3.scaleLinear()...
    
    // 5. Add bars/lines/areas
    svg.selectAll('.bar')
        .data(processedData)
        .enter().append('rect')...
    
    // 6. Add axes
    svg.append('g').call(d3.axisBottom(x));
    svg.append('g').call(d3.axisLeft(y));
    
    // 7. Add interactivity (tooltips)
    .on('mouseover', showTooltip)
    .on('mouseout', hideTooltip);
}
```

### CSS Architecture (`web/css/style.css`)

**CSS Variables for Theming:**

```css
:root {
    --primary-color: #2563eb;
    --deep-color: #3b82f6;
    --shallow-color: #94a3b8;
    --background: #f8fafc;
    /* etc. */
}
```

**Responsive Breakpoints:**

```css
@media (max-width: 768px) { /* Tablet */ }
@media (max-width: 480px) { /* Mobile */ }
```

**Component Structure:**
- Cards (`.card`, `.summary-cards`)
- Charts (`.chart-container`, `.chart`)
- Modals (`.modal`, `.modal-content`)
- Forms (`.form-group`, `.form-actions`)

---

## Development Guide

### Setting Up Development Environment

```bash
# Clone repository
git clone <repo-url>
cd time-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Run in debug mode
python main.py start --debug
```

### Project Structure for Developers

```
time-tracker/
├── app/
│   ├── __init__.py         # Package marker
│   ├── models.py           # Dataclass models
│   ├── db.py              # Database layer
│   ├── cli.py             # CLI commands (not used in main.py)
│   └── api.py             # Flask API + routes
├── web/
│   ├── index.html          # SPA entry point
│   ├── css/
│   │   └── style.css      # All styles
│   └── js/
│       ├── app.js         # Application logic
│       └── charts.js      # D3.js charts
├── data/
│   └── timetracker.db     # SQLite DB (gitignored)
├── main.py                # CLI entry point
├── requirements.txt       # Python deps
└── test_imports.py        # Import test script
```

### Adding New Features

#### 1. Add New CLI Command

Edit `main.py`:

```python
@main.command()
@click.option('--flag', help='Description')
def newcommand(flag):
    """Command description"""
    # Implementation
```

#### 2. Add New API Endpoint

Edit `app/api.py`:

```python
@app.route('/api/new-endpoint', methods=['GET'])
def new_endpoint():
    """Endpoint description"""
    data = db.some_method()
    return jsonify(data)
```

#### 3. Add New Chart

Edit `web/js/charts.js`:

```javascript
renderNewChart(data) {
    this.clearChart('chart-id');
    // D3.js implementation
}
```

Call from `web/js/app.js`:

```javascript
window.timeGenieCharts.renderNewChart(data);
```

### Database Migrations

Currently no migration system. To modify schema:

1. **Backup data:**
   ```bash
   sqlite3 data/timetracker.db .dump > backup.sql
   ```

2. **Modify schema** in `app/db.py`

3. **Delete and recreate:**
   ```bash
   rm data/timetracker.db
   python main.py add  # Triggers init_db()
   ```

4. **Restore data** (if compatible):
   ```bash
   sqlite3 data/timetracker.db < backup.sql
   ```

### Testing

**Manual Testing:**

```bash
# Test CLI
python main.py add --desc "Test" --tag test --hours 1 --type deep
python main.py today
python main.py stats

# Test API
python main.py start --debug &
curl http://localhost:5000/api/stats/today
```

**Database Testing:**

```bash
sqlite3 data/timetracker.db
sqlite> SELECT * FROM tasks;
sqlite> SELECT * FROM goals;
```

### Debugging

**Flask Debug Mode:**

```python
python main.py start --debug
```

Enables:
- Auto-reload on code changes
- Detailed error pages
- Request logging

**Python Debugger:**

```python
import pdb; pdb.set_trace()
```

**Browser DevTools:**
- F12 → Console for JavaScript errors
- Network tab for API calls
- Elements tab for CSS debugging

---

## Deployment

### Production Checklist

- [ ] Set `debug=False` in Flask
- [ ] Use production WSGI server (Gunicorn, uWSGI)
- [ ] Set up reverse proxy (Nginx)
- [ ] Configure firewall
- [ ] Set up database backups
- [ ] Use environment variables for config
- [ ] Enable HTTPS

### Using Gunicorn

```bash
# Install
pip install gunicorn

# Run
gunicorn -w 4 -b 0.0.0.0:5000 'app.api:app'
```

### Using Nginx

```nginx
server {
    listen 80;
    server_name timetracker.example.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static {
        alias /path/to/time-tracker/web;
    }
}
```

### Systemd Service

Create `/etc/systemd/system/timetracker.service`:

```ini
[Unit]
Description=TimeGenie Time Tracker
After=network.target

[Service]
User=youruser
WorkingDirectory=/path/to/time-tracker
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python main.py start --port 5000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable timetracker
sudo systemctl start timetracker
```

### Docker Deployment (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "main.py", "start", "--port", "5000"]
```

Build and run:

```bash
docker build -t timetracker .
docker run -p 5000:5000 -v $(pwd)/data:/app/data timetracker
```

---

## Performance Considerations

### Database Optimization

- **Indexes**: Already created on `date`, `tag`, `work_type`
- **Query optimization**: Use date ranges instead of full table scans
- **Connection pooling**: Not needed for SQLite single-user

### Frontend Optimization

- **D3.js CDN**: Loaded from external CDN, cached by browser
- **Chart rendering**: Limited to visible data (last 30 days for monthly)
- **API calls**: Batched on page load, individual on updates

### Scalability Limits

Current architecture suitable for:
- **Single user**
- **~10,000 tasks** (years of daily logging)
- **Concurrent users**: 1 (SQLite limitation)

For multi-user, consider:
- PostgreSQL instead of SQLite
- User authentication
- Separate database per user
- Redis caching for stats

---

## Security Considerations

### Current Security Posture

- **Local-only**: No authentication needed (single-user)
- **No sensitive data**: Task descriptions only
- **File permissions**: Database stored with user permissions

### If Exposing Publicly

Add:
1. **Authentication**: Flask-Login or JWT tokens
2. **HTTPS**: Use SSL certificates (Let's Encrypt)
3. **CORS**: Configure allowed origins
4. **Rate limiting**: Prevent API abuse
5. **Input validation**: Already basic validation in place
6. **SQL injection**: Using parameterized queries (safe)

### Data Privacy

- All data stored locally
- No external API calls
- No telemetry or tracking
- Database can be encrypted at filesystem level

---

## Troubleshooting Guide

### Import Errors

**Symptom:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
```bash
pip install -r requirements.txt
```

### Database Locked

**Symptom:** `sqlite3.OperationalError: database is locked`

**Solution:**
```bash
# Close other connections
lsof data/timetracker.db

# Or restart
pkill -f "python main.py"
python main.py start
```

### Charts Not Rendering

**Symptom:** Blank chart area in dashboard

**Solution:**
1. Check browser console for errors (F12)
2. Verify D3.js loaded: Check Network tab
3. Check API responses: `/api/stats/weekly` should return data
4. Clear browser cache

### Port Already in Use

**Symptom:** `Address already in use: 5000`

**Solution:**
```bash
# Find process
lsof -i :5000

# Kill it
kill <PID>

# Or use different port
python main.py start --port 8080
```

---

**For user documentation, see [USER_GUIDE.md](USER_GUIDE.md).**
**For general information, see [README.md](README.md).**
