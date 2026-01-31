import subprocess
import shutil
import os

def open_url(url):
    # Try Firefox first
    firefox = shutil.which("firefox") or shutil.which("firefox.exe")
    if firefox:
        subprocess.Popen([firefox, url])
        return

    # Fallback: try Chrome
    chrome = shutil.which("chrome") or shutil.which("chrome.exe")
    if chrome:
        subprocess.Popen([chrome, url])
        return

    # Fallback: Edge
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if os.path.exists(edge_path):
        subprocess.Popen([edge_path, url])
        return

    # Last resort fallback
    import webbrowser
    webbrowser.open(url)
