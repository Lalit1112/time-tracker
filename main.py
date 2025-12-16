#!/usr/bin/env python3
"""
TimeGenie - Track your deep vs shallow work time

Usage:
  python main.py <command> [options]

Commands:
  add      - Add a new task
  today    - Show today's tasks
  stats    - Show statistics and goal progress
  goal     - Set a new goal
  start    - Start the web dashboard
  clear     - Clear task data
"""

import click
from datetime import date, datetime, timedelta
import threading
import time
import webbrowser
import os
import sys
import calendar
import platform

# Add the current directory to Python path for imports
try:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    from app.models import Task, Goal
    from app.db import TimeTrackerDB
    from app.api import app
except ImportError:
    from app.models import Task, Goal
    from app.db import TimeTrackerDB
    from app.api import app

# Initialize database connection
db = TimeTrackerDB()


def _validate_date_format(date_str: str) -> bool:
    """Validate DDMMYYYY format"""
    if len(date_str) != 8 or not date_str.isdigit():
        return False

    try:
        day = int(date_str[:2])
        month = int(date_str[2:4])
        year_val = int(date_str[4:8])

        # Basic validation
        if month < 1 or month > 12:
            return False
        if day < 1 or day > 31:
            return False
        if year_val < 2000 or year_val > 2100:
            return False

        return True
    except ValueError:
        return False


def clear_screen():
    """Clear the terminal screen"""
    if platform.system() == "Windows":
        os.system("cls")
    else:
        os.system("clear")


def press_enter_to_continue():
    """Wait for user to press enter"""
    click.echo()
    click.prompt("Press Enter to continue", default="", show_default=False)


def display_menu():
    """Display the main menu"""
    clear_screen()
    click.echo("══════════════════════════════════════════")
    click.echo("        TimeGenie - Time Tracker")
    click.echo("════════════════════════════════════════")
    click.echo()
    click.echo("What would you like to do?")
    click.echo()
    click.echo("  [1] Add a task")
    click.echo("  [2] View today's tasks")
    click.echo("  [3] View statistics")
    click.echo("  [4] Set a goal")
    click.echo("  [5] Start web dashboard")
    click.echo("  [6] Clear data")
    click.echo("  [7] Exit")
    click.echo()


def interactive_add_task():
    """Interactive task addition with tag suggestions"""
    click.echo("\n--- Add a New Task ---")

    desc = click.prompt("Description")

    # Show tag suggestions
    tag = click.prompt(
        "Tag (suggestions: coding, meetings, admin, research, planning, review)"
    )

    hours = click.prompt("Hours spent", type=float)

    work_type = click.prompt(
        "Work type", type=click.Choice(["deep", "shallow"]), show_choices=True
    )

    date_str = click.prompt(
        "Date (YYYY-MM-DD, defaults to today)", default="", show_default=False
    )

    # Parse date
    task_date = date.today()
    if date_str:
        try:
            task_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            click.echo(f"❌ Invalid date format: {date_str}. Use YYYY-MM-DD")
            return

    # Validate hours
    if hours <= 0:
        click.echo("❌ Hours must be positive")
        return

    # Create and save task
    task = Task(
        description=desc, tag=tag, hours=hours, work_type=work_type, date=task_date
    )
    task_id = db.add_task(task)
    click.echo(f"✓ Task added! (ID: {task_id})")


def interactive_set_goal():
    """Interactive goal setting"""
    click.echo("\n--- Set a New Goal ---")

    hours = click.prompt("Target deep work hours", type=float)

    period = click.prompt(
        "Goal period", type=click.Choice(["week", "month"]), show_choices=True
    )

    # Validate hours
    if hours <= 0:
        click.echo("❌ Hours must be positive")
        return

    # Create and save goal
    goal_obj = Goal(target_hours=hours, period=period, active=True)
    goal_id = db.set_goal(goal_obj)

    click.echo(f"✓ Goal set: {hours:.1f} hours deep work per {period}")


