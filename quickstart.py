"""
Quickstart script for the browser automation system.
Minimal example to get started quickly.
"""
import asyncio
import sys
import os
from src.agents.agent_b import AgentB
from src.utils.logger import setup_logger

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


async def quickstart():
    """Run a simple quickstart example."""
    # Setup logging
    setup_logger("INFO")
    
    print("\n" + "=" * 60)
    print("Browser Automation System - Quickstart")
    print("=" * 60 + "\n")
    
    # Create and start the agent
    print("Starting browser agent...")
    async with AgentB(headless=False, save_screenshots=True) as agent:
        print("[OK] Agent started\n")
        
        # Example 1: Simple navigation
        print("Example 1: Navigating to example.com")
        await agent.navigate("https://example.com")
        print("[OK] Navigation complete\n")
        
        await asyncio.sleep(2)
        
        # Example 2: Get page information
        print("Example 2: Getting page information")
        info = await agent.get_page_info()
        print(f"  Title: {info['title']}")
        print(f"  URL: {info['url']}")
        print("[OK] Page info retrieved\n")
        
        # Example 3: Take screenshot
        print("Example 3: Taking screenshot")
        screenshot_path = await agent.take_screenshot("quickstart_example.png")
        print(f"[OK] Screenshot saved: {screenshot_path}\n")
        
        await asyncio.sleep(1)
        
        # Example 4: Execute a natural language task
        print("Example 4: Executing a task from natural language")
        result = await agent.execute_task("Navigate to https://www.wikipedia.org")
        print(f"  Status: {result['status']}")
        print(f"  Task ID: {result['task_id']}")
        print("[OK] Task executed\n")
        
        await asyncio.sleep(2)
    
    print("=" * 60)
    print("Quickstart completed! Check the data/screenshots/ folder.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(quickstart())

