"""
Tests for task management modules.
"""
import pytest
from src.task.parser import TaskParser, Task, Action
from src.task.planner import TaskPlanner, ExecutionStatus


def test_task_parser():
    """Test task parsing functionality."""
    parser = TaskParser()
    task = parser.parse("Go to https://example.com and click the login button")
    
    assert task is not None
    assert task.description is not None
    assert len(task.actions) > 0


def test_task_validation():
    """Test task validation."""
    parser = TaskParser()
    task = Task(
        id="test_1",
        description="Test task",
        actions=[
            Action(
                type="navigate",
                target="https://example.com",
                description="Navigate to example.com"
            )
        ]
    )
    
    is_valid = parser.validate_task(task)
    assert is_valid is True


def test_task_planner():
    """Test task planning functionality."""
    parser = TaskParser()
    planner = TaskPlanner()
    
    task = parser.parse("Navigate to https://example.com")
    plan = planner.create_plan(task)
    
    assert plan is not None
    assert len(plan.steps) > 0
    assert plan.status == ExecutionStatus.PENDING


def test_plan_optimization():
    """Test plan optimization."""
    parser = TaskParser()
    planner = TaskPlanner()
    
    task = parser.parse("Go to https://example.com and wait")
    plan = planner.create_plan(task)
    optimized_plan = planner.optimize_plan(plan)
    
    assert optimized_plan is not None


def test_workflow_parsing():
    """Test multi-step workflow parsing."""
    parser = TaskParser()
    workflow = """
    1. Navigate to https://example.com
    2. Click the login button
    3. Fill username field with "testuser"
    """
    
    tasks = parser.parse_workflow(workflow)
    assert len(tasks) == 3