def interactive_clear_data():
    """Interactive data clearing"""
    click.echo("\n--- Clear Data ---")

    while True:
        click.echo("\nClear by:")
        click.echo("  [1] Specific date (DDMMYYYY)")
        click.echo("  [2] Week number")
        click.echo("  [3] All data")
        click.echo("  [4] Cancel")

        try:
            choice = click.prompt("Select an option (1-4)", type=int)
        except click.Abort:
            # User pressed Ctrl+C
            return

        if choice == 1:
            # Clear by date
            date_str = click.prompt(
                "Enter date (DDMMYYYY)", default="", show_default=False
            )

            if not date_str:
                click.echo("Cancelled.")
                return

            if not _validate_date_format(date_str):
                click.echo("❌ Invalid date format. Use DDMMYYYY (e.g., 16122025)")
                continue

            try:
                day = int(date_str[:2])
                month = int(date_str[2:4])
                year_val = int(date_str[4:8])
                target_date = date(year_val, month, day)
            except ValueError:
                click.echo("❌ Invalid date. Use DDMMYYYY (e.g., 16122025)")
                continue

            count = db.count_tasks_by_date(target_date)
            if count == 0:
                click.echo(f"No tasks found for {target_date.strftime('%d-%m-%Y')}.")
                return

            click.echo(f"Found {count} tasks for {target_date.strftime('%d-%m-%Y')}.")

            if click.confirm(
                "Are you sure you want to delete these tasks?", default=False
            ):
                deleted = db.delete_tasks_by_date(target_date)
                click.echo(f"✓ Deleted {deleted} tasks.")
            else:
                click.echo("Cancelled.")
            return

        elif choice == 2:
            # Clear by week number
            try:
                week = click.prompt("Enter week number (1-53)", type=int)
                year_prompt = click.prompt(
                    "Enter year (default: current year)", default="", show_default=False
                )

                if year_prompt:
                    year_val = int(year_prompt)
                else:
                    year_val = date.today().year

                if week < 1 or week > 53:
                    click.echo("❌ Invalid week number. Use 1-53.")
                    continue

                try:
                    monday = datetime.fromisocalendar(year_val, week, 1).date()
                    friday = datetime.fromisocalendar(year_val, week, 5).date()
                except ValueError:
                    click.echo(f"❌ Invalid week {week} for year {year_val}.")
                    continue

                count = db.count_tasks_by_week(year_val, week)
                if count == 0:
                    click.echo(
                        f"No tasks found for Week {week} ({monday.strftime('%Y-%m-%d')} to {friday.strftime('%Y-%m-%d')})."
                    )
                    return

                click.echo(
                    f"Found {count} tasks for Week {week} ({monday.strftime('%Y-%m-%d')} to {friday.strftime('%Y-%m-%d')})."
                )

                if click.confirm(
                    "Are you sure you want to delete these tasks?", default=False
                ):
                    deleted = db.delete_tasks_by_week(year_val, week)
                    click.echo(f"✓ Deleted {deleted} tasks.")
                else:
                    click.echo("Cancelled.")
                return

            except (ValueError, click.Abort):
                click.echo("Invalid input. Cancelled.")
                return

        elif choice == 3:
            # Clear all data
            count = db.count_all_tasks()
            if count == 0:
                click.echo("No tasks found to clear.")
                return

            click.echo(f"⚠️  WARNING: This will delete ALL {count} tasks!")

            if click.confirm(
                "Are you sure you want to delete ALL data?", default=False
            ):
                deleted = db.delete_all_tasks()
                click.echo(f"✓ Deleted {deleted} tasks.")
            else:
                click.echo("Cancelled.")
            return

        elif choice == 4:
            # Cancel
            return

        else:
            click.echo(f"❌ Invalid choice: {choice}. Please select 1-4.")
            continue


