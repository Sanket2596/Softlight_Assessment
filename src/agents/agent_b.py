"""
Agent B - Browser automation agent with AI capabilities.
Coordinates browser navigation, task execution, and state management.
"""
from typing import Optional, Dict, Any, List
from playwright.async_api import Page
import structlog

from ..browser.navigator import BrowserNavigator
from ..browser.screenshot import ScreenshotCapture
from ..task.parser import TaskParser, Task
from ..task.planner import TaskPlanner, ExecutionPlan, ExecutionStatus
from ..state.detector import StateDetector
from ..state.capturer import StateCapturer

logger = structlog.get_logger()


class AgentB:
    """
    Browser automation agent that combines all components
    to execute complex web automation tasks.
    """
    
    def __init__(self, 
                 headless: bool = False,
                 save_screenshots: bool = True,
                 save_states: bool = True):
        """
        Initialize Agent B.
        
        Args:
            headless: Run browser in headless mode
            save_screenshots: Save screenshots during execution
            save_states: Save state snapshots during execution
        """
        self.navigator = BrowserNavigator(headless=headless)
        self.screenshot = ScreenshotCapture()
        self.task_parser = TaskParser()
        self.task_planner = TaskPlanner()
        self.state_detector = StateDetector()
        self.state_capturer = StateCapturer()
        
        self.save_screenshots = save_screenshots
        self.save_states = save_states
        
        self.current_task: Optional[Task] = None
        self.current_plan: Optional[ExecutionPlan] = None
        
        logger.info("AgentB initialized", 
                   headless=headless,
                   save_screenshots=save_screenshots,
                   save_states=save_states)
    
    async def start(self) -> None:
        """Start the agent and browser."""
        await self.navigator.start()
        logger.info("AgentB started")
    
    async def execute_task(self, task_description: str) -> Dict[str, Any]:
        """
        Execute a task described in natural language.
        
        Args:
            task_description: Natural language task description
        
        Returns:
            Dictionary with execution results
        """
        logger.info("Executing task", description=task_description)
        
        # Parse task
        self.current_task = self.task_parser.parse(task_description)
        
        # Create execution plan
        self.current_plan = self.task_planner.create_plan(self.current_task)
        self.current_plan = self.task_planner.optimize_plan(self.current_plan)
        
        # Execute plan
        results = await self._execute_plan(self.current_plan)
        
        logger.info("Task execution completed", 
                   task_id=self.current_task.id,
                   status=self.current_plan.status)
        
        return {
            "task_id": self.current_task.id,
            "status": self.current_plan.status.value,
            "results": results,
            "summary": self.task_planner.get_plan_summary(self.current_task.id)
        }
    
    async def _execute_plan(self, plan: ExecutionPlan) -> List[Dict[str, Any]]:
        """
        Execute an execution plan.
        
        Args:
            plan: ExecutionPlan to execute
        
        Returns:
            List of step results
        """
        results = []
        
        for step in plan.steps:
            logger.info("Executing step", 
                       step_id=step.step_id,
                       action_type=step.action.type)
            
            # Update step status
            self.task_planner.update_step_status(
                plan.task_id, 
                step.step_id, 
                ExecutionStatus.IN_PROGRESS
            )
            
            # Execute action
            result = await self._execute_action(step.action)
            
            # Capture state if enabled
            if self.save_states and self.navigator.page:
                await self.state_capturer.capture_snapshot(
                    self.navigator.page,
                    snapshot_id=f"{step.step_id}_after"
                )
            
            # Capture screenshot if enabled
            if self.save_screenshots and self.navigator.page:
                await self.screenshot.capture(
                    self.navigator.page,
                    filename=f"{step.step_id}.png"
                )
            
            # Update step status based on result
            if result.get("success", False):
                self.task_planner.update_step_status(
                    plan.task_id,
                    step.step_id,
                    ExecutionStatus.COMPLETED,
                    result=result
                )
            else:
                self.task_planner.update_step_status(
                    plan.task_id,
                    step.step_id,
                    ExecutionStatus.FAILED,
                    error=result.get("error", "Unknown error")
                )
                
                # Check if should retry
                if self.task_planner.should_retry(plan.task_id, step.step_id):
                    logger.info("Retrying step", step_id=step.step_id)
                    self.task_planner.increment_retry(plan.task_id, step.step_id)
                    # Retry the action
                    result = await self._execute_action(step.action)
            
            results.append({
                "step_id": step.step_id,
                "action": step.action.type,
                "result": result
            })
        
        return results
    
    async def _execute_action(self, action) -> Dict[str, Any]:
        """
        Execute a single action.
        
        Args:
            action: Action to execute
        
        Returns:
            Dictionary with execution result
        """
        try:
            if action.type == "navigate":
                success = await self.navigator.navigate(action.target)
                return {"success": success, "action": "navigate", "target": action.target}
            
            elif action.type == "click":
                success = await self.navigator.click(action.target)
                return {"success": success, "action": "click", "target": action.target}
            
            elif action.type == "fill":
                success = await self.navigator.fill(action.target, action.value)
                return {"success": success, "action": "fill", "target": action.target}
            
            elif action.type == "scroll":
                if self.navigator.page:
                    await self.navigator.page.evaluate("window.scrollBy(0, window.innerHeight)")
                return {"success": True, "action": "scroll"}
            
            elif action.type == "wait":
                success = await self.navigator.wait_for_load()
                return {"success": success, "action": "wait"}
            
            elif action.type == "extract":
                # Extract information from page
                if self.navigator.page:
                    content = await self.navigator.get_content()
                    return {"success": True, "action": "extract", "content": content[:500]}
                return {"success": False, "error": "No page available"}
            
            elif action.type == "verify":
                # Verify page state
                if self.navigator.page and action.target:
                    exists = await self.state_detector.check_element_exists(
                        self.navigator.page, 
                        action.target
                    )
                    return {"success": exists, "action": "verify", "target": action.target}
                return {"success": False, "error": "Invalid verification target"}
            
            else:
                logger.warning("Unknown action type", action_type=action.type)
                return {"success": False, "error": f"Unknown action type: {action.type}"}
        
        except Exception as e:
            logger.error("Action execution failed", 
                        action_type=action.type, 
                        error=str(e))
            return {"success": False, "error": str(e)}
    
    async def navigate(self, url: str) -> bool:
        """
        Navigate to a URL.
        
        Args:
            url: URL to navigate to
        
        Returns:
            True if successful, False otherwise
        """
        success = await self.navigator.navigate(url)
        
        if success and self.navigator.page:
            # Detect state changes
            await self.state_detector.detect_change(self.navigator.page)
            
            # Capture screenshot
            if self.save_screenshots:
                await self.screenshot.capture(self.navigator.page)
        
        return success
    
    async def get_page_info(self) -> Dict[str, Any]:
        """
        Get current page information.
        
        Returns:
            Dictionary with page information
        """
        if not self.navigator.page:
            return {"error": "No page available"}
        
        return {
            "url": await self.navigator.get_url(),
            "title": await self.navigator.get_title(),
            "state": await self.state_detector.capture_state(self.navigator.page)
        }
    
    async def take_screenshot(self, filename: Optional[str] = None) -> Optional[str]:
        """
        Take a screenshot of the current page.
        
        Args:
            filename: Optional filename
        
        Returns:
            Path to screenshot or None
        """
        if not self.navigator.page:
            return None
        
        return await self.screenshot.capture(self.navigator.page, filename=filename)
    
    async def close(self) -> None:
        """Close the agent and clean up resources."""
        await self.navigator.close()
        logger.info("AgentB closed")
    
    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()

