"""
Demo script for browser automation system.
Demonstrates basic usage of Agent B and the automation framework.
"""
import asyncio
from src.agents.agent_b import AgentB
from src.utils.logger import setup_logger


async def demo_basic_navigation():
    """Demonstrate basic navigation."""
    print("\n=== Demo: Basic Navigation ===\n")
    
    async with AgentB(headless=False) as agent:
        # Navigate to a website
        print("Navigating to example.com...")
        await agent.navigate("https://example.com")
        
        # Get page info
        info = await agent.get_page_info()
        print(f"Page Title: {info['title']}")
        print(f"Page URL: {info['url']}")
        
        # Take a screenshot
        print("\nTaking screenshot...")
        screenshot_path = await agent.take_screenshot("demo_example.png")
        print(f"Screenshot saved to: {screenshot_path}")
        
        # Wait a bit to see the result
        await asyncio.sleep(2)


async def demo_task_execution():
    """Demonstrate task execution from natural language."""
    print("\n=== Demo: Task Execution ===\n")
    
    async with AgentB(headless=False, save_screenshots=True) as agent:
        # Execute a task described in natural language
        task_description = "Navigate to https://www.wikipedia.org"
        
        print(f"Executing task: {task_description}")
        result = await agent.execute_task(task_description)
        
        print(f"\nTask ID: {result['task_id']}")
        print(f"Status: {result['status']}")
        print(f"Summary: {result['summary']}")
        
        # Wait to see the page
        await asyncio.sleep(3)


async def demo_multi_step_workflow():
    """Demonstrate multi-step workflow."""
    print("\n=== Demo: Multi-Step Workflow ===\n")
    
    async with AgentB(headless=False) as agent:
        # Step 1: Navigate
        print("Step 1: Navigating to example.com...")
        await agent.navigate("https://example.com")
        await asyncio.sleep(1)
        
        # Step 2: Take screenshot
        print("Step 2: Taking screenshot...")
        await agent.take_screenshot("workflow_step1.png")
        
        # Step 3: Get page info
        print("Step 3: Getting page information...")
        info = await agent.get_page_info()
        print(f"  - Title: {info['title']}")
        print(f"  - URL: {info['url']}")
        
        print("\nWorkflow completed!")
        await asyncio.sleep(2)


async def main():
    """Main demo function."""
    # Setup logging
    setup_logger("INFO")
    
    print("=" * 60)
    print("Browser Automation System - Demo")
    print("=" * 60)
    
    try:
        # Run demos
        await demo_basic_navigation()
        await demo_task_execution()
        await demo_multi_step_workflow()
        
        print("\n" + "=" * 60)
        print("Demo completed successfully!")
        print("=" * 60)
    
    except Exception as e:
        print(f"\nError during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

