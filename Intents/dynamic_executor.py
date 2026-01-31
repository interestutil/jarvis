"""Dynamic Executor - App Opening, Web Search, System Commands"""

from pathlib import Path
from typing import Dict, Any
import sys
import subprocess
import webbrowser
import os
import platform

sys.path.append(str(Path(__file__).parent.parent))

from Core.executor_registry import register_executor
from Core.utils import format_response, logger
from Database.db_manager import db


@register_executor("dynamic")
def dynamic_executor(intent: Dict[str, Any]) -> Dict[str, Any]:
    """Execute dynamic commands (open apps, search, system commands)"""
    action = intent.get("action", "")
    target = intent.get("target", "")
    
    if action == "open":
        return _open_app(target)
    elif action == "search":
        search_engine = intent.get("search_engine", "google")
        return _search_web(target, search_engine)
    elif action == "create_folder":
        return _create_folder(target)
    elif action == "system":
        return _system_command(target)
    elif action == "run":
        return _run_command(target)
    else:
        return format_response(False, f"Unknown dynamic action: {action}")


def _open_app(app_name: str) -> Dict[str, Any]:
    """Open an application"""
    try:
        app_name_lower = app_name.lower()
        
        # Map common app names to commands
        app_commands = {
            "vscode": "code",
            "visual studio code": "code",
            "chrome": "chrome",
            "firefox": "firefox",
            "notepad": "notepad",
            "calculator": "calc",
            "paint": "mspaint",
            "explorer": "explorer",
            "cmd": "cmd",
            "powershell": "powershell",
            "python": "python",
        }
        
        # Try to find the app
        command = app_commands.get(app_name_lower, app_name)
        
        if platform.system() == "Windows":
            # Try to open with start command
            subprocess.Popen(f'start {command}', shell=True)
        else:
            # Linux/Mac
            subprocess.Popen([command])
        
        db.log_app_opened(app_name)
        return format_response(True, f"Opened {app_name}")
        
    except Exception as e:
        logger.error(f"Error opening app: {e}")
        return format_response(False, f"Could not open {app_name}: {str(e)}")


def _search_web(query: str, search_engine: str = "google") -> Dict[str, Any]:
    """Search the web"""
    try:
        search_urls = {
            "google": f"https://www.google.com/search?q={query.replace(' ', '+')}",
            "youtube": f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}",
            "bing": f"https://www.bing.com/search?q={query.replace(' ', '+')}",
            "duckduckgo": f"https://duckduckgo.com/?q={query.replace(' ', '+')}"
        }
        
        url = search_urls.get(search_engine.lower(), search_urls["google"])
        webbrowser.open(url)
        
        db.log_search(query, search_engine)
        return format_response(True, f"Searching {search_engine} for: {query}")
        
    except Exception as e:
        logger.error(f"Error searching: {e}")
        return format_response(False, f"Search failed: {str(e)}")


def _create_folder(folder_name: str) -> Dict[str, Any]:
    """Create a folder"""
    try:
        folder_path = os.path.join(os.getcwd(), folder_name)
        os.makedirs(folder_path, exist_ok=True)
        return format_response(True, f"Created folder: {folder_path}")
    except Exception as e:
        logger.error(f"Error creating folder: {e}")
        return format_response(False, f"Could not create folder: {str(e)}")


def _system_command(command: str) -> Dict[str, Any]:
    """Execute system command"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout if result.stdout else result.stderr
        return format_response(True, f"Command output:\n{output}")
    except subprocess.TimeoutExpired:
        return format_response(False, "Command timed out")
    except Exception as e:
        logger.error(f"System command error: {e}")
        return format_response(False, f"Command failed: {str(e)}")


def _run_command(command: str) -> Dict[str, Any]:
    """Run a command"""
    return _system_command(command)
