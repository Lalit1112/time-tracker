from flask import Flask, jsonify, request, render_template, send_from_directory
from datetime import date, datetime, timedelta
import json
import calendar
import os

# Fix import paths
try:
    from .models import Task, Goal
    from .db import TimeTrackerDB
except ImportError:
    from models import Task, Goal
    from db import TimeTrackerDB


# Initialize Flask app
app = Flask(__name__)
db = TimeTrackerDB()


def task_to_dict(task):
    """Convert Task object to dictionary"""
    return {
        "id": task.id,
        "date": task.date.isoformat() if task.date else None,
        "description": task.description,
        "tag": task.tag,
        "hours": task.hours,
        "work_type": task.work_type,
        "created_at": task.created_at if task.created_at else None,
    }


def goal_to_dict(goal):
    """Convert Goal object to dictionary"""
    if not goal:
        return None
    return {
        "id": goal.id,
        "target_hours": goal.target_hours,
        "period": goal.period,
        "active": goal.active,
        "created_at": goal.created_at if goal.created_at else None,
    }


# API Routes
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Get tasks with optional date filtering"""
    start_date_str = request.args.get("start_date")
    end_date_str = request.args.get("end_date")
    target_date_str = request.args.get("date")

    if target_date_str:
        # Get tasks for specific date
        try:
            target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
            tasks = db.get_tasks_by_date(target_date)
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400
    elif start_date_str and end_date_str:
        # Get tasks for date range
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            tasks = db.get_tasks_by_date_range(start_date, end_date)
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400
    else:
        # Default to today's tasks
        today = date.today()
        tasks = db.get_tasks_by_date(today)

    return jsonify([task_to_dict(task) for task in tasks])


@app.route("/api/tasks", methods=["POST"])
def add_task():
    """Add a new task"""
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Validate required fields
    required_fields = ["description", "tag", "hours", "work_type"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    # Validate work_type
    if data["work_type"] not in ["deep", "shallow"]:
        return jsonify({"error": 'work_type must be "deep" or "shallow"'}), 400

    # Parse date
    task_date = date.today()
    if "date" in data and data["date"]:
        try:
            task_date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    # Create task
    task = Task(
        description=data["description"],
        tag=data["tag"],
        hours=float(data["hours"]),
        work_type=data["work_type"],
        date=task_date,
    )

    # Save to database
    task_id = db.add_task(task)

    return jsonify({"id": task_id, "message": "Task added successfully"}), 201


@app.route("/api/goal", methods=["GET"])
def get_goal():
    """Get the current active goal"""
    goal = db.get_active_goal()
    return jsonify(goal_to_dict(goal))


@app.route("/api/goal", methods=["POST"])
def set_goal():
    """Set a new goal"""
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Validate required fields
    required_fields = ["target_hours", "period"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    # Validate period
    if data["period"] not in ["week", "month"]:
        return jsonify({"error": 'period must be "week" or "month"'}), 400

    # Create goal
    goal = Goal(
        target_hours=float(data["target_hours"]), period=data["period"], active=True
    )

    # Save to database
    goal_id = db.set_goal(goal)

    return jsonify({"id": goal_id, "message": "Goal set successfully"}), 201


@app.route("/api/stats/today", methods=["GET"])
def get_today_stats():
    """Get today's statistics"""
    today = date.today()
    stats = db.get_stats_by_date(today)

    return jsonify(
        {
            "date": today.isoformat(),
            "total_hours": stats.total_hours,
            "deep_hours": stats.deep_hours,
            "shallow_hours": stats.shallow_hours,
            "task_count": stats.task_count,
        }
    )


