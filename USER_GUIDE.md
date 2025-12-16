# TimeGenie User Guide

Comprehensive guide to using TimeGenie for tracking and optimizing your deep work.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Understanding Deep vs Shallow Work](#understanding-deep-vs-shallow-work)
3. [CLI Usage](#cli-usage)
4. [Web Dashboard](#web-dashboard)
5. [Workflows & Best Practices](#workflows--best-practices)
6. [Advanced Features](#advanced-features)
7. [FAQ](#faq)

---

## Getting Started

### Installation

1. **Install Python** (3.10 or higher)
   ```bash
   python --version  # Verify version
   ```

2. **Install dependencies**
   ```bash
   cd time-tracker
   pip install -r requirements.txt
   ```

3. **Verify installation**
   ```bash
   python main.py --help
   ```

### First Time Setup

The database is automatically created when you add your first task. No manual setup required!

```bash
# Add your first task
python main.py add

# Set your first goal
python main.py goal --hours 20 --period week

# Check your stats
python main.py stats
```

---

## Understanding Deep vs Shallow Work

### Deep Work
Focused, cognitively demanding activities that create new value and improve skills.

**Examples:**
- Writing code or algorithms
- Writing articles or documentation
- Strategic planning
- Learning new technologies
- Problem-solving and debugging
- Design and architecture work
- Research and analysis

**Characteristics:**
- Requires full concentration
- Difficult to replace with automation
- Creates significant value
- Improves your skills
- Minimal interruptions needed

### Shallow Work
Administrative or logistical tasks that don't require deep concentration.

**Examples:**
- Email and Slack messages
- Routine meetings
- Scheduling and calendar management
- File organization
- Status updates
- Data entry
- Quick reviews

**Characteristics:**
- Can be done while distracted
- Easy to replicate
- Doesn't create much new value
- Doesn't improve core skills
- Often necessary but not strategic

### Why Track Both?

1. **Identify time drains**: See how much time goes to shallow work
2. **Optimize schedule**: Block more time for deep work
3. **Set boundaries**: Batch shallow work into specific time blocks
4. **Measure progress**: Track improvement in deep work hours
5. **Achieve goals**: Meet weekly/monthly deep work targets

---

## CLI Usage

### Adding Tasks

#### Interactive Mode (Recommended)

```bash
python main.py add
```

You'll be prompted for:
- **Description**: What did you work on?
- **Tag**: Category (coding, meetings, admin, etc.)
- **Hours**: Time spent (can use decimals like 2.5)
- **Work type**: deep or shallow
- **Date**: Defaults to today (press Enter)

**Example:**
```
Description: Built REST API endpoints
Tag: coding
Hours spent: 2.5
Work type (deep, shallow): deep
Date [2025-12-16]: 
✓ Task added!
```

#### Command Line Flags

For quick entry:

```bash
python main.py add --desc "Code review" --tag coding --hours 1.5 --type deep
python main.py add --desc "Team standup" --tag meetings --hours 0.5 --type shallow
python main.py add --desc "Email responses" --tag admin --hours 1 --type shallow
```

#### Backdating Tasks

Add tasks for previous dates:

```bash
python main.py add --desc "Yesterday's work" --tag coding --hours 3 --type deep --date 2025-12-15
```

### Viewing Tasks

#### Today's Tasks

```bash
python main.py today
```

**Output:**
```
📅 Tasks for 2025-12-16:
┌──────────────────────────────────────────────────┬──────────┬──────────┬────────┐
│ Description                                      │ Tag      │ Hours    │ Type   │
├──────────────────────────────────────────────────┼──────────┼──────────┼────────┤
│ Built REST API endpoints                         │ coding   │   2.5    │  deep  │
│ Team standup                                     │ meetings │   0.5    │ shallow │
└──────────────────────────────────────────────────┴──────────┴──────────┴────────┘

Total: 3.0h (Deep: 2.5h | Shallow: 0.5h)
```

### Viewing Statistics

```bash
python main.py stats
```

**Output:**
```
📊 TimeGenie Statistics
========================================
📅 Today: 5.5h total
   Deep: 2.5h | Shallow: 3.0h

📆 This week (2025-12-15 to 2025-12-21):
   Total: 5.5h
   Deep: 2.5h | Shallow: 3.0h

📅 This month (December 2025):
   Total: 5.5h
   Deep: 2.5h | Shallow: 3.0h

🎯 Current Goal: 25.0h deep work per week
   Progress: 10.0% (2.5h / 25.0h)
   ⚠️  22.5 hours to go this week!
```

### Setting Goals

#### Weekly Goal

```bash
python main.py goal --hours 25 --period week
```

Sets a target of 25 hours of deep work per week.

#### Monthly Goal

```bash
python main.py goal --hours 100 --period month
```

Sets a target of 100 hours of deep work per month.

**Note:** Only one goal can be active at a time. Setting a new goal replaces the previous one.

### Clearing Data

TimeGenie provides flexible options to delete task data when needed.

#### Clear Specific Date

```bash
timegenie clear --date 16122025
```

Deletes all tasks for December 16, 2025. Date format is **DDMMYYYY**.

**Example interaction:**
```
Found 4 tasks for 16-12-2025.
Are you sure you want to delete these tasks? (y/N): y
✓ Deleted 4 tasks.
```

#### Clear by Week Number

```bash
timegenie clear --week 52           # Current year
timegenie clear --week 52 --year 2024
```

Deletes all tasks for **Monday-Friday** of the specified ISO week number.

**Example:**
```
Found 12 tasks for Week 52 (2025-12-22 to 2025-12-26).
Are you sure you want to delete these tasks? (y/N): y
✓ Deleted 12 tasks.
```

**Important:** 
- Week numbers follow ISO 8601 standard (Week 1 = first week with Thursday)
- Only Mon-Fri are cleared (weekend tasks are preserved)
- Week numbers range from 1-53

#### Clear All Data

```bash
timegenie clear --all
```

**⚠️ WARNING:** This deletes ALL task data permanently!

**Example:**
```
⚠️  WARNING: This will delete ALL 156 tasks!
Are you sure you want to delete ALL data? (y/N): y
✓ Deleted 156 tasks.
```

#### Interactive Clear Mode

Access via the main menu:

```bash
timegenie  # Launch interactive mode
# Select option [6] Clear data
```

Provides a sub-menu:
```
Clear by:
  [1] Specific date (DDMMYYYY)
  [2] Week number
  [3] All data
  [4] Cancel
```

**Safety Features:**
- Always shows task count before deletion
- Requires explicit confirmation (`y`)
- Shows "No tasks found" if nothing to delete
- Can cancel at any prompt

---

## Web Dashboard

### Launching the Dashboard

```bash
python main.py start
```

The dashboard opens automatically at `http://localhost:5000`

**Custom port:**
```bash
python main.py start --port 8080
```

### Dashboard Overview

#### Summary Cards (Top Row)

1. **Today**: Current day's total hours and deep/shallow breakdown
2. **This Week**: Weekly totals (Monday-Sunday)
3. **This Month**: Monthly totals
4. **Current Goal**: Active goal with progress bar

#### Chart Views

Switch between views using the dropdown or keyboard shortcuts:

**1. Weekly View (Shortcut: `1`)**
- Stacked bar chart showing each day of the current week
- Blue bars = deep work
- Gray bars = shallow work
- Hover to see exact hours

**2. Monthly View (Shortcut: `2`)**
- Area chart showing last 30 days
- Smooth trend line for deep/shallow distribution
- Useful for spotting patterns

**3. Yearly View (Shortcut: `3`)**
- Monthly totals for entire year
- Stacked bars showing deep vs shallow per month
- Bird's eye view of annual productivity

**4. Tag View (Shortcut: `4`)**
- Bar chart of hours by category
- Adjustable date range
- See where time is being spent

#### Secondary Charts

**Tag Distribution (Pie Chart)**
- Top 8 tags by hours
- Current month by default
- Quick visual of time allocation

**Deep Work Trend (Line Chart)**
- Cumulative deep work hours over time
- Shows progression toward goals
- Motivational visual of growth

### Adding Tasks via Web

1. Click **"Add Task"** button (or press `A`)
2. Fill in the form:
   - Description
   - Tag
   - Hours (decimals allowed)
   - Work type (dropdown)
   - Date (defaults to today)
3. Click **"Add Task"**
4. Charts update automatically

### Setting Goals via Web

1. Click **"Set Goal"** button (or press `G`)
2. Enter:
   - Target hours
   - Period (week or month)
3. Click **"Set Goal"**
4. Progress bar updates immediately

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `A` | Open Add Task modal |
| `G` | Open Set Goal modal |
| `1` | Switch to Weekly view |
| `2` | Switch to Monthly view |
| `3` | Switch to Yearly view |
| `4` | Switch to Tag view |

---

## Workflows & Best Practices

### Daily Workflow

**End of Day Logging:**

```bash
# Log your tasks from the day
python main.py add --desc "Feature development" --tag coding --hours 4 --type deep
python main.py add --desc "Code reviews" --tag coding --hours 1.5 --type deep
python main.py add --desc "Standup + sprint planning" --tag meetings --hours 1 --type shallow
python main.py add --desc "Email and Slack" --tag admin --hours 0.5 --type shallow

# Check today's summary
python main.py today

# Check goal progress
python main.py stats
```

### Weekly Workflow

**Monday Morning:**
```bash
# Set/review weekly goal
python main.py goal --hours 25 --period week

# Launch dashboard to review last week
python main.py start
```

**Friday Evening:**
```bash
# Review weekly stats
python main.py stats

# Analyze in dashboard
python main.py start
# Switch to weekly view to see daily breakdown
```

### Monthly Review

Use the web dashboard for deep analysis:

1. **Launch dashboard**: `python main.py start`
2. **Switch to Monthly view** (press `2`)
3. **Check Tag Distribution** to see time allocation
4. **Review Yearly view** (press `3`) for long-term trends
5. **Adjust next month's goal** based on progress

### Tagging Strategy

**Recommended Tags:**
- `coding` - Software development
- `meetings` - All meetings
- `admin` - Administrative tasks
- `learning` - Courses, reading, research
- `planning` - Strategic planning, design
- `reviews` - Code/document reviews
- `debugging` - Bug fixes, troubleshooting
- `writing` - Documentation, articles

**Tips:**
- Use consistent tags across days/weeks
- Limit to 5-10 tags for clarity
- Create tags that match your role
- Be specific enough to be useful

### Deep Work Strategies

**Increasing Deep Work Hours:**

1. **Time blocking**: Schedule 2-4 hour deep work blocks
2. **Batch shallow work**: Group admin tasks together
3. **Limit meetings**: Use async communication when possible
4. **Track distractions**: Log interrupted time as shallow
5. **Celebrate progress**: Watch deep work hours grow

**Realistic Goals:**

- **Beginner**: 15-20 hours/week deep work
- **Intermediate**: 20-25 hours/week
- **Advanced**: 25-30 hours/week
- **Maximum**: ~32 hours/week (4h/day × 5 days + weekend)

---

## Advanced Features

### Backdating Multiple Tasks

Use a script to bulk add tasks:

```bash
#!/bin/bash
# Add last week's tasks

python main.py add --desc "Feature A" --tag coding --hours 3 --type deep --date 2025-12-09
python main.py add --desc "Feature B" --tag coding --hours 2 --type deep --date 2025-12-10
python main.py add --desc "Bug fixes" --tag debugging --hours 2 --type deep --date 2025-12-11
```

### Analyzing Patterns

**Questions to ask:**
1. Which days am I most productive?
2. How much time do meetings consume?
3. Is my shallow work increasing over time?
4. Which tags consume most time?
5. Am I hitting my deep work goals?

**Using the dashboard:**
- Weekly view → Daily patterns
- Monthly view → Long-term trends
- Tag view → Time allocation
- Yearly view → Seasonal variations

### Goal Progression

**Start conservative, increase gradually:**

```bash
# Week 1: Establish baseline
python main.py goal --hours 15 --period week

# Week 5: Increase by 25%
python main.py goal --hours 20 --period week

# Week 9: Push to target
python main.py goal --hours 25 --period week
```

### Data Export

Your data is stored in `data/timetracker.db`. You can query it directly:

```bash
sqlite3 data/timetracker.db "SELECT * FROM tasks WHERE date >= '2025-12-01';"
```

Or use DB Browser for SQLite for visual exploration.

---

## FAQ

### How do I decide if work is deep or shallow?

Ask yourself:
- **Deep**: Could I do this while watching TV? No → Deep
- **Shallow**: Would an entry-level person struggle with this? No → Shallow
- **Deep**: Does this require creative thinking? Yes → Deep
- **Shallow**: Is this mostly communication/coordination? Yes → Shallow

**When in doubt**: If it requires sustained focus and you'd be frustrated by interruptions, it's deep work.

### Should I track breaks?

No. Only track actual work time. Don't log lunch, coffee breaks, or non-work activities.

### What if I multitask?

Log the time spent and categorize by the primary activity. If you're coding while in a meeting, that's shallow work (meetings).

### How precise should my hours be?

Round to 0.5 hour increments (30 minutes). Focus on patterns, not perfect precision.

### Can I edit or delete tasks?

Currently, tasks cannot be edited via CLI. You can:
1. Add a correcting entry
2. Manually edit the database (see TECHNICAL.md)
3. Delete the database and start fresh

### What's a realistic deep work goal?

Most knowledge workers can achieve:
- **20-25 hours/week** with normal job demands
- **15-20 hours/week** with heavy meetings
- **25-30 hours/week** with protected time

Start at 15-20 and increase gradually.

### How do I handle interrupted deep work?

If a 2-hour deep work session is interrupted multiple times, consider logging it as shallow. True deep work requires sustained focus.

### Should I track personal projects?

That's up to you! TimeGenie works for any time tracking needs. Just be consistent about what you're tracking.

### Can multiple people use the same installation?

The database is shared. For multi-user, each person should have their own installation or we'd need to add user accounts (future enhancement).

### How do I backup my data?

Simply copy `data/timetracker.db`:

```bash
cp data/timetracker.db data/timetracker_backup_$(date +%Y%m%d).db
```

Or set up automated backups:

```bash
# Add to cron
0 0 * * 0 cp ~/time-tracker/data/timetracker.db ~/backups/timetracker_$(date +\%Y\%m\%d).db
```

### Dashboard not loading?

**Troubleshooting steps:**
1. Check you're in project root: `pwd` should show `time-tracker`
2. Verify Flask is running: Look for "Running on http://0.0.0.0:5000"
3. Try different port: `python main.py start --port 8080`
4. Check browser console for errors (F12)
5. Ensure D3.js is loading (check Network tab)

---

**Happy tracking! Start optimizing your deep work today.** 🎯

For technical details, API documentation, and development guide, see [TECHNICAL.md](TECHNICAL.md).
