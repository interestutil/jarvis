"""Calendar Executor - Event Management"""

from pathlib import Path
from typing import Dict, Any
import sys
from datetime import datetime, timedelta
import re

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db


@register_executor("calendar")
def calendar_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute calendar commands"""
    action = intent.get("action", "")
    
    if action == "add_event":
        return _add_event(intent)
    elif action == "show_calendar":
        return _show_calendar(intent)
    else:
        return format_response(False, f"Unknown calendar action: {action}")


def _add_event(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Add calendar event"""
    event_name = intent.get("target", "")
    time_info = intent.get("time", "")
    
    if not event_name:
        return format_response(False, "Please specify event name")
    
    # Parse date/time
    event_date = _parse_date(time_info)
    event_time = _parse_time(time_info)
    
    try:
        db.add_calendar_event(event_name, event_date, event_time)
        return format_response(True, f"Added event: {event_name} on {event_date} at {event_time}")
    except Exception as e:
        logger.error(f"Calendar error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_calendar(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Show calendar events"""
    query = intent.get("target", "").lower()
    
    # Determine date
    if "today" in query:
        date = datetime.now().strftime('%Y-%m-%d')
    elif "tomorrow" in query:
        date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    else:
        date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        events = db.get_events_by_date(date)
        
        if not events:
            return format_response(True, f"No events found for {date}")
        
        message = f"Events for {date}:\n\n"
        for event in events:
            time_str = event.get('event_time', 'All day')
            message += f"• {event['event_name']} at {time_str}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Calendar query error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _parse_date(time_str: str) -> str:
    """Parse date from natural language"""
    time_str = time_str.lower()
    
    if "tomorrow" in time_str:
        return (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    elif "today" in time_str:
        return datetime.now().strftime('%Y-%m-%d')
    else:
        return datetime.now().strftime('%Y-%m-%d')


def _parse_time(time_str: str) -> str:
    """Parse time from natural language"""
    # Simple time parsing (can be enhanced)
    match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', time_str.lower())
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2)) if match.group(2) else 0
        period = match.group(3)
        
        if period == 'pm' and hour < 12:
            hour += 12
        elif period == 'am' and hour == 12:
            hour = 0
        
        return f"{hour:02d}:{minute:02d}"
    
    return "00:00"
