# TimeGenie ⏰

Track your deep vs shallow work time with a powerful CLI and beautiful web dashboard.

## Overview

TimeGenie is a time tracking application designed to help you monitor and analyze how you spend your work hours. It distinguishes between **deep work** (focused, cognitively demanding tasks) and **shallow work** (administrative, low-value tasks), allowing you to optimize your productivity.

### Key Features

- **Interactive Mode**: Full menu-driven interface for easy navigation
- **CLI-First Design**: Quick task entry via terminal commands
- **Interactive Web Dashboard**: Beautiful D3.js visualizations
- **Deep vs Shallow Work Tracking**: Categorize your time effectively
- **Goal Setting & Progress Tracking**: Set weekly/monthly deep work targets
- **Local Data Storage**: Your data stays on your machine (SQLite)
- **Tag-Based Analysis**: Organize tasks by categories (coding, meetings, admin, etc.)
- **Multi-Timeframe Views**: Weekly, monthly, and yearly insights
- **Keyboard Shortcuts**: Navigate the web dashboard efficiently

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip (Python package installer)

### Installation

```bash
# Clone or download the project
cd time-tracker

# Install as a system command
pip install -e .
```

### Basic Usage

#### Interactive Mode (Recommended)
```bash
# Launch the interactive menu
timegenie
```

This will show a menu with all options:
```
══════════════════════════════════════════
        TimeGenie - Time Tracker
══════════════════════════════════════════

What would you like to do?

  [1] Add a task
  [2] View today's tasks
  [3] View statistics
  [4] Set a goal
  [5] Start web dashboard
  [6] Clear data
  [7] Exit
```

#### Direct Commands
```bash
# View today's tasks
timegenie today

# Check statistics and goal progress
timegenie stats

# Set a goal
timegenie goal --hours 25 --period week

# Clear task data
timegenie clear --date 16122025    # Clear specific date (DDMMYYYY)
timegenie clear --week 52           # Clear week 52 of current year
timegenie clear --week 52 --year 2024 # Clear week 52 of 2024
timegenie clear --all               # Clear all data

# Launch web dashboard
timegenie start
```

## CLI Commands

### Add Task

**Interactive mode:**
```bash
python main.py add
```

**With flags:**
```bash
python main.py add --desc "Built API endpoints" --tag coding --hours 2.5 --type deep
```

**Options:**
- `--desc`: Task description
- `--tag`: Category/tag (e.g., coding, meetings, admin)
- `--hours`: Time spent (decimal hours)
- `--type`: Work type (`deep` or `shallow`)
- `--date`: Date (YYYY-MM-DD format, defaults to today)

### View Today's Tasks

```bash
python main.py today
```

Shows a formatted table of all tasks logged today with totals.

### View Statistics

```bash
python main.py stats
```

Displays:
- Today's total hours (deep/shallow breakdown)
- This week's totals
- This month's totals
- Current goal progress with alerts

### Set Goal

```bash
python main.py goal --hours 25 --period week
```

**Options:**
- `--hours`: Target deep work hours
- `--period`: Goal period (`week` or `month`)

### Clear Data

```bash
timegenie clear --date 16122025           # Clear specific date (DDMMYYYY)
timegenie clear --week 52                  # Clear week 52 (current year)
timegenie clear --week 52 --year 2024     # Clear week 52 of 2024
timegenie clear --all                      # Clear all data
```

**Options:**
- `--date`: Date to clear in DDMMYYYY format (e.g., 16122025 for Dec 16, 2025)
- `--week`: Week number to clear (1-53, clears Monday-Friday)
- `--year`: Year for week number (defaults to current year)
- `--all`: Clear all task data

**Safety Features:**
- Always shows count of tasks to be deleted
- Requires confirmation before deletion
- Shows "No tasks found" if nothing to clear
- Week clearing follows ISO week numbers (Mon-Fri only)

### Start Web Dashboard

```bash
python main.py start
```

**Options:**
- `--port`: Port number (default: 5000)
- `--debug`: Run in debug mode

