"""
Tests for browser automation modules.
"""
import pytest
import asyncio
from src.browser.navigator import BrowserNavigator
from src.browser.screenshot import ScreenshotCapture


@pytest.mark.asyncio
async def test_browser_start():
    """Test browser initialization and startup."""
    navigator = BrowserNavigator(headless=True)
    await navigator.start()
    assert navigator.page is not None
    await navigator.close()


@pytest.mark.asyncio
async def test_navigation():
    """Test navigation to a URL."""
    async with BrowserNavigator(headless=True) as navigator:
        success = await navigator.navigate("https://example.com")
        assert success is True
        
        url = await navigator.get_url()
        assert "example.com" in url


@pytest.mark.asyncio
async def test_screenshot_capture():
    """Test screenshot capture functionality."""
    navigator = BrowserNavigator(headless=True)
    screenshot = ScreenshotCapture(save_directory="tests/data/screenshots")
    
    await navigator.start()
    await navigator.navigate("https://example.com")
    
    screenshot_path = await screenshot.capture(navigator.page)
    assert screenshot_path is not None
    
    await navigator.close()


@pytest.mark.asyncio
async def test_wait_for_load():
    """Test waiting for page to load."""
    async with BrowserNavigator(headless=True) as navigator:
        await navigator.navigate("https://example.com")
        success = await navigator.wait_for_load()
        assert success is True

