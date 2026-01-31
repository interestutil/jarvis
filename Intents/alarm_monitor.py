"""Alarm Monitor - Background thread to check and trigger alarms"""

import threading
import time
from datetime import datetime
from Database.db_manager import db
from Core.utils import logger
import platform

# Windows-specific imports
if platform.system() == "Windows":
    try:
        import winsound
        WINSOUND_AVAILABLE = True
    except ImportError:
        WINSOUND_AVAILABLE = False
    
    try:
        from win10toast import ToastNotifier
        WINDOWS_NOTIFICATIONS_AVAILABLE = True
    except ImportError:
        WINDOWS_NOTIFICATIONS_AVAILABLE = False
        logger.warning("win10toast not available. Install with: pip install win10toast")
else:
    WINSOUND_AVAILABLE = False
    WINDOWS_NOTIFICATIONS_AVAILABLE = False


class AlarmMonitor:
    """Monitor and trigger alarms"""
    
    def __init__(self):
        self.running = False
        self.thread = None
        self.triggered_alarms = set()  # Track triggered alarms to avoid duplicates
    
    def start(self):
        """Start the alarm monitor thread"""
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("Alarm monitor started")
    
    def stop(self):
        """Stop the alarm monitor"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        logger.info("Alarm monitor stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                self._check_alarms()
                time.sleep(1)  # Check every second for more accurate timing
            except Exception as e:
                logger.error(f"Alarm monitor error: {e}")
                time.sleep(5)  # Wait longer on error
    
    def _check_alarms(self):
        """Check for alarms that should trigger"""
        try:
            alarms = db.get_active_alarms()
            now = datetime.now()
            
            for alarm in alarms:
                alarm_id = alarm['id']
                alarm_time_str = alarm['alarm_time']
                
                # Skip if already triggered
                if alarm_id in self.triggered_alarms:
                    continue
                
                try:
                    # Parse alarm time
                    alarm_time = datetime.strptime(alarm_time_str, "%Y-%m-%d %H:%M")
                    
                    # Check if alarm time has arrived (exact match or up to 5 seconds past)
                    time_diff = (now - alarm_time).total_seconds()
                    
                    # Only trigger if time has arrived (0 to 5 seconds past)
                    if 0 <= time_diff <= 5:
                        self._trigger_alarm(alarm)
                        self.triggered_alarms.add(alarm_id)
                        
                except ValueError:
                    logger.warning(f"Invalid alarm time format: {alarm_time_str}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error checking alarms: {e}")
    
    def _trigger_alarm(self, alarm):
        """Trigger an alarm with Windows notification and sound - only once"""
        description = alarm['description']
        alarm_time = alarm['alarm_time']
        
        logger.info(f"ALARM TRIGGERED: {description} at {alarm_time}")
        
        # Deactivate alarm FIRST to prevent multiple triggers
        try:
            db.deactivate_alarm(alarm['id'])
        except Exception as e:
            logger.error(f"Could not deactivate alarm: {e}")
        
        # Play Windows system sound
        if platform.system() == "Windows" and WINSOUND_AVAILABLE:
            try:
                # Play system alert sound multiple times
                for _ in range(3):
                    winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
                    winsound.Beep(1000, 500)  # 1000 Hz for 500ms
                    time.sleep(0.2)
            except Exception as e:
                logger.warning(f"Could not play alarm sound: {e}")
        
        # Show Windows notification
        if WINDOWS_NOTIFICATIONS_AVAILABLE and platform.system() == "Windows":
            try:
                toaster = ToastNotifier()
                toaster.show_toast(
                    "Jarvis Alarm",
                    f"{description}\nTime: {alarm_time}",
                    duration=10,
                    threaded=True
                )
            except Exception as e:
                logger.warning(f"Could not show notification: {e}")
        
        # Also print to console
        print(f"\n{'='*70}")
        print(f"ALARM: {description}")
        print(f"Time: {alarm_time}")
        print(f"{'='*70}\n")


# Global alarm monitor instance
_alarm_monitor = None

def get_alarm_monitor():
    """Get or create the global alarm monitor instance"""
    global _alarm_monitor
    if _alarm_monitor is None:
        _alarm_monitor = AlarmMonitor()
    return _alarm_monitor
