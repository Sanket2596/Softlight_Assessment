"""
Screenshot capture module.
Handles capturing, saving, and processing screenshots.
"""
import os
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from playwright.async_api import Page
from PIL import Image
import io
import structlog

logger = structlog.get_logger()


class ScreenshotCapture:
    """Handles screenshot capture and processing."""
    
    def __init__(self, save_directory: str = "data/screenshots", 
                 format: str = "png", quality: int = 90):
        """
        Initialize screenshot capture.
        
        Args:
            save_directory: Directory to save screenshots
            format: Image format ('png' or 'jpeg')
            quality: Image quality for JPEG (1-100)
        """
        self.save_directory = Path(save_directory)
        self.format = format.lower()
        self.quality = quality
        
        # Create directory if it doesn't exist
        self.save_directory.mkdir(parents=True, exist_ok=True)
        
        logger.info("ScreenshotCapture initialized", 
                   save_directory=str(self.save_directory),
                   format=self.format)
    
    def _generate_filename(self, prefix: str = "screenshot") -> str:
        """
        Generate a unique filename for a screenshot.
        
        Args:
            prefix: Filename prefix
        
        Returns:
            Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return f"{prefix}_{timestamp}.{self.format}"
    
    async def capture(self, page: Page, full_page: bool = False, 
                     filename: Optional[str] = None) -> Optional[str]:
        """
        Capture a screenshot of the current page.
        
        Args:
            page: Playwright page object
            full_page: Capture full scrollable page
            filename: Custom filename (auto-generated if None)
        
        Returns:
            Path to saved screenshot or None if failed
        """
        if not page:
            logger.error("No page provided for screenshot")
            return None
        
        try:
            if filename is None:
                filename = self._generate_filename()
            
            filepath = self.save_directory / filename
            
            screenshot_options = {
                "path": str(filepath),
                "full_page": full_page,
                "type": self.format
            }
            
            if self.format == "jpeg":
                screenshot_options["quality"] = self.quality
            
            await page.screenshot(**screenshot_options)
            
            logger.info("Screenshot captured", 
                       filepath=str(filepath), 
                       full_page=full_page)
            return str(filepath)
        
        except Exception as e:
            logger.error("Screenshot capture failed", error=str(e))
            return None
    
    async def capture_element(self, page: Page, selector: str, 
                              filename: Optional[str] = None) -> Optional[str]:
        """
        Capture a screenshot of a specific element.
        
        Args:
            page: Playwright page object
            selector: CSS selector of element to capture
            filename: Custom filename (auto-generated if None)
        
        Returns:
            Path to saved screenshot or None if failed
        """
        if not page:
            logger.error("No page provided for element screenshot")
            return None
        
        try:
            element = await page.query_selector(selector)
            if not element:
                logger.error("Element not found", selector=selector)
                return None
            
            if filename is None:
                filename = self._generate_filename(prefix="element")
            
            filepath = self.save_directory / filename
            
            screenshot_options = {
                "path": str(filepath),
                "type": self.format
            }
            
            if self.format == "jpeg":
                screenshot_options["quality"] = self.quality
            
            await element.screenshot(**screenshot_options)
            
            logger.info("Element screenshot captured", 
                       filepath=str(filepath), 
                       selector=selector)
            return str(filepath)
        
        except Exception as e:
            logger.error("Element screenshot failed", 
                        selector=selector, 
                        error=str(e))
            return None
    
    async def capture_bytes(self, page: Page, full_page: bool = False) -> Optional[bytes]:
        """
        Capture a screenshot and return as bytes without saving.
        
        Args:
            page: Playwright page object
            full_page: Capture full scrollable page
        
        Returns:
            Screenshot as bytes or None if failed
        """
        if not page:
            logger.error("No page provided for screenshot")
            return None
        
        try:
            screenshot_options = {
                "full_page": full_page,
                "type": self.format
            }
            
            if self.format == "jpeg":
                screenshot_options["quality"] = self.quality
            
            screenshot_bytes = await page.screenshot(**screenshot_options)
            
            logger.info("Screenshot captured as bytes", full_page=full_page)
            return screenshot_bytes
        
        except Exception as e:
            logger.error("Screenshot capture failed", error=str(e))
            return None
    
    def process_screenshot(self, filepath: str, 
                          resize: Optional[tuple] = None,
                          crop: Optional[tuple] = None) -> bool:
        """
        Process a saved screenshot (resize, crop, etc.).
        
        Args:
            filepath: Path to screenshot file
            resize: Tuple of (width, height) to resize to
            crop: Tuple of (left, top, right, bottom) to crop to
        
        Returns:
            True if processing successful, False otherwise
        """
        try:
            with Image.open(filepath) as img:
                if crop:
                    img = img.crop(crop)
                    logger.info("Screenshot cropped", crop=crop)
                
                if resize:
                    img = img.resize(resize, Image.Resampling.LANCZOS)
                    logger.info("Screenshot resized", size=resize)
                
                # Save back to file
                save_kwargs = {}
                if self.format == "jpeg":
                    save_kwargs["quality"] = self.quality
                
                img.save(filepath, **save_kwargs)
                
            logger.info("Screenshot processed successfully", filepath=filepath)
            return True
        
        except Exception as e:
            logger.error("Screenshot processing failed", 
                        filepath=filepath, 
                        error=str(e))
            return False
    
    def get_screenshot_info(self, filepath: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a screenshot file.
        
        Args:
            filepath: Path to screenshot file
        
        Returns:
            Dictionary with screenshot information or None if failed
        """
        try:
            with Image.open(filepath) as img:
                info = {
                    "filepath": filepath,
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "width": img.width,
                    "height": img.height
                }
                return info
        
        except Exception as e:
            logger.error("Failed to get screenshot info", 
                        filepath=filepath, 
                        error=str(e))
            return None
    
    def list_screenshots(self) -> list:
        """
        List all screenshots in the save directory.
        
        Returns:
            List of screenshot file paths
        """
        screenshots = []
        for ext in ['png', 'jpg', 'jpeg']:
            screenshots.extend(self.save_directory.glob(f"*.{ext}"))
        
        return sorted([str(s) for s in screenshots])

