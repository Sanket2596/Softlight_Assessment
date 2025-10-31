"""
State detector module.
Detects and analyzes page state changes.
"""
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from playwright.async_api import Page
import structlog

logger = structlog.get_logger()


class PageState(BaseModel):
    """Represents the state of a page at a point in time."""
    url: str
    title: str
    timestamp: str
    viewport: Dict[str, int]
    elements_count: int
    has_errors: bool = False
    is_loading: bool = False
    metadata: Dict[str, Any] = {}


class StateChange(BaseModel):
    """Represents a change in page state."""
    change_type: str
    previous_state: Optional[PageState]
    current_state: PageState
    differences: Dict[str, Any]
    timestamp: str


class StateDetector:
    """Detects and tracks page state changes."""
    
    def __init__(self):
        """Initialize state detector."""
        self.previous_state: Optional[PageState] = None
        self.state_history: List[PageState] = []
        
        logger.info("StateDetector initialized")
    
    async def capture_state(self, page: Page) -> PageState:
        """
        Capture the current state of a page.
        
        Args:
            page: Playwright page object
        
        Returns:
            PageState object
        """
        from datetime import datetime
        
        try:
            # Get basic page information
            url = page.url
            title = await page.title()
            
            # Get viewport size
            viewport = page.viewport_size
            
            # Count elements on the page
            elements_count = await page.evaluate(
                "() => document.querySelectorAll('*').length"
            )
            
            # Check for loading state
            is_loading = await page.evaluate(
                "() => document.readyState !== 'complete'"
            )
            
            # Check for JavaScript errors
            # Note: This requires error listeners to be set up
            has_errors = False
            
            state = PageState(
                url=url,
                title=title,
                timestamp=datetime.now().isoformat(),
                viewport=viewport or {"width": 0, "height": 0},
                elements_count=elements_count,
                has_errors=has_errors,
                is_loading=is_loading,
                metadata={}
            )
            
            logger.info("Page state captured", url=url, title=title)
            return state
        
        except Exception as e:
            logger.error("Failed to capture page state", error=str(e))
            # Return a minimal state
            from datetime import datetime
            return PageState(
                url="",
                title="",
                timestamp=datetime.now().isoformat(),
                viewport={"width": 0, "height": 0},
                elements_count=0,
                has_errors=True
            )
    
    async def detect_change(self, page: Page) -> Optional[StateChange]:
        """
        Detect changes in page state.
        
        Args:
            page: Playwright page object
        
        Returns:
            StateChange object if changes detected, None otherwise
        """
        from datetime import datetime
        
        current_state = await self.capture_state(page)
        
        if self.previous_state is None:
            self.previous_state = current_state
            self.state_history.append(current_state)
            logger.info("Initial state captured")
            return None
        
        # Compare states
        differences = self._compare_states(self.previous_state, current_state)
        
        if differences:
            change = StateChange(
                change_type=self._determine_change_type(differences),
                previous_state=self.previous_state,
                current_state=current_state,
                differences=differences,
                timestamp=datetime.now().isoformat()
            )
            
            self.previous_state = current_state
            self.state_history.append(current_state)
            
            logger.info("State change detected", 
                       change_type=change.change_type,
                       differences=differences)
            
            return change
        
        return None
    
    def _compare_states(self, old_state: PageState, new_state: PageState) -> Dict[str, Any]:
        """
        Compare two page states and return differences.
        
        Args:
            old_state: Previous page state
            new_state: Current page state
        
        Returns:
            Dictionary of differences
        """
        differences = {}
        
        if old_state.url != new_state.url:
            differences["url"] = {
                "old": old_state.url,
                "new": new_state.url
            }
        
        if old_state.title != new_state.title:
            differences["title"] = {
                "old": old_state.title,
                "new": new_state.title
            }
        
        if old_state.elements_count != new_state.elements_count:
            differences["elements_count"] = {
                "old": old_state.elements_count,
                "new": new_state.elements_count,
                "delta": new_state.elements_count - old_state.elements_count
            }
        
        if old_state.is_loading != new_state.is_loading:
            differences["loading_state"] = {
                "old": old_state.is_loading,
                "new": new_state.is_loading
            }
        
        return differences
    
    def _determine_change_type(self, differences: Dict[str, Any]) -> str:
        """
        Determine the type of state change based on differences.
        
        Args:
            differences: Dictionary of differences
        
        Returns:
            Change type string
        """
        if "url" in differences:
            return "navigation"
        elif "loading_state" in differences:
            return "loading"
        elif "elements_count" in differences:
            return "dom_change"
        elif "title" in differences:
            return "title_change"
        else:
            return "unknown"
    
    async def wait_for_stable_state(self, page: Page, 
                                    timeout: int = 5000,
                                    check_interval: int = 500) -> bool:
        """
        Wait for the page to reach a stable state (no changes).
        
        Args:
            page: Playwright page object
            timeout: Maximum time to wait in milliseconds
            check_interval: Interval between checks in milliseconds
        
        Returns:
            True if stable state reached, False if timeout
        """
        import asyncio
        
        start_time = asyncio.get_event_loop().time()
        last_state = await self.capture_state(page)
        
        while True:
            await asyncio.sleep(check_interval / 1000)
            
            current_state = await self.capture_state(page)
            differences = self._compare_states(last_state, current_state)
            
            if not differences and not current_state.is_loading:
                logger.info("Stable state reached")
                return True
            
            last_state = current_state
            
            elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
            if elapsed >= timeout:
                logger.warning("Stable state timeout")
                return False
    
    async def check_element_exists(self, page: Page, selector: str) -> bool:
        """
        Check if an element exists on the page.
        
        Args:
            page: Playwright page object
            selector: CSS selector
        
        Returns:
            True if element exists, False otherwise
        """
        try:
            element = await page.query_selector(selector)
            return element is not None
        except Exception as e:
            logger.error("Error checking element", selector=selector, error=str(e))
            return False
    
    async def check_element_visible(self, page: Page, selector: str) -> bool:
        """
        Check if an element is visible on the page.
        
        Args:
            page: Playwright page object
            selector: CSS selector
        
        Returns:
            True if element is visible, False otherwise
        """
        try:
            element = await page.query_selector(selector)
            if element is None:
                return False
            return await element.is_visible()
        except Exception as e:
            logger.error("Error checking visibility", selector=selector, error=str(e))
            return False
    
    def get_state_history(self) -> List[PageState]:
        """
        Get the history of captured page states.
        
        Returns:
            List of PageState objects
        """
        return self.state_history.copy()
    
    def clear_history(self) -> None:
        """Clear the state history."""
        self.state_history.clear()
        self.previous_state = None
        logger.info("State history cleared")

