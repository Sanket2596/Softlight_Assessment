"""
Main entry point for the browser automation system.
Run this script to start the interactive automation interface.
"""
import asyncio
import sys
from src.agents.agent_b import AgentB
from src.utils.logger import setup_logger


async def interactive_mode():
    """Run the agent in interactive mode."""
    print("\n" + "=" * 60)
    print("Browser Automation System - Interactive Mode")
    print("=" * 60)
    print("\nCommands:")
    print("  navigate <url>  - Navigate to a URL")
    print("  task <desc>     - Execute a task from description")
    print("  screenshot      - Take a screenshot")
    print("  info            - Get current page info")
    print("  quit            - Exit the program")
    print("=" * 60 + "\n")
    
    agent = AgentB(headless=False)
    await agent.start()
    
    try:
        while True:
            try:
                command = input("\n> ").strip()
                
                if not command:
                    continue
                
                if command.lower() in ['quit', 'exit', 'q']:
                    print("\nExiting...")
                    break
                
                parts = command.split(maxsplit=1)
                cmd = parts[0].lower()
                
                if cmd == 'navigate' and len(parts) > 1:
                    url = parts[1]
                    print(f"\nNavigating to {url}...")
                    success = await agent.navigate(url)
                    if success:
                        print("✓ Navigation successful")
                    else:
                        print("✗ Navigation failed")
                
                elif cmd == 'task' and len(parts) > 1:
                    task_desc = parts[1]
                    print(f"\nExecuting task: {task_desc}")
                    result = await agent.execute_task(task_desc)
                    print(f"Status: {result['status']}")
                    print(f"Summary: {result['summary']}")
                
                elif cmd == 'screenshot':
                    print("\nTaking screenshot...")
                    path = await agent.take_screenshot()
                    if path:
                        print(f"✓ Screenshot saved to: {path}")
                    else:
                        print("✗ Screenshot failed")
                
                elif cmd == 'info':
                    info = await agent.get_page_info()
                    if 'error' not in info:
                        print(f"\nPage Information:")
                        print(f"  Title: {info['title']}")
                        print(f"  URL: {info['url']}")
                    else:
                        print(f"✗ {info['error']}")
                
                else:
                    print("Unknown command. Type 'quit' to exit.")
            
            except KeyboardInterrupt:
                print("\n\nInterrupted. Type 'quit' to exit.")
            except Exception as e:
                print(f"Error: {e}")
    
    finally:
        await agent.close()


async def run_demo():
    """Run the demo script."""
    from demo import main as demo_main
    await demo_main()


def main():
    """Main entry point."""
    # Setup logging
    setup_logger("INFO")
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "demo":
            print("Running demo...")
            asyncio.run(run_demo())
        elif sys.argv[1] == "interactive":
            asyncio.run(interactive_mode())
        else:
            print(f"Unknown mode: {sys.argv[1]}")
            print("Usage: python main.py [demo|interactive]")
    else:
        # Default to interactive mode
        asyncio.run(interactive_mode())


if __name__ == "__main__":
    main()