def show_today_tasks():
    """Show today's tasks using existing logic"""
    click.echo("\n--- Today's Tasks ---")
    today_date = date.today()
    tasks = db.get_tasks_by_date(today_date)

    if not tasks:
        click.echo("No tasks for today.")
        return

    # Calculate totals
    stats = db.get_today_stats()

    # Display tasks
    click.echo(f"\n📅 Tasks for {today_date.strftime('%Y-%m-%d')}:")
    click.echo("┌" + "─" * 50 + "┬" + "─" * 10 + "┬" + "─" * 10 + "┬" + "─" * 8 + "┐")
    click.echo(
        "│"
        + " Description".ljust(50)
        + "│"
        + " Tag".ljust(10)
        + "│"
        + " Hours".ljust(10)
        + "│"
        + " Type".ljust(8)
        + "│"
    )
    click.echo("├" + "─" * 50 + "┼" + "─" * 10 + "┼" + "─" * 10 + "┼" + "─" * 8 + "┤")

    for task in tasks:
        # Truncate description if too long
        desc = (
            task.description[:47] + "..."
            if len(task.description) > 50
            else task.description
        )
        click.echo(
            f"│ {desc.ljust(47)} │ {task.tag.ljust(8)} │ {task.hours:^8.1f} │ {task.work_type:^6} │"
        )

    click.echo("└" + "─" * 50 + "┴" + "─" * 10 + "┴" + "─" * 10 + "┴" + "─" * 8 + "┘")

    click.echo(
        f"\nTotal: {stats.total_hours:.1f}h (Deep: {stats.deep_hours:.1f}h | Shallow: {stats.shallow_hours:.1f}h)"
    )


def show_stats():
    """Show statistics using existing logic"""
    click.echo("\n--- Statistics ---")
    today_date = date.today()

    # Get current week stats
    week_start = today_date
    while week_start.weekday() != 0:  # Monday = 0
        week_start = week_start - timedelta(days=1)

    week_stats = db.get_weekly_stats(week_start)
    month_stats = db.get_monthly_stats(today_date)
    goal = db.get_active_goal()

    click.echo("\n📊 TimeGenie Statistics")
    click.echo("=" * 40)

    # Today's stats
    today_stats = db.get_today_stats()
    click.echo(f"📅 Today: {today_stats.total_hours:.1f}h total")
    click.echo(
        f"   Deep: {today_stats.deep_hours:.1f}h | Shallow: {today_stats.shallow_hours:.1f}h"
    )

    # Weekly stats
    week_end = week_start + timedelta(days=6)
    click.echo(
        f"\n📆 This week ({week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}):"
    )
    click.echo(f"   Total: {week_stats.total_hours:.1f}h")
    click.echo(
        f"   Deep: {week_stats.deep_hours:.1f}h | Shallow: {week_stats.shallow_hours:.1f}h"
    )

    # Monthly stats
    click.echo(f"\n📅 This month ({today_date.strftime('%B %Y')}):")
    click.echo(f"   Total: {month_stats.total_hours:.1f}h")
    click.echo(
        f"   Deep: {month_stats.deep_hours:.1f}h | Shallow: {month_stats.shallow_hours:.1f}h"
    )

    # Goal tracking
    if goal:
        click.echo(
            f"\n🎯 Current Goal: {goal.target_hours:.1f}h deep work per {goal.period}"
        )

        if goal.period == "week":
            progress = week_stats.goal_progress
            if progress is not None:
                click.echo(
                    f"   Progress: {progress:.1f}% ({week_stats.deep_hours:.1f}h / {goal.target_hours:.1f}h)"
                )

                # Alert if falling behind
                if progress < 70:
                    remaining = goal.target_hours - week_stats.deep_hours
                    click.echo(f"   ⚠️  {remaining:.1f} hours to go this week!")
                elif progress >= 100:
                    click.echo("   🎉 Goal achieved this week!")

        elif goal.period == "month":
            progress = month_stats.goal_progress
            if progress is not None:
                click.echo(
                    f"   Progress: {progress:.1f}% ({month_stats.deep_hours:.1f}h / {goal.target_hours:.1f}h)"
                )

                # Alert if falling behind
                if progress < 50:
                    remaining = goal.target_hours - month_stats.deep_hours
                    click.echo(f"   ⚠️  {remaining:.1f} hours to go this month!")
                elif progress >= 100:
                    click.echo("   🎉 Goal achieved this month!")
    else:
        click.echo(
            "\n🎯 No goal set. Use 'timegenie goal --hours <hours> --period <week|month>' to set one."
        )


