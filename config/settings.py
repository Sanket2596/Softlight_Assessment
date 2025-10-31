"""
Configuration settings for the browser automation system.
"""
import os
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class BrowserConfig(BaseModel):
    """Browser configuration settings."""
    headless: bool = False
    viewport_width: int = 1280
    viewport_height: int = 720
    timeout: int = 30000  # milliseconds
    slow_mo: int = 0  # milliseconds between actions
    user_agent: Optional[str] = None


class ScreenshotConfig(BaseModel):
    """Screenshot configuration settings."""
    format: str = "png"  # png or jpeg
    quality: int = 90  # for jpeg only
    full_page: bool = False
    save_directory: str = "data/screenshots"


class AIConfig(BaseModel):
    """AI model configuration settings."""
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    default_model: str = "gpt-4o"  # or "claude-3-5-sonnet-20241022"
    max_tokens: int = 4096
    temperature: float = 0.7


class SystemConfig(BaseModel):
    """System-wide configuration."""
    browser: BrowserConfig = BrowserConfig()
    screenshot: ScreenshotConfig = ScreenshotConfig()
    ai: AIConfig = AIConfig()
    log_level: str = "INFO"
    data_directory: str = "data"
    workflows_directory: str = "data/workflows"


# Global configuration instance
config = SystemConfig()

