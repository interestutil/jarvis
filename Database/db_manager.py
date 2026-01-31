"""Database Manager - SQLite Database Operations"""

import sqlite3
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

from .models import Project, Message, CalendarEvent, Alarm


class DatabaseManager:
    """Manages SQLite database operations"""
    
    def __init__(self, db_path: str = "data/jarvis.db"):
        """Initialize database connection"""
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    def _init_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Projects table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT NOT NULL,
                    project_type TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Messages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages_sent (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    platform TEXT NOT NULL,
                    contact_name TEXT NOT NULL,
                    message_content TEXT NOT NULL,
                    status TEXT DEFAULT 'sent',
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Apps opened table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS apps_opened (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    app_name TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Searches table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS searches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT NOT NULL,
                    search_engine TEXT DEFAULT 'google',
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Commands log table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS commands_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command_text TEXT NOT NULL,
                    intent_type TEXT NOT NULL,
                    success INTEGER DEFAULT 0,
                    response_message TEXT,
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Calendar events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS calendar_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_name TEXT NOT NULL,
                    event_date TEXT NOT NULL,
                    event_time TEXT DEFAULT '00:00',
                    timestamp TEXT NOT NULL
                )
            """)
            
            # Alarms table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alarms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alarm_time TEXT NOT NULL,
                    description TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    timestamp TEXT NOT NULL
                )
            """)
            
            conn.commit()
    
    # Project operations
    def add_project(self, project_name: str, project_type: str, file_path: str) -> bool:
        """Add a new project"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO projects (project_name, project_type, file_path, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (project_name, project_type, file_path, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding project: {e}")
            return False
    
    def get_projects(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all projects"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM projects ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Message operations
    def log_message(self, platform: str, contact_name: str, message_content: str, 
                   status: str = "sent") -> bool:
        """Log a sent message"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO messages_sent (platform, contact_name, message_content, status, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                """, (platform, contact_name, message_content, status, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error logging message: {e}")
            return False
    
    def get_messages(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all messages"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM messages_sent ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # App operations
    def log_app_opened(self, app_name: str) -> bool:
        """Log an opened app"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO apps_opened (app_name, timestamp)
                    VALUES (?, ?)
                """, (app_name, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error logging app: {e}")
            return False
    
    def get_apps_opened(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all opened apps"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM apps_opened ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Search operations
    def log_search(self, query: str, search_engine: str = "google") -> bool:
        """Log a search"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO searches (query, search_engine, timestamp)
                    VALUES (?, ?, ?)
                """, (query, search_engine, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error logging search: {e}")
            return False
    
    def get_search_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get search history"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM searches ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Command log operations
    def log_command(self, command_text: str, intent_type: str, success: bool, 
                   response_message: str = "") -> bool:
        """Log a command execution"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO commands_log (command_text, intent_type, success, response_message, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                """, (command_text, intent_type, int(success), response_message, 
                      datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error logging command: {e}")
            return False
    
    def get_command_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get command history"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM commands_log ORDER BY timestamp DESC LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Calendar operations
    def add_calendar_event(self, event_name: str, event_date: str, event_time: str = "00:00") -> bool:
        """Add a calendar event"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO calendar_events (event_name, event_date, event_time, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (event_name, event_date, event_time, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding calendar event: {e}")
            return False
    
    def get_events_by_date(self, date: str) -> List[Dict[str, Any]]:
        """Get events for a specific date"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM calendar_events 
                WHERE event_date = ? 
                ORDER BY event_time ASC
            """, (date,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_events(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all calendar events"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM calendar_events 
                ORDER BY event_date ASC, event_time ASC 
                LIMIT ?
            """, (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    # Alarm operations
    def add_alarm(self, alarm_time: str, description: str) -> bool:
        """Add an alarm/reminder"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO alarms (alarm_time, description, is_active, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (alarm_time, description, 1, datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding alarm: {e}")
            return False
    
    def get_active_alarms(self) -> List[Dict[str, Any]]:
        """Get all active alarms"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM alarms 
                WHERE is_active = 1 
                ORDER BY alarm_time ASC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def deactivate_alarm(self, alarm_id: int) -> bool:
        """Deactivate an alarm"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE alarms SET is_active = 0 WHERE id = ?
                """, (alarm_id,))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error deactivating alarm: {e}")
            return False


# Global database instance
db = DatabaseManager()