def interactive_menu():
    """Main interactive menu loop"""
    while True:
        display_menu()

        try:
            choice = click.prompt("Select an option (1-7)", type=int)
        except click.Abort:
            # User pressed Ctrl+C
            click.echo("\nGoodbye!")
            break

        if choice == 1:
            interactive_add_task()
            press_enter_to_continue()
        elif choice == 2:
            show_today_tasks()
            press_enter_to_continue()
        elif choice == 3:
            show_stats()
            press_enter_to_continue()
        elif choice == 4:
            interactive_set_goal()
            press_enter_to_continue()
        elif choice == 5:
            click.echo("\n--- Starting Web Dashboard ---")
            click.echo("The web dashboard will open in your browser.")
            click.echo("Press Ctrl+C in the terminal to stop the server.")
            click.echo()

            # Start the web server (this will block until Ctrl+C)
            start_server(port=5000, debug=False)
        elif choice == 6:
            interactive_clear_data()
            press_enter_to_continue()
        elif choice == 7:
            click.echo("\nGoodbye!")
            break
        else:
            click.echo(f"❌ Invalid choice: {choice}. Please select 1-7.")
            press_enter_to_continue()


@click.group(invoke_without_command=True)
@click.pass_context
def main(ctx):
    """TimeGenie - Track your deep vs shallow work time"""
    if ctx.invoked_subcommand is None:
        interactive_menu()


@main.command()
@click.option("--desc", help="Task description")
@click.option("--tag", help="Task tag (e.g., coding, meetings, admin)")
@click.option("--hours", type=float, help="Hours spent on task")
@click.option(
    "--type",
    "work_type",
    type=click.Choice(["deep", "shallow"]),
    help="Work type: deep or shallow",
)
@click.option(
    "--date", "date_str", help="Date for task (YYYY-MM-DD, defaults to today)"
)
def add(desc, tag, hours, work_type, date_str):
    """Add a new task (interactive if no options provided)"""

    # Interactive mode if any required fields are missing
    if not all([desc, tag, hours, work_type]):
        click.echo("Add a new task:")

        if not desc:
            desc = click.prompt("Description")

        if not tag:
            tag = click.prompt("Tag")

        if not hours:
            hours = click.prompt("Hours spent", type=float)

        if not work_type:
            work_type = click.prompt(
                "Work type", type=click.Choice(["deep", "shallow"])
            )

    # Parse date
    task_date = date.today()
    if date_str:
        try:
            task_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            click.echo(f"❌ Invalid date format: {date_str}. Use YYYY-MM-DD")
            return

    # Validate hours
    if hours <= 0:
        click.echo("❌ Hours must be positive")
        return

    # Create task
    task = Task(
        description=desc, tag=tag, hours=hours, work_type=work_type, date=task_date
    )

    # Save to database
    task_id = db.add_task(task)
    click.echo(f"✓ Task added! (ID: {task_id})")


@main.command()
def today():
    """Show today's tasks"""
    today_date = date.today()
    tasks = db.get_tasks_by_date(today_date)

    if not tasks:
        click.echo("No tasks for today.")
        return

    # Calculate totals
    stats = db.get_today_stats()

    # Display tasks
    click.echo(f"\n📅 Tasks for {today_date.strftime('%Y-%m-%d')}:")
    click.echo("┌" + "─" * 50 + "┬" + "─" * 10 + "┬" + "─" * 10 + "┬" + "─" * 8 + "┐")
    click.echo(
        "│"
        + " Description".ljust(50)
        + "│"
        + " Tag".ljust(10)
        + "│"
        + " Hours".ljust(10)
        + "│"
        + " Type".ljust(8)
        + "│"
    )
    click.echo("├" + "─" * 50 + "┼" + "─" * 10 + "┼" + "─" * 10 + "┼" + "─" * 8 + "┤")

    for task in tasks:
        # Truncate description if too long
        desc = (
            task.description[:47] + "..."
            if len(task.description) > 50
            else task.description
        )
        click.echo(
            f"│ {desc.ljust(47)} │ {task.tag.ljust(8)} │ {task.hours:^8.1f} │ {task.work_type:^6} │"
        )

    click.echo("└" + "─" * 50 + "┴" + "─" * 10 + "┴" + "─" * 10 + "┴" + "─" * 8 + "┘")

    click.echo(
        f"\nTotal: {stats.total_hours:.1f}h (Deep: {stats.deep_hours:.1f}h | Shallow: {stats.shallow_hours:.1f}h)"
    )


