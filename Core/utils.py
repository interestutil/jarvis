"""
Utils Module - Helper Functions and Logging
Provides logging, status printing, and common utilities
"""

import logging
import os
from datetime import datetime
from typing import Any, Optional


LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"{LOG_DIR}/jarvis_{datetime.now().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("Jarvis")


def _remove_emoji(text: str) -> str:
    """Remove emoji characters from text for logging"""
    import re
    # Remove common emoji patterns
    emoji_pattern = re.compile("["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map symbols
        u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub('', text).strip()


def print_status(message: str, status: str = "info") -> None:
    """
    Print formatted status messages to console.
    
    Args:
        message: Message to display
        status: Type of message (info, success, error, warning)
    """
    colors = {
        "info": "\033[94m",      # Blue
        "success": "\033[92m",   # Green
        "error": "\033[91m",     # Red
        "warning": "\033[93m",   # Yellow
        "reset": "\033[0m"       # Reset
    }
    
    prefix = {
        "info": "[INFO]",
        "success": "[✓]",
        "error": "[✗]",
        "warning": "[!]"
    }
    
    color = colors.get(status, colors["info"])
    pre = prefix.get(status, "[INFO]")
    
    print(f"{color}{pre} {message}{colors['reset']}")
    
    # Log without emojis to avoid encoding errors
    log_method = getattr(logger, status if status != "success" else "info")
    log_message = _remove_emoji(message)
    log_method(log_message)


def log_command(command: str, intent: dict, result: Optional[Any] = None) -> None:
    """
    Log command execution details.
    
    Args:
        command: Original user command
        intent: Parsed intent object
        result: Execution result
    """
    logger.info(f"Command: '{command}'")
    logger.info(f"Intent: {intent}")
    if result:
        logger.info(f"Result: {result}")


def sanitize_input(text: str) -> str:
    """
    Sanitize user input for security.
    
    Args:
        text: Raw user input
        
    Returns:
        Sanitized text
    """
    dangerous_chars = [";", "&", "|", "`", "$", "(", ")"]
    sanitized = text
    
    for char in dangerous_chars:
        if char in sanitized and not sanitized.startswith("system "):
            sanitized = sanitized.replace(char, "")
    
    return sanitized.strip()


def format_response(success: bool, message: str, data: Optional[dict] = None) -> dict:
    """
    Format executor response in standard structure.
    
    Args:
        success: Whether operation succeeded
        message: Response message
        data: Optional additional data
        
    Returns:
        Formatted response dictionary
    """
    response = {
        "success": success,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    
    if data:
        response["data"] = data
    
    return response


def get_project_root() -> str:
    """
    Get the root directory of the project.
    
    Returns:
        Absolute path to project root
    """
    current_file = os.path.abspath(__file__)
    core_dir = os.path.dirname(current_file)
    return os.path.dirname(core_dir)