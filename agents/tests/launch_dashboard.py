import requests
import subprocess
import time
import os

def launch():
    # Check if already running on port 8088
    try:
        requests.get("http://localhost:8088/health", timeout=1)
        print("[*] WISMAS Test Canvas is already running.")
        return 
    except:
        pass

    print("[*] Starting Electron WISMAS Test Canvas Dashboard...")
    # Get the directory of this script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    viewer_main = os.path.join(current_dir, "viewer", "main.js")
    
    # Start electron in background
    subprocess.Popen([
        "npx", "electron", viewer_main, "--no-sandbox"
    ], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    
    print("[*] Dashboard launched. Access it via the desktop icon or localhost:8088")

if __name__ == "__main__":
    launch()