@main.command()
def stats():
    """Show statistics and goal progress"""
    today_date = date.today()

    # Get current week stats
    week_start = today_date
    while week_start.weekday() != 0:  # Monday = 0
        week_start = week_start - timedelta(days=1)

    week_stats = db.get_weekly_stats(week_start)
    month_stats = db.get_monthly_stats(today_date)
    goal = db.get_active_goal()

    click.echo("\n📊 TimeGenie Statistics")
    click.echo("=" * 40)

    # Today's stats
    today_stats = db.get_today_stats()
    click.echo(f"📅 Today: {today_stats.total_hours:.1f}h total")
    click.echo(
        f"   Deep: {today_stats.deep_hours:.1f}h | Shallow: {today_stats.shallow_hours:.1f}h"
    )

    # Weekly stats
    week_end = week_start + timedelta(days=6)
    click.echo(
        f"\n📆 This week ({week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}):"
    )
    click.echo(f"   Total: {week_stats.total_hours:.1f}h")
    click.echo(
        f"   Deep: {week_stats.deep_hours:.1f}h | Shallow: {week_stats.shallow_hours:.1f}h"
    )

    # Monthly stats
    click.echo(f"\n📅 This month ({today_date.strftime('%B %Y')}):")
    click.echo(f"   Total: {month_stats.total_hours:.1f}h")
    click.echo(
        f"   Deep: {month_stats.deep_hours:.1f}h | Shallow: {month_stats.shallow_hours:.1f}h"
    )

    # Goal tracking
    if goal:
        click.echo(
            f"\n🎯 Current Goal: {goal.target_hours:.1f}h deep work per {goal.period}"
        )

        if goal.period == "week":
            progress = week_stats.goal_progress
            if progress is not None:
                click.echo(
                    f"   Progress: {progress:.1f}% ({week_stats.deep_hours:.1f}h / {goal.target_hours:.1f}h)"
                )

                # Alert if falling behind
                if progress < 70:
                    remaining = goal.target_hours - week_stats.deep_hours
                    click.echo(f"   ⚠️  {remaining:.1f} hours to go this week!")
                elif progress >= 100:
                    click.echo("   🎉 Goal achieved this week!")

        elif goal.period == "month":
            progress = month_stats.goal_progress
            if progress is not None:
                click.echo(
                    f"   Progress: {progress:.1f}% ({month_stats.deep_hours:.1f}h / {goal.target_hours:.1f}h)"
                )

                # Alert if falling behind
                if progress < 50:
                    remaining = goal.target_hours - month_stats.deep_hours
                    click.echo(f"   ⚠️  {remaining:.1f} hours to go this month!")
                elif progress >= 100:
                    click.echo("   🎉 Goal achieved this month!")
    else:
        click.echo(
            "\n🎯 No goal set. Use 'timegenie goal --hours <hours> --period <week|month>' to set one."
        )


@main.command()
@click.option("--hours", type=float, required=True, help="Target deep work hours")
@click.option(
    "--period", type=click.Choice(["week", "month"]), required=True, help="Goal period"
)
def goal(hours, period):
    """Set a new goal"""
    if hours <= 0:
        click.echo("❌ Hours must be positive")
        return

    goal_obj = Goal(target_hours=hours, period=period, active=True)
    goal_id = db.set_goal(goal_obj)

    click.echo(f"✓ Goal set: {hours:.1f} hours deep work per {period}")


