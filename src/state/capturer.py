"""
State capturer module.
Captures complete page state including DOM, screenshots, and metadata.
"""
from typing import Dict, Any, Optional, List
from pathlib import Path
from datetime import datetime
from playwright.async_api import Page
from pydantic import BaseModel
import json
import structlog

logger = structlog.get_logger()


class StateSnapshot(BaseModel):
    """Complete snapshot of page state."""
    id: str
    timestamp: str
    url: str
    title: str
    html_path: Optional[str] = None
    screenshot_path: Optional[str] = None
    metadata: Dict[str, Any] = {}
    dom_tree: Optional[Dict[str, Any]] = None


class StateCapturer:
    """Captures complete page state for analysis and debugging."""
    
    def __init__(self, save_directory: str = "data/states"):
        """
        Initialize state capturer.
        
        Args:
            save_directory: Directory to save state snapshots
        """
        self.save_directory = Path(save_directory)
        self.save_directory.mkdir(parents=True, exist_ok=True)
        
        self.snapshots: List[StateSnapshot] = []
        
        logger.info("StateCapturer initialized", 
                   save_directory=str(self.save_directory))
    
    async def capture_snapshot(self, page: Page, 
                               snapshot_id: Optional[str] = None,
                               include_html: bool = True,
                               include_screenshot: bool = True,
                               include_dom_tree: bool = False) -> StateSnapshot:
        """
        Capture a complete snapshot of the page state.
        
        Args:
            page: Playwright page object
            snapshot_id: Optional snapshot identifier
            include_html: Include full HTML content
            include_screenshot: Include screenshot
            include_dom_tree: Include DOM tree structure
        
        Returns:
            StateSnapshot object
        """
        import uuid
        
        if snapshot_id is None:
            snapshot_id = str(uuid.uuid4())
        
        timestamp = datetime.now().isoformat()
        url = page.url
        title = await page.title()
        
        logger.info("Capturing state snapshot", 
                   snapshot_id=snapshot_id, 
                   url=url)
        
        # Create snapshot directory
        snapshot_dir = self.save_directory / snapshot_id
        snapshot_dir.mkdir(exist_ok=True)
        
        # Capture HTML
        html_path = None
        if include_html:
            html_path = await self._save_html(page, snapshot_dir)
        
        # Capture screenshot
        screenshot_path = None
        if include_screenshot:
            screenshot_path = await self._save_screenshot(page, snapshot_dir)
        
        # Capture DOM tree
        dom_tree = None
        if include_dom_tree:
            dom_tree = await self._capture_dom_tree(page)
        
        # Capture metadata
        metadata = await self._capture_metadata(page)
        
        snapshot = StateSnapshot(
            id=snapshot_id,
            timestamp=timestamp,
            url=url,
            title=title,
            html_path=html_path,
            screenshot_path=screenshot_path,
            metadata=metadata,
            dom_tree=dom_tree
        )
        
        # Save snapshot metadata
        self._save_snapshot_metadata(snapshot, snapshot_dir)
        
        self.snapshots.append(snapshot)
        
        logger.info("State snapshot captured", snapshot_id=snapshot_id)
        
        return snapshot
    
    async def _save_html(self, page: Page, snapshot_dir: Path) -> str:
        """Save page HTML to file."""
        try:
            html_content = await page.content()
            html_path = snapshot_dir / "page.html"
            
            with open(html_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.debug("HTML saved", path=str(html_path))
            return str(html_path)
        
        except Exception as e:
            logger.error("Failed to save HTML", error=str(e))
            return None
    
    async def _save_screenshot(self, page: Page, snapshot_dir: Path) -> str:
        """Save page screenshot to file."""
        try:
            screenshot_path = snapshot_dir / "screenshot.png"
            await page.screenshot(path=str(screenshot_path))
            
            logger.debug("Screenshot saved", path=str(screenshot_path))
            return str(screenshot_path)
        
        except Exception as e:
            logger.error("Failed to save screenshot", error=str(e))
            return None
    
    async def _capture_dom_tree(self, page: Page) -> Optional[Dict[str, Any]]:
        """Capture a simplified DOM tree structure."""
        try:
            # Execute JavaScript to build DOM tree
            dom_tree = await page.evaluate("""
                () => {
                    function buildTree(element, depth = 0, maxDepth = 5) {
                        if (depth > maxDepth) return null;
                        
                        return {
                            tag: element.tagName,
                            id: element.id || null,
                            classes: Array.from(element.classList),
                            attributes: Array.from(element.attributes).map(attr => ({
                                name: attr.name,
                                value: attr.value
                            })),
                            childCount: element.children.length,
                            children: Array.from(element.children)
                                .slice(0, 10)  // Limit children to avoid huge trees
                                .map(child => buildTree(child, depth + 1, maxDepth))
                        };
                    }
                    
                    return buildTree(document.body);
                }
            """)
            
            logger.debug("DOM tree captured")
            return dom_tree
        
        except Exception as e:
            logger.error("Failed to capture DOM tree", error=str(e))
            return None
    
    async def _capture_metadata(self, page: Page) -> Dict[str, Any]:
        """Capture page metadata."""
        try:
            metadata = await page.evaluate("""
                () => {
                    return {
                        url: window.location.href,
                        domain: window.location.hostname,
                        protocol: window.location.protocol,
                        pathname: window.location.pathname,
                        readyState: document.readyState,
                        documentElement: {
                            scrollHeight: document.documentElement.scrollHeight,
                            scrollWidth: document.documentElement.scrollWidth,
                            clientHeight: document.documentElement.clientHeight,
                            clientWidth: document.documentElement.clientWidth
                        },
                        viewport: {
                            width: window.innerWidth,
                            height: window.innerHeight
                        },
                        cookies: document.cookie,
                        localStorage: Object.keys(localStorage).length,
                        sessionStorage: Object.keys(sessionStorage).length
                    };
                }
            """)
            
            return metadata
        
        except Exception as e:
            logger.error("Failed to capture metadata", error=str(e))
            return {}
    
    def _save_snapshot_metadata(self, snapshot: StateSnapshot, 
                               snapshot_dir: Path) -> None:
        """Save snapshot metadata to JSON file."""
        try:
            metadata_path = snapshot_dir / "metadata.json"
            
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(snapshot.model_dump(), f, indent=2, default=str)
            
            logger.debug("Snapshot metadata saved", path=str(metadata_path))
        
        except Exception as e:
            logger.error("Failed to save snapshot metadata", error=str(e))
    
    def get_snapshot(self, snapshot_id: str) -> Optional[StateSnapshot]:
        """
        Get a snapshot by ID.
        
        Args:
            snapshot_id: Snapshot identifier
        
        Returns:
            StateSnapshot or None if not found
        """
        for snapshot in self.snapshots:
            if snapshot.id == snapshot_id:
                return snapshot
        return None
    
    def get_all_snapshots(self) -> List[StateSnapshot]:
        """
        Get all captured snapshots.
        
        Returns:
            List of StateSnapshot objects
        """
        return self.snapshots.copy()
    
    def load_snapshot(self, snapshot_dir: str) -> Optional[StateSnapshot]:
        """
        Load a snapshot from disk.
        
        Args:
            snapshot_dir: Path to snapshot directory
        
        Returns:
            StateSnapshot or None if failed
        """
        try:
            snapshot_path = Path(snapshot_dir)
            metadata_path = snapshot_path / "metadata.json"
            
            if not metadata_path.exists():
                logger.error("Snapshot metadata not found", path=str(metadata_path))
                return None
            
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            snapshot = StateSnapshot(**metadata)
            return snapshot
        
        except Exception as e:
            logger.error("Failed to load snapshot", error=str(e))
            return None
    
    async def compare_snapshots(self, snapshot1: StateSnapshot, 
                               snapshot2: StateSnapshot) -> Dict[str, Any]:
        """
        Compare two snapshots and identify differences.
        
        Args:
            snapshot1: First snapshot
            snapshot2: Second snapshot
        
        Returns:
            Dictionary of differences
        """
        differences = {
            "url_changed": snapshot1.url != snapshot2.url,
            "title_changed": snapshot1.title != snapshot2.title,
            "timestamp_delta": (
                datetime.fromisoformat(snapshot2.timestamp) - 
                datetime.fromisoformat(snapshot1.timestamp)
            ).total_seconds()
        }
        
        return differences
    
    def clear_snapshots(self) -> None:
        """Clear all captured snapshots from memory."""
        self.snapshots.clear()
        logger.info("Snapshots cleared")

