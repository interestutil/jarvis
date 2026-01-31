"""Alarm Executor - Reminders and Alarms"""

from pathlib import Path
from typing import Dict, Any
import sys
from datetime import datetime, timedelta
import re

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db
from Intents.alarm_monitor import get_alarm_monitor


@register_executor("alarm")
def alarm_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute alarm/reminder commands"""
    action = intent.get("action", "")
    
    if action == "set_alarm":
        return _set_alarm(intent)
    elif action == "show_alarms":
        return _show_alarms()
    else:
        return format_response(False, f"Unknown alarm action: {action}")


def _set_alarm(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Set an alarm/reminder"""
    description = intent.get("target", "")
    time_info = intent.get("time", "")
    
    if not description:
        return format_response(False, "Please specify what to remind you about")
    
    # Parse alarm time
    alarm_time = _parse_alarm_time(time_info)
    
    try:
        # Add to database
        db.add_alarm(alarm_time, description)
        
        # Ensure alarm monitor is running
        alarm_monitor = get_alarm_monitor()
        if not alarm_monitor.running:
            alarm_monitor.start()
        
        return format_response(True, f"Alarm set for {alarm_time}: {description}")
    except Exception as e:
        logger.error(f"Alarm error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_alarms() -> Dict[str, Any]:
    """Show active alarms"""
    try:
        alarms = db.get_active_alarms()
        
        if not alarms:
            return format_response(True, "No active alarms")
        
        message = "Active alarms:\n\n"
        for alarm in alarms:
            message += f"• {alarm['description']} at {alarm['alarm_time']}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Alarm query error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _parse_alarm_time(time_str: str) -> str:
    """Parse alarm time from natural language"""
    time_str = time_str.lower()
    now = datetime.now()
    
    # "in X hours/minutes" or "in X mins"
    if "in" in time_str:
        # Check for minutes first (more specific)
        minute_match = re.search(r'(\d+)\s*(?:minute|min|mins)', time_str)
        if minute_match:
            minutes = int(minute_match.group(1))
            alarm_time = now + timedelta(minutes=minutes)
            return alarm_time.strftime("%Y-%m-%d %H:%M")
        
        # Check for hours
        hour_match = re.search(r'(\d+)\s*(?:hour|hr|hrs)', time_str)
        if hour_match:
            hours = int(hour_match.group(1))
            alarm_time = now + timedelta(hours=hours)
            return alarm_time.strftime("%Y-%m-%d %H:%M")
    
    # "tomorrow at 7am" or "tomorrow at 7:30pm"
    if "tomorrow" in time_str:
        tomorrow = now + timedelta(days=1)
        time_match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', time_str)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            period = time_match.group(3)
            
            if period == 'pm' and hour < 12:
                hour += 12
            elif period == 'am' and hour == 12:
                hour = 0
            
            return tomorrow.replace(hour=hour, minute=minute).strftime("%Y-%m-%d %H:%M")
    
    # "at 7pm" or "at 7:30pm" (today)
    if "at" in time_str:
        time_match = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', time_str)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2)) if time_match.group(2) else 0
            period = time_match.group(3)
            
            if period == 'pm' and hour < 12:
                hour += 12
            elif period == 'am' and hour == 12:
                hour = 0
            
            alarm_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            # If time has passed today, schedule for tomorrow
            if alarm_time < now:
                alarm_time += timedelta(days=1)
            return alarm_time.strftime("%Y-%m-%d %H:%M")
    
    # Default: 1 hour from now
    return (now + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")
