"""
Task parser module.
Parses natural language tasks into structured actions.
"""
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
import structlog

logger = structlog.get_logger()


class Action(BaseModel):
    """Represents a single action in a task."""
    type: str = Field(description="Action type: navigate, click, fill, scroll, wait, etc.")
    target: Optional[str] = Field(None, description="Target element or URL")
    value: Optional[str] = Field(None, description="Value for the action (e.g., text to type)")
    description: str = Field(description="Human-readable action description")
    conditions: Optional[Dict[str, Any]] = Field(None, description="Conditions for action execution")


class Task(BaseModel):
    """Represents a structured task."""
    id: str = Field(description="Unique task identifier")
    description: str = Field(description="Task description")
    actions: List[Action] = Field(default_factory=list, description="List of actions to perform")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional task metadata")
    prerequisites: List[str] = Field(default_factory=list, description="Required preconditions")
    expected_outcome: Optional[str] = Field(None, description="Expected result of the task")


class TaskParser:
    """Parses natural language tasks into structured actions."""
    
    def __init__(self):
        """Initialize task parser."""
        self.action_keywords = {
            "navigate": ["go to", "navigate to", "visit", "open"],
            "click": ["click", "press", "tap", "select"],
            "fill": ["type", "enter", "fill", "input", "write"],
            "scroll": ["scroll", "scroll down", "scroll up"],
            "wait": ["wait", "pause", "delay"],
            "extract": ["extract", "get", "capture", "scrape"],
            "verify": ["check", "verify", "confirm", "ensure"]
        }
        
        logger.info("TaskParser initialized")
    
    def parse(self, task_description: str, task_id: Optional[str] = None) -> Task:
        """
        Parse a natural language task description into a structured task.
        
        Args:
            task_description: Natural language description of the task
            task_id: Optional task identifier
        
        Returns:
            Structured Task object
        """
        if task_id is None:
            import uuid
            task_id = str(uuid.uuid4())
        
        logger.info("Parsing task", task_id=task_id, description=task_description)
        
        actions = self._extract_actions(task_description)
        
        task = Task(
            id=task_id,
            description=task_description,
            actions=actions,
            metadata={
                "raw_description": task_description,
                "parsed_by": "TaskParser"
            }
        )
        
        logger.info("Task parsed successfully", 
                   task_id=task_id, 
                   num_actions=len(actions))
        
        return task
    
    def _extract_actions(self, description: str) -> List[Action]:
        """
        Extract actions from a task description.
        
        Args:
            description: Task description
        
        Returns:
            List of Action objects
        """
        actions = []
        description_lower = description.lower()
        
        # Simple keyword-based extraction
        # This is a basic implementation - can be enhanced with NLP or AI
        
        if any(keyword in description_lower for keyword in self.action_keywords["navigate"]):
            # Extract URL or target
            target = self._extract_url_or_target(description)
            if target:
                actions.append(Action(
                    type="navigate",
                    target=target,
                    description=f"Navigate to {target}"
                ))
        
        if any(keyword in description_lower for keyword in self.action_keywords["click"]):
            target = self._extract_element_description(description, "click")
            actions.append(Action(
                type="click",
                target=target or "button",
                description=f"Click on {target or 'element'}"
            ))
        
        if any(keyword in description_lower for keyword in self.action_keywords["fill"]):
            target, value = self._extract_fill_info(description)
            actions.append(Action(
                type="fill",
                target=target,
                value=value,
                description=f"Fill {target} with {value}"
            ))
        
        if any(keyword in description_lower for keyword in self.action_keywords["scroll"]):
            actions.append(Action(
                type="scroll",
                description="Scroll page"
            ))
        
        if any(keyword in description_lower for keyword in self.action_keywords["wait"]):
            actions.append(Action(
                type="wait",
                description="Wait for page to load"
            ))
        
        # If no specific actions found, create a generic action
        if not actions:
            actions.append(Action(
                type="generic",
                description=description
            ))
        
        return actions
    
    def _extract_url_or_target(self, text: str) -> Optional[str]:
        """Extract URL or target from text."""
        # Simple URL extraction
        import re
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, text)
        if urls:
            return urls[0]
        
        # Extract quoted text
        quoted = re.findall(r'"([^"]*)"', text)
        if quoted:
            return quoted[0]
        
        return None
    
    def _extract_element_description(self, text: str, action_type: str) -> Optional[str]:
        """Extract element description from text."""
        import re
        
        # Try to find text after action keyword
        patterns = [
            r'(?:click|press|tap)\s+(?:on\s+)?["\']?([^"\',.]+)["\']?',
            r'(?:button|link|element)\s+["\']?([^"\',.]+)["\']?'
        ]
        
        for pattern in patterns:
            matches = re.search(pattern, text, re.IGNORECASE)
            if matches:
                return matches.group(1).strip()
        
        return None
    
    def _extract_fill_info(self, text: str) -> tuple:
        """Extract field and value information for fill actions."""
        import re
        
        # Pattern: fill/type/enter "value" into "field"
        pattern = r'(?:type|enter|fill)\s+["\']?([^"\']+)["\']?\s+(?:into|in)\s+["\']?([^"\']+)["\']?'
        matches = re.search(pattern, text, re.IGNORECASE)
        
        if matches:
            return matches.group(2), matches.group(1)  # field, value
        
        return "input", "text"
    
    def parse_workflow(self, workflow_text: str) -> List[Task]:
        """
        Parse a multi-step workflow into multiple tasks.
        
        Args:
            workflow_text: Multi-line workflow description
        
        Returns:
            List of Task objects
        """
        tasks = []
        lines = workflow_text.strip().split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line:
                # Remove numbering if present
                import re
                line = re.sub(r'^\d+[\.)]\s*', '', line)
                
                task = self.parse(line, task_id=f"task_{i+1}")
                tasks.append(task)
        
        logger.info("Workflow parsed", num_tasks=len(tasks))
        return tasks
    
    def validate_task(self, task: Task) -> bool:
        """
        Validate a task structure.
        
        Args:
            task: Task to validate
        
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check required fields
            if not task.id or not task.description:
                logger.error("Task missing required fields")
                return False
            
            # Check actions
            if not task.actions:
                logger.warning("Task has no actions", task_id=task.id)
                return True  # Still valid, just empty
            
            # Validate each action
            for action in task.actions:
                if not action.type or not action.description:
                    logger.error("Invalid action in task", task_id=task.id)
                    return False
            
            return True
        
        except Exception as e:
            logger.error("Task validation failed", error=str(e))
            return False

