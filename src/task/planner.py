"""
Task planner module.
Creates execution plans for tasks and manages task sequencing.
"""
from typing import List, Dict, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field
from .parser import Task, Action
import structlog

logger = structlog.get_logger()


class ExecutionStatus(str, Enum):
    """Status of task execution."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class ExecutionStep(BaseModel):
    """Represents a single execution step in a plan."""
    step_id: str
    action: Action
    status: ExecutionStatus = ExecutionStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    timestamp: Optional[str] = None
    retry_count: int = 0


class ExecutionPlan(BaseModel):
    """Represents an execution plan for a task."""
    task_id: str
    task_description: str
    steps: List[ExecutionStep] = Field(default_factory=list)
    status: ExecutionStatus = ExecutionStatus.PENDING
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def get_next_step(self) -> Optional[ExecutionStep]:
        """Get the next pending step in the plan."""
        for step in self.steps:
            if step.status == ExecutionStatus.PENDING:
                return step
        return None
    
    def get_failed_steps(self) -> List[ExecutionStep]:
        """Get all failed steps in the plan."""
        return [step for step in self.steps if step.status == ExecutionStatus.FAILED]
    
    def is_complete(self) -> bool:
        """Check if all steps are complete."""
        return all(step.status in [ExecutionStatus.COMPLETED, ExecutionStatus.SKIPPED] 
                  for step in self.steps)
    
    def has_failures(self) -> bool:
        """Check if any steps have failed."""
        return any(step.status == ExecutionStatus.FAILED for step in self.steps)


class TaskPlanner:
    """Creates and manages execution plans for tasks."""
    
    def __init__(self, max_retries: int = 3):
        """
        Initialize task planner.
        
        Args:
            max_retries: Maximum number of retries for failed steps
        """
        self.max_retries = max_retries
        self.execution_plans: Dict[str, ExecutionPlan] = {}
        
        logger.info("TaskPlanner initialized", max_retries=max_retries)
    
    def create_plan(self, task: Task) -> ExecutionPlan:
        """
        Create an execution plan for a task.
        
        Args:
            task: Task to create plan for
        
        Returns:
            ExecutionPlan object
        """
        logger.info("Creating execution plan", task_id=task.id)
        
        steps = []
        for i, action in enumerate(task.actions):
            step = ExecutionStep(
                step_id=f"{task.id}_step_{i+1}",
                action=action,
                status=ExecutionStatus.PENDING
            )
            steps.append(step)
        
        plan = ExecutionPlan(
            task_id=task.id,
            task_description=task.description,
            steps=steps,
            metadata={
                "created_by": "TaskPlanner",
                "total_steps": len(steps)
            }
        )
        
        self.execution_plans[task.id] = plan
        
        logger.info("Execution plan created", 
                   task_id=task.id, 
                   num_steps=len(steps))
        
        return plan
    
    def create_multi_task_plan(self, tasks: List[Task]) -> List[ExecutionPlan]:
        """
        Create execution plans for multiple tasks.
        
        Args:
            tasks: List of tasks
        
        Returns:
            List of ExecutionPlan objects
        """
        plans = []
        for task in tasks:
            plan = self.create_plan(task)
            plans.append(plan)
        
        logger.info("Multi-task plans created", num_plans=len(plans))
        return plans
    
    def optimize_plan(self, plan: ExecutionPlan) -> ExecutionPlan:
        """
        Optimize an execution plan by reordering or combining steps.
        
        Args:
            plan: Execution plan to optimize
        
        Returns:
            Optimized ExecutionPlan
        """
        logger.info("Optimizing execution plan", task_id=plan.task_id)
        
        # Basic optimization: remove redundant waits, combine similar actions
        optimized_steps = []
        skip_next = False
        
        for i, step in enumerate(plan.steps):
            if skip_next:
                skip_next = False
                continue
            
            # Skip redundant wait actions
            if step.action.type == "wait" and i > 0:
                prev_step = plan.steps[i-1]
                if prev_step.action.type == "navigate":
                    # Navigation already includes waiting
                    logger.debug("Skipping redundant wait after navigation")
                    continue
            
            optimized_steps.append(step)
        
        plan.steps = optimized_steps
        plan.metadata["optimized"] = True
        
        logger.info("Plan optimized", 
                   task_id=plan.task_id, 
                   original_steps=len(plan.steps),
                   optimized_steps=len(optimized_steps))
        
        return plan
    
    def get_plan(self, task_id: str) -> Optional[ExecutionPlan]:
        """
        Get an execution plan by task ID.
        
        Args:
            task_id: Task identifier
        
        Returns:
            ExecutionPlan or None if not found
        """
        return self.execution_plans.get(task_id)
    
    def update_step_status(self, task_id: str, step_id: str, 
                          status: ExecutionStatus, 
                          result: Optional[Any] = None,
                          error: Optional[str] = None) -> bool:
        """
        Update the status of a specific step.
        
        Args:
            task_id: Task identifier
            step_id: Step identifier
            status: New status
            result: Execution result
            error: Error message if failed
        
        Returns:
            True if updated successfully, False otherwise
        """
        plan = self.get_plan(task_id)
        if not plan:
            logger.error("Plan not found", task_id=task_id)
            return False
        
        for step in plan.steps:
            if step.step_id == step_id:
                step.status = status
                step.result = result
                step.error = error
                
                from datetime import datetime
                step.timestamp = datetime.now().isoformat()
                
                logger.info("Step status updated", 
                           step_id=step_id, 
                           status=status)
                
                # Update overall plan status
                self._update_plan_status(plan)
                return True
        
        logger.error("Step not found", step_id=step_id)
        return False
    
    def _update_plan_status(self, plan: ExecutionPlan) -> None:
        """Update overall plan status based on step statuses."""
        if plan.is_complete():
            if plan.has_failures():
                plan.status = ExecutionStatus.FAILED
            else:
                plan.status = ExecutionStatus.COMPLETED
        elif any(step.status == ExecutionStatus.IN_PROGRESS for step in plan.steps):
            plan.status = ExecutionStatus.IN_PROGRESS
        else:
            plan.status = ExecutionStatus.PENDING
    
    def should_retry(self, task_id: str, step_id: str) -> bool:
        """
        Check if a failed step should be retried.
        
        Args:
            task_id: Task identifier
            step_id: Step identifier
        
        Returns:
            True if should retry, False otherwise
        """
        plan = self.get_plan(task_id)
        if not plan:
            return False
        
        for step in plan.steps:
            if step.step_id == step_id:
                return step.retry_count < self.max_retries
        
        return False
    
    def increment_retry(self, task_id: str, step_id: str) -> bool:
        """
        Increment retry count for a step.
        
        Args:
            task_id: Task identifier
            step_id: Step identifier
        
        Returns:
            True if incremented, False otherwise
        """
        plan = self.get_plan(task_id)
        if not plan:
            return False
        
        for step in plan.steps:
            if step.step_id == step_id:
                step.retry_count += 1
                logger.info("Retry count incremented", 
                           step_id=step_id, 
                           retry_count=step.retry_count)
                return True
        
        return False
    
    def get_plan_summary(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a summary of an execution plan.
        
        Args:
            task_id: Task identifier
        
        Returns:
            Dictionary with plan summary
        """
        plan = self.get_plan(task_id)
        if not plan:
            return None
        
        return {
            "task_id": plan.task_id,
            "description": plan.task_description,
            "status": plan.status,
            "total_steps": len(plan.steps),
            "completed_steps": sum(1 for s in plan.steps if s.status == ExecutionStatus.COMPLETED),
            "failed_steps": sum(1 for s in plan.steps if s.status == ExecutionStatus.FAILED),
            "pending_steps": sum(1 for s in plan.steps if s.status == ExecutionStatus.PENDING)
        }

