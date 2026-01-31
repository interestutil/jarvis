"""Jarvis - Main Entry Point"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from Core.brain import parse_intent, enhance_intent
from Core.executor_registry import execute_intent
from Core.utils import print_status, logger
from Database.db_manager import db
from Intents.alarm_monitor import get_alarm_monitor

# Import ALL executors to register them
from Intents.dynamic_executor import dynamic_executor
from Intents.project_executor import project_executor
from Intents.analytics_executor import analytics_executor
from Intents.memory_executor import memory_executor
from Intents.messaging_executor import messaging_executor
from Intents.calendar_executor import calendar_executor
from Intents.alarm_executor import alarm_executor


def log_to_db(command_text: str, intent: dict, success: bool, response_message: str = ""):
    """Log command to database"""
    try:
        db.log_command(command_text, intent.get("type", "unknown"), success, response_message)
    except Exception as e:
        logger.error(f"Failed to log command: {e}")


def display_welcome():
    """Display welcome message"""
    print("\n" + "=" * 70)
    print("🤖  JARVIS - Just A Rather Very Intelligent System")
    print("=" * 70)
    print("\n📋 Available Commands:")
    print("\n🔹 Apps & Search:")
    print("  • open <app>                    - Open applications")
    print("  • search <query>                - Search the web")
    print("\n🔹 Projects:")
    print("  • create <type> project <name>  - Create projects (Flutter/React/etc)")
    print("\n🔹 Messaging:")
    print("  • message <name> on <platform> - Send messages (Instagram/WhatsApp)")
    print("\n🔹 Calendar & Alarms:")
    print("  • add <event> tomorrow at 3pm   - Add calendar event")
    print("  • remind me to <task> in 2h     - Set reminder")
    print("  • show calendar                 - View events")
    print("\n🔹 Memory & Analytics:")
    print("  • what did I create yesterday?  - Query past activities")
    print("  • stats                         - View usage statistics")
    print("  • history                       - View command history")
    print("\n🔹 System:")
    print("  • exit/quit                     - Exit Jarvis")
    print("\n" + "=" * 70 + "\n")


def main():
    """Main CLI loop"""
    display_welcome()
    
    # Start alarm monitor
    alarm_monitor = get_alarm_monitor()
    alarm_monitor.start()
    
    logger.info("Jarvis started - ALL systems loaded")
    print_status("All systems initialized. How can I help you today?", "success")
    
    try:
        while True:
            try:
                command_text = input("\n🎤 >> ").strip()
                
                if not command_text:
                    continue
                
                intent = parse_intent(command_text)
                intent = enhance_intent(intent)
                
                if intent["type"] == "exit":
                    print_status("Shutting down Jarvis. Goodbye!", "success")
                    alarm_monitor.stop()
                    logger.info("Jarvis shutdown by user")
                    break
                
                print_status(f"Processing: {command_text}", "info")
                response = execute_intent(intent)
                
                if response.get("success"):
                    print_status(response.get("message", "Done"), "success")
                else:
                    print_status(response.get("message", "Failed"), "error")
                
                log_to_db(command_text, intent, response.get("success", False), response.get("message", ""))
                
            except KeyboardInterrupt:
                print("\n")
                print_status("Interrupted. Use 'exit' to quit properly.", "warning")
                continue
                
            except Exception as e:
                logger.error(f"Error: {e}", exc_info=True)
                print_status(f"Error: {str(e)}", "error")
    finally:
        # Ensure alarm monitor stops on exit
        alarm_monitor.stop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.critical(f"Critical error: {e}", exc_info=True)
        print_status(f"Critical error: {str(e)}", "error")
        sys.exit(1)
