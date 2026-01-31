"""Memory Executor - Natural Language Database Queries"""

from pathlib import Path
from typing import Dict, Any
import sys
from datetime import datetime, timedelta
import re

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db


@register_executor("memory")
def memory_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute memory query commands"""
    query_text = intent.get("target", "").lower()
    
    # Parse time period
    time_filter = _parse_time_period(query_text)
    
    # Route to handler
    if "create" in query_text or "project" in query_text:
        return _query_projects(query_text, time_filter)
    elif "message" in query_text or "sent" in query_text:
        return _query_messages(query_text, time_filter)
    elif "open" in query_text or "app" in query_text:
        return _query_apps(query_text, time_filter)
    elif "search" in query_text:
        return _query_searches(query_text, time_filter)
    elif "meeting" in query_text or "event" in query_text:
        return _query_events(query_text, time_filter)
    elif "alarm" in query_text or "remind" in query_text:
        return _query_alarms(query_text, time_filter)
    else:
        return _query_general(query_text, time_filter)


def _parse_time_period(query: str) -> str:
    """Parse time period and return SQL WHERE clause"""
    if "today" in query:
        return f"DATE(timestamp) = '{datetime.now().strftime('%Y-%m-%d')}'"
    elif "yesterday" in query:
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        return f"DATE(timestamp) = '{yesterday}'"
    elif "this week" in query or ("week" in query and "last" not in query):
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        return f"timestamp >= '{week_ago}'"
    elif "last week" in query:
        two_weeks_ago = (datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d')
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        return f"timestamp >= '{two_weeks_ago}' AND timestamp < '{week_ago}'"
    elif "this month" in query or ("month" in query and "last" not in query):
        return f"strftime('%Y-%m', timestamp) = strftime('%Y-%m', 'now')"
    elif "last month" in query:
        return f"strftime('%Y-%m', timestamp) = strftime('%Y-%m', date('now', '-1 month'))"
    else:
        # Check for "last X days"
        match = re.search(r'last\s+(\d+)\s+days?', query)
        if match:
            days = int(match.group(1))
            days_ago = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            return f"timestamp >= '{days_ago}'"
        return "1=1"  # No filter


def _query_projects(query: str, time_filter: str) -> Dict[str, Any]:
    """Query projects"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check for specific project type
            project_type = None
            for ptype in ["flutter", "dotnet", "react", "python", "node"]:
                if ptype in query:
                    project_type = ptype
                    break
            
            if project_type:
                cursor.execute(f"""
                    SELECT * FROM projects 
                    WHERE {time_filter} AND project_type = ?
                    ORDER BY timestamp DESC
                """, (project_type,))
            else:
                cursor.execute(f"""
                    SELECT * FROM projects 
                    WHERE {time_filter}
                    ORDER BY timestamp DESC
                """)
            
            results = [dict(row) for row in cursor.fetchall()]
            
            if not results:
                return format_response(True, "I couldn't find any projects matching your query.")
            
            message = f"Found {len(results)} project(s):\n\n"
            for proj in results:
                try:
                    ts = datetime.fromisoformat(proj['timestamp']).strftime('%B %d, %Y at %I:%M %p')
                except:
                    ts = proj['timestamp']
                message += f"• {proj['project_name']} ({proj['project_type']})\n"
                message += f"  Created: {ts}\n"
                message += f"  Location: {proj['file_path']}\n\n"
            
            return format_response(True, message)
    except Exception as e:
        logger.error(f"Project query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_messages(query: str, time_filter: str) -> Dict[str, Any]:
    """Query messages"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check for specific contact
            contact_match = re.search(r"to\s+(\w+)", query)
            
            if contact_match:
                contact = contact_match.group(1)
                cursor.execute(f"""
                    SELECT * FROM messages_sent 
                    WHERE {time_filter} AND contact_name LIKE ?
                    ORDER BY timestamp DESC
                """, (f"%{contact}%",))
            else:
                cursor.execute(f"""
                    SELECT * FROM messages_sent 
                    WHERE {time_filter}
                    ORDER BY timestamp DESC
                """)
            
            results = [dict(row) for row in cursor.fetchall()]
            
            if not results:
                return format_response(True, "I couldn't find any messages matching your query.")
            
            message = f"Found {len(results)} message(s):\n\n"
            for msg in results:
                try:
                    ts = datetime.fromisoformat(msg['timestamp']).strftime('%B %d, %Y at %I:%M %p')
                except:
                    ts = msg['timestamp']
                content = msg['message_content'][:50] + "..." if len(msg['message_content']) > 50 else msg['message_content']
                message += f"• To {msg['contact_name']} on {msg['platform']}\n"
                message += f"  Sent: {ts}\n"
                message += f"  Message: {content}\n\n"
            
            return format_response(True, message)
    except Exception as e:
        logger.error(f"Message query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_apps(query: str, time_filter: str) -> Dict[str, Any]:
    """Query opened apps"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check for "most used" or count
            if "most" in query or "how many" in query:
                cursor.execute(f"""
                    SELECT app_name, COUNT(*) as count 
                    FROM apps_opened 
                    WHERE {time_filter}
                    GROUP BY app_name 
                    ORDER BY count DESC
                    LIMIT 10
                """)
                results = [dict(row) for row in cursor.fetchall()]
                
                if not results:
                    return format_response(True, "No app usage found.")
                
                message = "Most used apps:\n\n"
                for app in results:
                    message += f"• {app['app_name']}: {app['count']} times\n"
                
                return format_response(True, message)
            else:
                cursor.execute(f"""
                    SELECT * FROM apps_opened 
                    WHERE {time_filter}
                    ORDER BY timestamp DESC
                    LIMIT 20
                """)
                results = [dict(row) for row in cursor.fetchall()]
                
                if not results:
                    return format_response(True, "No apps found.")
                
                message = f"Recently opened apps:\n\n"
                for app in results:
                    try:
                        ts = datetime.fromisoformat(app['timestamp']).strftime('%B %d at %I:%M %p')
                    except:
                        ts = app['timestamp']
                    message += f"• {app['app_name']} - {ts}\n"
                
                return format_response(True, message)
    except Exception as e:
        logger.error(f"App query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_searches(query: str, time_filter: str) -> Dict[str, Any]:
    """Query search history"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT * FROM searches 
                WHERE {time_filter}
                ORDER BY timestamp DESC
                LIMIT 20
            """)
            results = [dict(row) for row in cursor.fetchall()]
        
        if not results:
            return format_response(True, "No search history found.")
        
        message = "Recent searches:\n\n"
        for search in results[:10]:
            try:
                ts = datetime.fromisoformat(search['timestamp']).strftime('%B %d at %I:%M %p')
            except:
                ts = search['timestamp']
            message += f"• {search['query']} (on {search['search_engine']}) - {ts}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Search query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_events(query: str, time_filter: str) -> Dict[str, Any]:
    """Query calendar events"""
    try:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check for specific date
            if "tomorrow" in query:
                date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
                cursor.execute("""
                    SELECT * FROM calendar_events 
                    WHERE event_date = ?
                    ORDER BY event_time ASC
                """, (date,))
            elif "today" in query:
                date = datetime.now().strftime('%Y-%m-%d')
                cursor.execute("""
                    SELECT * FROM calendar_events 
                    WHERE event_date = ?
                    ORDER BY event_time ASC
                """, (date,))
            else:
                cursor.execute(f"""
                    SELECT * FROM calendar_events 
                    WHERE {time_filter}
                    ORDER BY event_date ASC, event_time ASC
                """)
            
            results = [dict(row) for row in cursor.fetchall()]
            
            if not results:
                return format_response(True, "I couldn't find any events matching your query.")
            
            message = f"Found {len(results)} event(s):\n\n"
            for event in results:
                time_str = event.get('event_time', 'All day')
                message += f"• {event['event_name']} on {event['event_date']} at {time_str}\n"
            
            return format_response(True, message)
    except Exception as e:
        logger.error(f"Event query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_alarms(query: str, time_filter: str) -> Dict[str, Any]:
    """Query alarms"""
    try:
        alarms = db.get_active_alarms()
        
        if not alarms:
            return format_response(True, "No active alarms found.")
        
        message = f"Found {len(alarms)} active alarm(s):\n\n"
        for alarm in alarms:
            message += f"• {alarm['description']} at {alarm['alarm_time']}\n"
        
        return format_response(True, message)
    except Exception as e:
        logger.error(f"Alarm query failed: {e}")
        return format_response(False, f"Error: {str(e)}")


def _query_general(query: str, time_filter: str) -> Dict[str, Any]:
    """General query - try to figure out what user wants"""
    return format_response(True, "I'm not sure what you're asking. Try:\n"
        "• 'what did I create yesterday?'\n"
        "• 'show me all flutter projects'\n"
        "• 'what apps did I use most?'\n"
        "• 'what did I search for today?'\n"
        "• 'what meetings do I have tomorrow?'")
