import sqlite3
import os
from datetime import date, datetime, timedelta
from typing import List, Optional, Dict
import calendar

# Fix import paths
try:
    from .models import Task, Goal, TaskStats, WeeklyStats, MonthlyStats, YearlyStats
except ImportError:
    from models import Task, Goal, TaskStats, WeeklyStats, MonthlyStats, YearlyStats


class TimeTrackerDB:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            # Get the directory where the current script is located
            script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.db_path = os.path.join(script_dir, "data", "timetracker.db")
        else:
            self.db_path = db_path

        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def init_db(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    description TEXT NOT NULL,
                    tag TEXT NOT NULL,
                    hours REAL NOT NULL,
                    work_type TEXT NOT NULL CHECK (work_type IN ('deep', 'shallow')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_hours REAL NOT NULL,
                    period TEXT NOT NULL CHECK (period IN ('week', 'month')),
                    active BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def add_task(self, task: Task) -> int:
        """Add a new task to the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks (date, description, tag, hours, work_type)
                VALUES (?, ?, ?, ?, ?)
                """,
                (task.date, task.description, task.tag, task.hours, task.work_type),
            )
            conn.commit()
            return cursor.lastrowid or 0 or 0

    def get_tasks_by_date(self, target_date: date) -> List[Task]:
        """Get all tasks for a specific date"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, date, description, tag, hours, work_type
                FROM tasks
                WHERE date = ?
                ORDER BY created_at
                """,
                (target_date,),
            )
            rows = cursor.fetchall()
            return [
                Task(
                    id=row[0],
                    date=datetime.strptime(row[1], "%Y-%m-%d").date(),
                    description=row[2],
                    tag=row[3],
                    hours=row[4],
                    work_type=row[5],
                )
                for row in rows
            ]

    def get_tasks_by_week(self, week_start: date) -> List[Task]:
        """Get all tasks for a week (week_start is Monday)"""
        week_end = week_start + timedelta(days=6)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, date, description, tag, hours, work_type
                FROM tasks
                WHERE date BETWEEN ? AND ?
                ORDER BY date, created_at
                """,
                (week_start, week_end),
            )
            rows = cursor.fetchall()
            return [
                Task(
                    id=row[0],
                    date=datetime.strptime(row[1], "%Y-%m-%d").date(),
                    description=row[2],
                    tag=row[3],
                    hours=row[4],
                    work_type=row[5],
                )
                for row in rows
            ]

    def get_tasks_by_month(self, year: int, month: int) -> List[Task]:
        """Get all tasks for a specific month"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, date, description, tag, hours, work_type
                FROM tasks
                WHERE strftime('%Y', date) = ? AND strftime('%m', date) = ?
                ORDER BY date, created_at
                """,
                (str(year), f"{month:02d}"),
            )
            rows = cursor.fetchall()
            return [
                Task(
                    id=row[0],
                    date=datetime.strptime(row[1], "%Y-%m-%d").date(),
                    description=row[2],
                    tag=row[3],
                    hours=row[4],
                    work_type=row[5],
                )
                for row in rows
            ]

    def get_today_stats(self) -> TaskStats:
        """Get today's task statistics"""
        today = date.today()
        tasks = self.get_tasks_by_date(today)

        deep_hours = sum(task.hours for task in tasks if task.work_type == "deep")
        shallow_hours = sum(task.hours for task in tasks if task.work_type == "shallow")
        total_hours = deep_hours + shallow_hours

        return TaskStats(
            deep_hours=deep_hours,
            shallow_hours=shallow_hours,
            total_hours=total_hours,
            task_count=len(tasks),
        )

    def get_weekly_stats(self, week_start: date) -> WeeklyStats:
        """Get weekly task statistics"""
        tasks = self.get_tasks_by_week(week_start)

        deep_hours = sum(task.hours for task in tasks if task.work_type == "deep")
        shallow_hours = sum(task.hours for task in tasks if task.work_type == "shallow")
        total_hours = deep_hours + shallow_hours

        # Calculate goal progress if there's an active weekly goal
        goal_progress = None
        active_goal = self.get_active_goal()
        if active_goal and active_goal.period == "week":
            goal_progress = (deep_hours / active_goal.target_hours) * 100

        return WeeklyStats(
            week_start=week_start,
            deep_hours=deep_hours,
            shallow_hours=shallow_hours,
            total_hours=total_hours,
            goal_progress=goal_progress,
        )

    def get_monthly_stats(self, target_date: date) -> MonthlyStats:
        """Get monthly task statistics"""
        tasks = self.get_tasks_by_month(target_date.year, target_date.month)

        deep_hours = sum(task.hours for task in tasks if task.work_type == "deep")
        shallow_hours = sum(task.hours for task in tasks if task.work_type == "shallow")
        total_hours = deep_hours + shallow_hours

        # Calculate goal progress if there's an active monthly goal
        goal_progress = None
        active_goal = self.get_active_goal()
        if active_goal and active_goal.period == "month":
            goal_progress = (deep_hours / active_goal.target_hours) * 100

        # Calculate weekly breakdown
        weeks_in_month = self._get_weeks_in_month(target_date.year, target_date.month)
        weekly_breakdown = []
        for week_start in weeks_in_month:
            week_tasks = [
                t
                for t in tasks
                if t.date is not None
                and week_start <= t.date
                and t.date < week_start + timedelta(days=7)
            ]
            week_deep = sum(t.hours for t in week_tasks if t.work_type == "deep")
            week_shallow = sum(t.hours for t in week_tasks if t.work_type == "shallow")
            weekly_breakdown.append(
                {
                    "week_start": week_start,
                    "deep_hours": week_deep,
                    "shallow_hours": week_shallow,
                    "total_hours": week_deep + week_shallow,
                }
            )

        # Calculate tag totals
        tag_totals = {}
        for task in tasks:
            tag_totals[task.tag] = tag_totals.get(task.tag, 0) + task.hours

        return MonthlyStats(
            month=target_date.month,
            year=target_date.year,
            deep_hours=deep_hours,
            shallow_hours=shallow_hours,
            total_hours=total_hours,
            weekly_breakdown=weekly_breakdown,
            tag_totals=tag_totals,
            goal_progress=goal_progress,
        )

    def get_yearly_stats(self, year: int) -> YearlyStats:
        """Get yearly task statistics"""
        monthly_totals = []
        deep_hours = 0
        shallow_hours = 0
        tag_totals = {}

        for month in range(1, 13):
            month_date = date(year, month, 1)
            month_stats = self.get_monthly_stats(month_date)
            monthly_totals.append(
                {
                    "month": month,
                    "deep_hours": month_stats.deep_hours,
                    "shallow_hours": month_stats.shallow_hours,
                    "total_hours": month_stats.total_hours,
                }
            )
            deep_hours += month_stats.deep_hours
            shallow_hours += month_stats.shallow_hours

        # Get overall tag totals for the year
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
        tag_totals = self.get_tasks_by_tag(start_date, end_date)

        total_hours = deep_hours + shallow_hours

        return YearlyStats(
            year=year,
            monthly_totals=monthly_totals,
            tag_totals=tag_totals,
            total_deep=deep_hours,
            total_shallow=shallow_hours,
            total_hours=total_hours,
        )

    def get_tasks_by_tag(self, start_date: date, end_date: date) -> Dict[str, float]:
        """Get hours aggregated by tag for date range"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                    SELECT tag, SUM(hours) as total_hours
                    FROM tasks
                    WHERE date BETWEEN ? AND ?
                    GROUP BY tag
                    ORDER BY total_hours DESC
                """,
                (start_date, end_date),
            )

            return {tag: float(hours) for tag, hours in cursor.fetchall()}

    def count_tasks_by_date(self, target_date: date) -> int:
        """Count tasks for a specific date"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE date = ?", (target_date,)
            )
            return cursor.fetchone()[0]

    def count_tasks_by_week(self, year: int, week: int) -> int:
        """Count tasks for Monday-Friday of a specific week"""
        monday = datetime.fromisocalendar(year, week, 1).date()
        friday = datetime.fromisocalendar(year, week, 5).date()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE date BETWEEN ? AND ?",
                (monday, friday),
            )
            return cursor.fetchone()[0]

    def count_all_tasks(self) -> int:
        """Count all tasks in database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM tasks")
            return cursor.fetchone()[0]

    def delete_tasks_by_date(self, target_date: date) -> int:
        """Delete tasks for a specific date, returns number deleted"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM tasks WHERE date = ?", (target_date,))
            conn.commit()
            return cursor.rowcount

    def delete_tasks_by_week(self, year: int, week: int) -> int:
        """Delete tasks for Monday-Friday of a specific week, returns number deleted"""
        monday = datetime.fromisocalendar(year, week, 1).date()
        friday = datetime.fromisocalendar(year, week, 5).date()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM tasks WHERE date BETWEEN ? AND ?", (monday, friday)
            )
            conn.commit()
            return cursor.rowcount

    def delete_all_tasks(self) -> int:
        """Delete all tasks, returns number deleted"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM tasks")
            conn.commit()
            return cursor.rowcount

    def set_goal(self, goal: Goal) -> int:
        """Set a new goal and deactivate previous goals"""
        with sqlite3.connect(self.db_path) as conn:
            # Deactivate all previous goals
            conn.execute("UPDATE goals SET active = 0")

            # Insert new goal
            cursor = conn.execute(
                """
                INSERT INTO goals (target_hours, period, active)
                VALUES (?, ?, ?)
                """,
                (goal.target_hours, goal.period, goal.active),
            )
            conn.commit()
            return cursor.lastrowid or 0

    def get_active_goal(self) -> Optional[Goal]:
        """Get the currently active goal"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT id, target_hours, period, active
                FROM goals
                WHERE active = 1
                ORDER BY created_at DESC
                LIMIT 1
                """
            )
            row = cursor.fetchone()
            if row:
                return Goal(
                    id=row[0],
                    target_hours=row[1],
                    period=row[2],
                    active=bool(row[3]),
                )
            return None

    def _get_weeks_in_month(self, year: int, month: int) -> List[date]:
        """Get list of week start dates for a given month"""
        weeks = []
        first_day = date(year, month, 1)

        # Find the first Monday of the month or start from the first day's week
        days_to_monday = first_day.weekday()  # Monday is 0
        week_start = first_day - timedelta(days=days_to_monday)

        # Keep adding weeks until we're past this month
        while week_start <= date(year, month, calendar.monthrange(year, month)[1]):
            weeks.append(week_start)
            week_start += timedelta(days=7)

        return weeks
