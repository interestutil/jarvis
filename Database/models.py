"""Database Models - Table Definitions"""

from typing import Optional
from datetime import datetime


class Project:
    """Project model"""
    def __init__(self, project_name: str, project_type: str, file_path: str, 
                 timestamp: Optional[str] = None):
        self.project_name = project_name
        self.project_type = project_type
        self.file_path = file_path
        self.timestamp = timestamp or datetime.now().isoformat()


class Message:
    """Message model"""
    def __init__(self, platform: str, contact_name: str, message_content: str,
                 status: str = "sent", timestamp: Optional[str] = None):
        self.platform = platform
        self.contact_name = contact_name
        self.message_content = message_content
        self.status = status
        self.timestamp = timestamp or datetime.now().isoformat()


class CalendarEvent:
    """Calendar event model"""
    def __init__(self, event_name: str, event_date: str, event_time: str = "00:00",
                 timestamp: Optional[str] = None):
        self.event_name = event_name
        self.event_date = event_date
        self.event_time = event_time
        self.timestamp = timestamp or datetime.now().isoformat()


class Alarm:
    """Alarm/reminder model"""
    def __init__(self, alarm_time: str, description: str, 
                 timestamp: Optional[str] = None, is_active: bool = True):
        self.alarm_time = alarm_time
        self.description = description
        self.timestamp = timestamp or datetime.now().isoformat()
        self.is_active = is_active
