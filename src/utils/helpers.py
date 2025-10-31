"""
Helper utility functions.
"""
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


def format_timestamp(timestamp: str = None) -> str:
    """
    Format a timestamp string.
    
    Args:
        timestamp: ISO format timestamp or None for current time
    
    Returns:
        Formatted timestamp string
    """
    if timestamp:
        dt = datetime.fromisoformat(timestamp)
    else:
        dt = datetime.now()
    
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing invalid characters.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    # Limit length
    if len(filename) > 255:
        filename = filename[:255]
    
    return filename


def load_json(filepath: str) -> Dict[str, Any]:
    """
    Load JSON data from a file.
    
    Args:
        filepath: Path to JSON file
    
    Returns:
        Parsed JSON data as dictionary
    
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If file is not valid JSON
    """
    path = Path(filepath)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: str, indent: int = 2) -> None:
    """
    Save data to a JSON file.
    
    Args:
        data: Data to save
        filepath: Path to save to
        indent: JSON indentation level
    """
    path = Path(filepath)
    
    # Create directory if it doesn't exist
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, default=str)


def extract_domain(url: str) -> str:
    """
    Extract domain from URL.
    
    Args:
        url: Full URL
    
    Returns:
        Domain name
    """
    import re
    pattern = r'https?://([^/]+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    return url


def parse_selector(text: str) -> str:
    """
    Parse element description to CSS selector.
    
    Args:
        text: Element description
    
    Returns:
        CSS selector
    """
    # Simple heuristics - can be enhanced
    text_lower = text.lower()
    
    if 'button' in text_lower:
        return 'button'
    elif 'link' in text_lower or 'anchor' in text_lower:
        return 'a'
    elif 'input' in text_lower or 'field' in text_lower:
        return 'input'
    elif 'form' in text_lower:
        return 'form'
    else:
        return text  # Return as-is

