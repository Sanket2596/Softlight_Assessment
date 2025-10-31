"""
Quick test to verify all imports work correctly.
Run this to check if dependencies are installed properly.
"""
import sys
import os

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    os.system('chcp 65001 > nul 2>&1')
    sys.stdout.reconfigure(encoding='utf-8')

print("Testing imports...")
print("-" * 60)

# Test 1: Check Python version
print(f"[OK] Python version: {sys.version}")

# Test 2: Standard library imports
try:
    import asyncio
    import json
    from pathlib import Path
    print("[OK] Standard library imports")
except ImportError as e:
    print(f"[FAIL] Standard library import failed: {e}")
    sys.exit(1)

# Test 3: Third-party dependencies
errors = []

try:
    import playwright
    print("[OK] Playwright")
except ImportError as e:
    errors.append(f"Playwright: {e}")
    print("[FAIL] Playwright not installed")

try:
    from PIL import Image
    print("[OK] Pillow (PIL)")
except ImportError as e:
    errors.append(f"Pillow: {e}")
    print("[FAIL] Pillow not installed")

try:
    import pydantic
    print("[OK] Pydantic")
except ImportError as e:
    errors.append(f"Pydantic: {e}")
    print("[FAIL] Pydantic not installed")

try:
    import structlog
    print("[OK] Structlog")
except ImportError as e:
    errors.append(f"Structlog: {e}")
    print("[FAIL] Structlog not installed")

try:
    import aiohttp
    print("[OK] Aiohttp")
except ImportError as e:
    errors.append(f"Aiohttp: {e}")
    print("[FAIL] Aiohttp not installed")

# Test 4: Project imports
print("\nTesting project imports...")
try:
    from src.browser.navigator import BrowserNavigator
    print("[OK] BrowserNavigator")
except ImportError as e:
    errors.append(f"BrowserNavigator: {e}")
    print(f"[FAIL] BrowserNavigator import failed: {e}")

try:
    from src.browser.screenshot import ScreenshotCapture
    print("[OK] ScreenshotCapture")
except ImportError as e:
    errors.append(f"ScreenshotCapture: {e}")
    print(f"[FAIL] ScreenshotCapture import failed: {e}")

try:
    from src.task.parser import TaskParser
    print("[OK] TaskParser")
except ImportError as e:
    errors.append(f"TaskParser: {e}")
    print(f"[FAIL] TaskParser import failed: {e}")

try:
    from src.agents.agent_b import AgentB
    print("[OK] AgentB")
except ImportError as e:
    errors.append(f"AgentB: {e}")
    print(f"[FAIL] AgentB import failed: {e}")

# Summary
print("-" * 60)
if errors:
    print(f"\n[ERROR] {len(errors)} error(s) found:")
    for error in errors:
        print(f"  - {error}")
    print("\nTo fix, run:")
    print("  pip install -r requirements.txt")
    print("  playwright install chromium")
    sys.exit(1)
else:
    print("\n[SUCCESS] All imports successful!")
    print("\nYou're ready to run:")
    print("  python quickstart.py")
    print("  python demo.py")
    print("  python main.py")