@main.command("start")
@click.option("--port", default=5000, help="Port to run the web server on")
@click.option("--debug", is_flag=True, help="Run in debug mode")
def start_server(port, debug):
    """Start the web dashboard"""
    url = f"http://localhost:{port}"

    # Open browser after a short delay
    def open_browser():
        time.sleep(1.5)
        click.echo(f"🚀 TimeGenie running at {url}")
        click.echo("Press Ctrl+C to stop the server")
        webbrowser.open(url)

    # Start browser thread
    if not debug:  # Don't open browser automatically in debug mode
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
    else:
        click.echo(f"🚀 TimeGenie running at {url} (debug mode)")
        click.echo("Press Ctrl+C to stop the server")

    # Run Flask app
    app.run(host="0.0.0.0", port=port, debug=debug)


@main.command()
@click.option("--date", "date_str", help="Date to clear (DDMMYYYY format)")
@click.option("--week", type=int, help="Week number to clear (1-53)")
@click.option(
    "--year", type=int, help="Year for week number (defaults to current year)"
)
@click.option("--all", "clear_all", is_flag=True, help="Clear all data")
def clear(date_str, week, year, clear_all):
    """Clear task data by date, week, or all data"""

    if clear_all:
        # Clear all data
        count = db.count_all_tasks()
        if count == 0:
            click.echo("No tasks found to clear.")
            return

        click.echo(f"⚠️  WARNING: This will delete ALL {count} tasks!")

        if click.confirm("Are you sure you want to delete ALL data?", default=False):
            deleted = db.delete_all_tasks()
            click.echo(f"✓ Deleted {deleted} tasks.")
        else:
            click.echo("Cancelled.")

    elif date_str:
        # Clear by specific date
        if not _validate_date_format(date_str):
            click.echo("❌ Invalid date format. Use DDMMYYYY (e.g., 16122025)")
            return

        try:
            day = int(date_str[:2])
            month = int(date_str[2:4])
            year_val = int(date_str[4:8])
            target_date = date(year_val, month, day)
        except ValueError:
            click.echo("❌ Invalid date. Use DDMMYYYY (e.g., 16122025)")
            return

        count = db.count_tasks_by_date(target_date)
        if count == 0:
            click.echo(f"No tasks found for {target_date.strftime('%d-%m-%Y')}.")
            return

        click.echo(f"Found {count} tasks for {target_date.strftime('%d-%m-%Y')}.")

        if click.confirm("Are you sure you want to delete these tasks?", default=False):
            deleted = db.delete_tasks_by_date(target_date)
            click.echo(f"✓ Deleted {deleted} tasks.")
        else:
            click.echo("Cancelled.")

    elif week:
        # Clear by week number
        if week < 1 or week > 53:
            click.echo("❌ Invalid week number. Use 1-53.")
            return

        if year is None:
            year_val = date.today().year
        else:
            year_val = year

        try:
            monday = datetime.fromisocalendar(year_val, week, 1).date()
            friday = datetime.fromisocalendar(year_val, week, 5).date()
        except ValueError:
            click.echo(f"❌ Invalid week {week} for year {year_val}.")
            return

        count = db.count_tasks_by_week(year_val, week)
        if count == 0:
            click.echo(
                f"No tasks found for Week {week} ({monday.strftime('%Y-%m-%d')} to {friday.strftime('%Y-%m-%d')})."
            )
            return

        click.echo(
            f"Found {count} tasks for Week {week} ({monday.strftime('%Y-%m-%d')} to {friday.strftime('%Y-%m-%d')})."
        )

        if click.confirm("Are you sure you want to delete these tasks?", default=False):
            deleted = db.delete_tasks_by_week(year_val, week)
            click.echo(f"✓ Deleted {deleted} tasks.")
        else:
            click.echo("Cancelled.")

    else:
        click.echo("❌ Must specify one of: --date DDMMYYYY, --week NUMBER, or --all")
        click.echo("Examples:")
        click.echo("  timegenie clear --date 16122025")
        click.echo("  timegenie clear --week 52")
        click.echo("  timegenie clear --all")


if __name__ == "__main__":
    main()
