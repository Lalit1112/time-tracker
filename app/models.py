from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class Task:
    id: Optional[int] = None
    date: Optional[date] = None
    description: str = ""
    tag: str = ""
    hours: float = 0.0
    work_type: str = ""  # "deep" or "shallow"
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.date is None:
            self.date = date.today()


@dataclass
class Goal:
    id: Optional[int] = None
    target_hours: float = 0.0
    period: str = ""  # "week" or "month"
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
    goal_progress: Optional[float] = None  # percentage


@dataclass
class MonthlyStats:
    month: int
    year: int
    deep_hours: float
    shallow_hours: float
    total_hours: float
    weekly_breakdown: list
    tag_totals: dict
    goal_progress: Optional[float] = None  # percentage


@dataclass
class YearlyStats:
    year: int
    monthly_totals: list
    tag_totals: dict
    total_deep: float
    total_shallow: float
    total_hours: float
