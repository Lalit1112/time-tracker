#!/usr/bin/env python3
"""Test script to check imports"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

try:
    from app.models import Task, Goal

    print("✓ Models imported successfully")

    # Test creating a task
    task = Task(description="Test", tag="test", hours=1.0, work_type="deep")
    print(f"✓ Task created: {task}")

    from app.db import TimeTrackerDB

    print("✓ Database module imported successfully")

except Exception as e:
    print(f"✗ Import error: {e}")
    import traceback

    traceback.print_exc()