@app.route("/api/stats/weekly", methods=["GET"])
def get_weekly_stats():
    """Get weekly statistics"""
    # Get current week start (Monday)
    today = date.today()
    week_start = today
    while week_start.weekday() != 0:  # Monday = 0
        week_start = week_start - timedelta(days=1)

    week_stats = db.get_weekly_stats(week_start)

    # Get daily breakdown for the week
    week_end = week_start + timedelta(days=6)
    tasks = db.get_tasks_by_date_range(week_start, week_end)

    daily_breakdown = []
    for i in range(7):
        current_day = week_start + timedelta(days=i)
        day_tasks = [t for t in tasks if t.date == current_day]

        deep_hours = sum(t.hours for t in day_tasks if t.work_type == "deep")
        shallow_hours = sum(t.hours for t in day_tasks if t.work_type == "shallow")
        total_hours = deep_hours + shallow_hours

        daily_breakdown.append(
            {
                "date": current_day.isoformat(),
                "day_name": current_day.strftime("%a"),
                "deep_hours": deep_hours,
                "shallow_hours": shallow_hours,
                "total_hours": total_hours,
            }
        )

    return jsonify(
        {
            "week_start": week_start.isoformat(),
            "week_end": week_end.isoformat(),
            "total_hours": week_stats.total_hours,
            "deep_hours": week_stats.deep_hours,
            "shallow_hours": week_stats.shallow_hours,
            "goal_progress": week_stats.goal_progress,
            "daily_breakdown": daily_breakdown,
        }
    )


@app.route("/api/stats/monthly", methods=["GET"])
def get_monthly_stats():
    """Get monthly statistics"""
    today = date.today()
    month_stats = db.get_monthly_stats(today)

    # Get daily breakdown for the month
    year = today.year
    month = today.month
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])

    tasks = db.get_tasks_by_date_range(first_day, last_day)

    daily_breakdown = []
    current_day = first_day
    while current_day <= last_day:
        day_tasks = [t for t in tasks if t.date == current_day]

        deep_hours = sum(t.hours for t in day_tasks if t.work_type == "deep")
        shallow_hours = sum(t.hours for t in day_tasks if t.work_type == "shallow")
        total_hours = deep_hours + shallow_hours

        daily_breakdown.append(
            {
                "date": current_day.isoformat(),
                "deep_hours": deep_hours,
                "shallow_hours": shallow_hours,
                "total_hours": total_hours,
            }
        )

        current_day = current_day + timedelta(days=1)

    return jsonify(
        {
            "month": today.strftime("%Y-%m"),
            "first_day": first_day.isoformat(),
            "last_day": last_day.isoformat(),
            "total_hours": month_stats.total_hours,
            "deep_hours": month_stats.deep_hours,
            "shallow_hours": month_stats.shallow_hours,
            "goal_progress": month_stats.goal_progress,
            "daily_breakdown": daily_breakdown,
        }
    )


@app.route("/api/stats/yearly", methods=["GET"])
def get_yearly_stats():
    """Get yearly statistics"""
    today = date.today()
    year = today.year
    year_stats = db.get_yearly_stats(year)

    return jsonify(
        {
            "year": year,
            "total_hours": year_stats.total_hours,
            "total_deep": year_stats.total_deep,
            "total_shallow": year_stats.total_shallow,
            "monthly_totals": year_stats.monthly_totals,
        }
    )


@app.route("/api/stats/tags", methods=["GET"])
def get_tag_stats():
    """Get statistics by tag"""
    start_date_str = request.args.get("start_date")
    end_date_str = request.args.get("end_date")

    # Default to this month
    if not start_date_str or not end_date_str:
        today = date.today()
        start_date = date(today.year, today.month, 1)
        end_date = date(
            today.year, today.month, calendar.monthrange(today.year, today.month)[1]
        )
    else:
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    tag_stats = db.get_tasks_by_tag(start_date, end_date)

    return jsonify(
        {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "tag_breakdown": tag_stats,
        }
    )


# Static file serving
@app.route("/")
def index():
    """Serve the main dashboard"""
    return send_from_directory("../web", "index.html")


@app.route("/<path:path>")
def serve_static(path):
    """Serve static files"""
    return send_from_directory("../web", path)


if __name__ == "__main__":
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)

    # Run the Flask app
    app.run(debug=True, host="0.0.0.0", port=5000)
