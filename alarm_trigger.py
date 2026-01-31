import winsound
import platform
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

try:
    from win10toast import ToastNotifier
    toaster = ToastNotifier()
    toaster.show_toast(
        "Jarvis Alarm",
        "test",
        duration=10,
        threaded=True
    )
except:
    pass

# Play alarm sound
if platform.system() == "Windows":
    try:
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        winsound.Beep(1000, 500)
        winsound.Beep(1000, 500)
        winsound.Beep(1000, 500)
    except:
        pass

print("ALARM: test")