Opens dashboard at `http://localhost:5000`

## Web Dashboard Features

### Summary Cards
- Real-time stats for today, this week, and this month
- Deep vs shallow work breakdown
- Current goal progress with visual progress bar

### Interactive Charts
- **Weekly View**: Stacked bar chart of daily deep/shallow hours
- **Monthly View**: Area chart showing trend over 30 days
- **Yearly View**: Monthly totals in bar chart format
- **Tag Distribution**: Pie chart of time by category

### Actions
- Add tasks via web form
- Set/update goals
- View today's task list
- Switch between different chart views

### Keyboard Shortcuts
- `A` - Add task
- `G` - Set goal
- `1` - Weekly view
- `2` - Monthly view
- `3` - Yearly view
- `4` - Tag view

## Project Structure

```
time-tracker/
├── app/
│   ├── __init__.py
│   ├── models.py       # Data models (Task, Goal, Stats)
│   ├── db.py          # SQLite database layer
│   ├── cli.py         # Click CLI commands
│   └── api.py         # Flask REST API
├── web/
│   ├── index.html      # Dashboard HTML
│   ├── css/
│   │   └── style.css  # Responsive styling
│   └── js/
│       ├── app.js      # Frontend application logic
│       └── charts.js  # D3.js chart implementations
├── data/
│   └── timetracker.db # SQLite database (auto-created)
├── requirements.txt   # Python dependencies
├── main.py           # Entry point
├── README.md         # This file
├── USER_GUIDE.md     # Detailed user guide
└── TECHNICAL.md      # Technical documentation
```

## Data Storage

All data is stored locally in `data/timetracker.db` using SQLite. The database contains:
- **Tasks**: Date, description, tag, hours, work type, timestamps
- **Goals**: Target hours, period (week/month), active status

No external services or cloud storage required.

## Use Cases

### Daily Work Tracking
Log your tasks at the end of each day to track deep vs shallow work distribution.

```bash
python main.py add --desc "Code review" --tag coding --hours 1.5 --type deep
python main.py add --desc "Team standup" --tag meetings --hours 0.5 --type shallow
```

### Goal Achievement
Set weekly deep work goals and monitor your progress.

```bash
python main.py goal --hours 25 --period week
python main.py stats  # Check progress daily
```

### Productivity Analysis
Use the web dashboard to analyze patterns:
- Which days are most productive?
- How much time is spent in meetings vs coding?
- Are you meeting your deep work targets?

## Tips for Effective Use

1. **Log tasks daily**: Add tasks at end of day while they're fresh in memory
2. **Be consistent with tags**: Use standard tags (coding, meetings, admin, etc.)
3. **Distinguish deep vs shallow**: Deep work = focused, cognitively demanding; Shallow = administrative, low-value
4. **Set realistic goals**: Start with current baseline, gradually increase
5. **Review weekly**: Use charts to identify patterns and optimize schedule

## Troubleshooting

### Web dashboard not loading
- Ensure you're running from the project root directory
- Check that port 5000 is not in use: `lsof -i :5000`
- Try a different port: `python main.py start --port 8080`

### Database errors
- Ensure `data/` directory exists
- Check file permissions on `data/timetracker.db`
- The database is auto-created on first run

### Import errors
- Verify Python version: `python --version` (need 3.10+)
- Reinstall dependencies: `pip install -r requirements.txt`

## Documentation

- **[User Guide](USER_GUIDE.md)**: Detailed usage instructions and workflows
- **[Technical Documentation](TECHNICAL.md)**: Architecture, API reference, and development guide

## License

This project is provided as-is for personal use.

## Credits

Built with:
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Click](https://click.palletsprojects.com/) - CLI framework
- [D3.js](https://d3js.org/) - Data visualization
- [SQLite](https://www.sqlite.org/) - Database

---

**Start tracking your deep work today!** 🚀

```bash
python main.py add
python main.py goal --hours 25 --period week
python main.py start
```
