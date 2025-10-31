"""
Tests for state management modules.
"""
import pytest
from src.state.detector import StateDetector
from src.state.capturer import StateCapturer
from src.browser.navigator import BrowserNavigator


@pytest.mark.asyncio
async def test_state_detection():
    """Test state detection functionality."""
    detector = StateDetector()
    
    async with BrowserNavigator(headless=True) as navigator:
        await navigator.navigate("https://example.com")
        
        state = await detector.capture_state(navigator.page)
        assert state is not None
        assert state.url is not None
        assert state.title is not None


@pytest.mark.asyncio
async def test_state_change_detection():
    """Test detecting state changes."""
    detector = StateDetector()
    
    async with BrowserNavigator(headless=True) as navigator:
        await navigator.navigate("https://example.com")
        await detector.capture_state(navigator.page)
        
        # Navigate to different page
        await navigator.navigate("https://example.org")
        change = await detector.detect_change(navigator.page)
        
        assert change is not None
        assert change.change_type == "navigation"


@pytest.mark.asyncio
async def test_state_snapshot():
    """Test state snapshot capture."""
    capturer = StateCapturer(save_directory="tests/data/states")
    
    async with BrowserNavigator(headless=True) as navigator:
        await navigator.navigate("https://example.com")
        
        snapshot = await capturer.capture_snapshot(
            navigator.page,
            include_html=True,
            include_screenshot=True
        )
        
        assert snapshot is not None
        assert snapshot.url is not None
        assert snapshot.html_path is not None

