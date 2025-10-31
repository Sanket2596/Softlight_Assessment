"""
Setup verification script.
Run this to verify that the installation is complete and correct.
"""
import sys
import os
from pathlib import Path


def check_python_version():
    """Check Python version."""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} (3.8+ required)")
        return False


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies...")
    
    dependencies = [
        ("playwright", "Playwright"),
        ("pydantic", "Pydantic"),
        ("structlog", "Structlog"),
        ("PIL", "Pillow"),
        ("aiohttp", "AIOHTTP"),
    ]
    
    all_installed = True
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} (not installed)")
            all_installed = False
    
    return all_installed


def check_playwright_browsers():
    """Check if Playwright browsers are installed."""
    print("\nChecking Playwright browsers...", end=" ")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("✓ Chromium browser installed")
                return True
            except Exception as e:
                print(f"✗ Chromium not installed or error: {e}")
                return False
    except Exception as e:
        print(f"✗ Error checking browsers: {e}")
        return False


def check_directory_structure():
    """Check if required directories exist."""
    print("\nChecking directory structure...")
    
    required_dirs = [
        "src",
        "src/browser",
        "src/task",
        "src/state",
        "src/agents",
        "src/utils",
        "tests",
        "config",
        "data",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists() and path.is_dir():
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ (not found)")
            all_exist = False
    
    return all_exist


def check_key_files():
    """Check if key files exist."""
    print("\nChecking key files...")
    
    key_files = [
        "requirements.txt",
        "README.md",
        "demo.py",
        "main.py",
        "src/browser/navigator.py",
        "src/browser/screenshot.py",
        "src/task/parser.py",
        "src/task/planner.py",
        "src/state/detector.py",
        "src/state/capturer.py",
        "src/agents/agent_b.py",
    ]
    
    all_exist = True
    for file_path in key_files:
        path = Path(file_path)
        if path.exists() and path.is_file():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} (not found)")
            all_exist = False
    
    return all_exist


def check_data_directories():
    """Check and create data directories if needed."""
    print("\nChecking/creating data directories...")
    
    data_dirs = [
        "data/screenshots",
        "data/states",
        "data/workflows",
    ]
    
    for dir_path in data_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  ✓ {dir_path}/")
        else:
            try:
                path.mkdir(parents=True, exist_ok=True)
                print(f"  ✓ {dir_path}/ (created)")
            except Exception as e:
                print(f"  ✗ {dir_path}/ (failed to create: {e})")
    
    return True


def run_simple_test():
    """Run a simple import test."""
    print("\nRunning simple import test...")
    
    try:
        from src.browser.navigator import BrowserNavigator
        from src.task.parser import TaskParser
        from src.agents.agent_b import AgentB
        print("  ✓ Core imports successful")
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False


def main():
    """Main verification function."""
    print("=" * 60)
    print("Browser Automation System - Setup Verification")
    print("=" * 60)
    
    results = []
    
    # Run checks
    results.append(("Python Version", check_python_version()))
    results.append(("Dependencies", check_dependencies()))
    results.append(("Directory Structure", check_directory_structure()))
    results.append(("Key Files", check_key_files()))
    results.append(("Data Directories", check_data_directories()))
    results.append(("Import Test", run_simple_test()))
    results.append(("Playwright Browsers", check_playwright_browsers()))
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for check_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{check_name:.<40} {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All checks passed! Setup is complete.")
        print("\nNext steps:")
        print("  1. Run: python quickstart.py")
        print("  2. Run: python demo.py")
        print("  3. Run: python main.py")
        print("  4. Run tests: pytest")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Install Playwright browsers: playwright install chromium")
        print("  - Check file/directory structure")
    
    print()
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

