"""
Browser navigation module using Playwright.
Handles browser initialization, navigation, and interaction.
"""
import asyncio
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
import structlog

logger = structlog.get_logger()


class BrowserNavigator:
    """Manages browser automation and navigation using Playwright."""
    
    def __init__(self, headless: bool = False, viewport_width: int = 1280, 
                 viewport_height: int = 720, timeout: int = 30000):
        """
        Initialize browser navigator.
        
        Args:
            headless: Run browser in headless mode
            viewport_width: Browser viewport width
            viewport_height: Browser viewport height
            timeout: Default timeout for operations in milliseconds
        """
        self.headless = headless
        self.viewport = {"width": viewport_width, "height": viewport_height}
        self.timeout = timeout
        
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        
        logger.info("BrowserNavigator initialized", 
                   headless=headless, 
                   viewport=self.viewport)
    
    async def start(self) -> None:
        """Start the browser and create a new page."""
        try:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=self.headless,
                args=['--start-maximized']
            )
            
            self._context = await self._browser.new_context(
                viewport=self.viewport,
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            self._page = await self._context.new_page()
            self._page.set_default_timeout(self.timeout)
            
            logger.info("Browser started successfully")
        except Exception as e:
            logger.error("Failed to start browser", error=str(e))
            raise
    
    async def navigate(self, url: str, wait_until: str = "networkidle") -> bool:
        """
        Navigate to a URL.
        
        Args:
            url: URL to navigate to
            wait_until: When to consider navigation complete 
                       ('load', 'domcontentloaded', 'networkidle')
        
        Returns:
            True if navigation successful, False otherwise
        """
        if not self._page:
            logger.error("Browser not started. Call start() first.")
            return False
        
        try:
            logger.info("Navigating to URL", url=url)
            response = await self._page.goto(url, wait_until=wait_until)
            
            if response and response.ok:
                logger.info("Navigation successful", url=url, status=response.status)
                return True
            else:
                logger.warning("Navigation completed with issues", 
                             url=url, 
                             status=response.status if response else None)
                return False
        except Exception as e:
            logger.error("Navigation failed", url=url, error=str(e))
            return False
    
    async def wait_for_load(self, timeout: Optional[int] = None) -> bool:
        """
        Wait for page to load completely.
        
        Args:
            timeout: Maximum time to wait in milliseconds
        
        Returns:
            True if page loaded, False otherwise
        """
        if not self._page:
            return False
        
        try:
            await self._page.wait_for_load_state(
                "networkidle", 
                timeout=timeout or self.timeout
            )
            logger.info("Page load completed")
            return True
        except Exception as e:
            logger.error("Wait for load failed", error=str(e))
            return False
    
    async def wait_for_selector(self, selector: str, timeout: Optional[int] = None) -> bool:
        """
        Wait for an element to appear on the page.
        
        Args:
            selector: CSS selector to wait for
            timeout: Maximum time to wait in milliseconds
        
        Returns:
            True if element appeared, False otherwise
        """
        if not self._page:
            return False
        
        try:
            await self._page.wait_for_selector(
                selector, 
                timeout=timeout or self.timeout
            )
            logger.info("Selector found", selector=selector)
            return True
        except Exception as e:
            logger.error("Selector not found", selector=selector, error=str(e))
            return False
    
    async def click(self, selector: str) -> bool:
        """
        Click an element on the page.
        
        Args:
            selector: CSS selector of element to click
        
        Returns:
            True if click successful, False otherwise
        """
        if not self._page:
            return False
        
        try:
            await self._page.click(selector)
            logger.info("Clicked element", selector=selector)
            return True
        except Exception as e:
            logger.error("Click failed", selector=selector, error=str(e))
            return False
    
    async def fill(self, selector: str, text: str) -> bool:
        """
        Fill a form field with text.
        
        Args:
            selector: CSS selector of input field
            text: Text to fill
        
        Returns:
            True if fill successful, False otherwise
        """
        if not self._page:
            return False
        
        try:
            await self._page.fill(selector, text)
            logger.info("Filled input", selector=selector)
            return True
        except Exception as e:
            logger.error("Fill failed", selector=selector, error=str(e))
            return False
    
    async def get_title(self) -> Optional[str]:
        """Get the current page title."""
        if not self._page:
            return None
        return await self._page.title()
    
    async def get_url(self) -> Optional[str]:
        """Get the current page URL."""
        if not self._page:
            return None
        return self._page.url
    
    async def evaluate(self, expression: str) -> Any:
        """
        Execute JavaScript on the page.
        
        Args:
            expression: JavaScript expression to evaluate
        
        Returns:
            Result of the JavaScript expression
        """
        if not self._page:
            return None
        
        try:
            result = await self._page.evaluate(expression)
            return result
        except Exception as e:
            logger.error("JavaScript evaluation failed", error=str(e))
            return None
    
    async def get_content(self) -> Optional[str]:
        """Get the HTML content of the page."""
        if not self._page:
            return None
        return await self._page.content()
    
    @property
    def page(self) -> Optional[Page]:
        """Get the current page object."""
        return self._page
    
    @property
    def context(self) -> Optional[BrowserContext]:
        """Get the browser context."""
        return self._context
    
    async def close(self) -> None:
        """Close the browser and clean up resources."""
        try:
            if self._page:
                await self._page.close()
            if self._context:
                await self._context.close()
            if self._browser:
                await self._browser.close()
            if self._playwright:
                await self._playwright.stop()
            
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error("Error closing browser", error=str(e))
    
    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()

