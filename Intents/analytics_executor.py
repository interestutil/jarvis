"""Analytics Executor - Statistics and History"""

from pathlib import Path
from typing import Dict, Any
import sys
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db


@register_executor("analytics")
def analytics_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute analytics commands"""
    action = intent.get("action", "")
    
    if action == "show_stats":
        return _show_stats()
    elif action == "search_history":
        return _show_search_history()
    elif action == "message_history":
        return _show_message_history()
    elif action == "project_history":
        return _show_project_history()
    elif action == "command_history":
        return _show_command_history()
    else:
        return format_response(False, f"Unknown analytics action: {action}")


def _show_stats() -> Dict[str, Any]:
    """Show overall statistics"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get counts
            cursor.execute("SELECT COUNT(*) FROM projects")
            project_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM messages_sent")
            message_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM apps_opened")
            app_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM searches")
            search_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM commands_log")
            command_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM calendar_events")
            event_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM alarms WHERE is_active = 1")
            alarm_count = cursor.fetchone()[0]
            
            message = "📊 Jarvis Statistics\n\n"
            message += f"• Projects created: {project_count}\n"
            message += f"• Messages sent: {message_count}\n"
            message += f"• Apps opened: {app_count}\n"
            message += f"• Searches performed: {search_count}\n"
            message += f"• Commands executed: {command_count}\n"
            message += f"• Calendar events: {event_count}\n"
            message += f"• Active alarms: {alarm_count}\n"
            
            return format_response(True, message)
    except Exception as e:
        logger.error(f"Stats error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_search_history() -> Dict[str, Any]:
    """Show search history"""
    try:
        searches = db.get_search_history(20)
        
        if not searches:
            return format_response(True, "No search history found.")
        
        message = "🔍 Recent Searches:\n\n"
        for search in searches:
            try:
                ts = datetime.fromisoformat(search['timestamp']).strftime('%Y-%m-%d %H:%M')
            except:
                ts = search['timestamp']
            message += f"• {search['query']} ({search['search_engine']}) - {ts}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Search history error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_message_history() -> Dict[str, Any]:
    """Show message history"""
    try:
        messages = db.get_messages(20)
        
        if not messages:
            return format_response(True, "No message history found.")
        
        message = "💬 Recent Messages:\n\n"
        for msg in messages:
            try:
                ts = datetime.fromisoformat(msg['timestamp']).strftime('%Y-%m-%d %H:%M')
            except:
                ts = msg['timestamp']
            content = msg['message_content'][:30] + "..." if len(msg['message_content']) > 30 else msg['message_content']
            message += f"• To {msg['contact_name']} on {msg['platform']}: {content} - {ts}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Message history error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_project_history() -> Dict[str, Any]:
    """Show project history"""
    try:
        projects = db.get_projects(20)
        
        if not projects:
            return format_response(True, "No project history found.")
        
        message = "📁 Recent Projects:\n\n"
        for proj in projects:
            try:
                ts = datetime.fromisoformat(proj['timestamp']).strftime('%Y-%m-%d %H:%M')
            except:
                ts = proj['timestamp']
            message += f"• {proj['project_name']} ({proj['project_type']}) - {ts}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Project history error: {e}")
        return format_response(False, f"Error: {str(e)}")


def _show_command_history() -> Dict[str, Any]:
    """Show command history"""
    try:
        commands = db.get_command_history(20)
        
        if not commands:
            return format_response(True, "No command history found.")
        
        message = "📜 Recent Commands:\n\n"
        for cmd in commands:
            try:
                ts = datetime.fromisoformat(cmd['timestamp']).strftime('%Y-%m-%d %H:%M')
            except:
                ts = cmd['timestamp']
            status = "✓" if cmd['success'] else "✗"
            message += f"• {status} {cmd['command_text']} - {ts}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Command history error: {e}")
        return format_response(False, f"Error: {str(e)}")
