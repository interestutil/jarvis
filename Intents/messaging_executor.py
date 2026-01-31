"""Messaging Executor - Instagram/WhatsApp Automation"""

from pathlib import Path
from typing import Dict, Any
import sys
import time

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db

# Import automation bots (will create these next)
try:
    from Automation.instagram_bot import send_instagram_message
    from Automation.whatsapp_bot import send_whatsapp_message
    AUTOMATION_AVAILABLE = True
except ImportError:
    AUTOMATION_AVAILABLE = False
    logger.warning("Automation modules not available")


@register_executor("messaging")
def messaging_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute messaging commands"""
    action = intent.get("action", "")
    
    if action == "send_message":
        return _send_message(intent)
    else:
        return format_response(False, f"Unknown messaging action: {action}")


def _send_message(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Send a message via specified platform"""
    
    if not AUTOMATION_AVAILABLE:
        return format_response(False, "Messaging automation not available. Install Selenium: pip install selenium webdriver-manager")
    
    contact = intent.get("contact", "")
    platform = intent.get("platform", "").lower()
    message = intent.get("message", "").strip()
    
    # Ask for message if not provided
    if not message:
        try:
            message = input(f"📝 Enter message to send to {contact} on {platform}: ").strip()
            if not message:
                return format_response(False, "Message cancelled or empty")
        except (EOFError, KeyboardInterrupt):
            return format_response(False, "Message input cancelled")
    
    logger.info(f"Sending message to {contact} on {platform}")
    
    try:
        print(f"Attempting to send message to {contact} on {platform}...")
        
        if platform in ["instagram", "insta", "ig"]:
            result = send_instagram_message(contact, message)
        elif platform in ["whatsapp", "wa"]:
            result = send_whatsapp_message(contact, message)
        else:
            return format_response(False, f"Unsupported platform: {platform}. Supported: whatsapp, instagram")
        
        if result:
            db.log_message(platform, contact, message, "sent")
            return format_response(True, f"Message sent to {contact} on {platform}")
        else:
            error_msg = f"Failed to send message to {contact} on {platform}. "
            error_msg += "Please check: 1) Browser automation is working, 2) You're logged in, 3) Contact name is correct"
            return format_response(False, error_msg)
            
    except Exception as e:
        logger.error(f"Messaging error: {e}", exc_info=True)
        return format_response(False, f"Error sending message: {str(e)}")
