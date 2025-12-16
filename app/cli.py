import click
from datetime import date, datetime
from typing import Optional
from models import Task, Goal
from db import TimeTrackerDB
import calendar


# Initialize database connection
db = TimeTrackerDB()


@click.group()
def cli():
    """TimeGenie - Track your deep vs shallow work time"""
    pass


@cli.command()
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


@cli.command()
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


@cli.command()
def stats():
    """Show statistics and goal progress"""
    today_date = date.today()

    # Get current week stats
    week_start = today_date
    while week_start.weekday() != 0:  # Monday = 0
        week_start = week_start.replace(day=week_start.day - 1)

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
    click.echo(
        f"\n📆 This week ({week_start.strftime('%Y-%m-%d')} to {week_start.replace(day=week_start.day + 6).strftime('%Y-%m-%d')}):"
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


@cli.command()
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


if __name__ == "__main__":
    cli()
