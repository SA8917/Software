import threading
import time
import os
import sys
import traceback
from KavachApp.ai_core.main_ai import start_all_cameras
from KavachApp.server.app import app, socketio
from KavachApp.gui import main_gui

# Ensure current dir is project root
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def run_flask():
    try:
        print("[INFO] Starting Flask server...")
        socketio.run(app, host="0.0.0.0", port=5000, debug=False, allow_unsafe_werkzeug=True)
    except Exception as e:
        print("[ERROR] Flask server failed to start.")
        traceback.print_exc()

def run_ai():
    try:
        print("[INFO] Starting AI camera processor...")
        start_all_cameras()
    except Exception as e:
        print("[ERROR] AI system failed.")
        traceback.print_exc()

def run_gui():
    try:
        print("[INFO] Launching GUI...")
        main_gui.main()
    except Exception as e:
        print("[ERROR] GUI failed.")
        traceback.print_exc()

if __name__ == "__main__":
    try:
        # Start Flask and AI in
        threading.Thread(target=run_ai, daemon=True).start()
        threading.Thread(target=run_flask, daemon=True).start()
        time.sleep(2)  # Let backend settle
        run_gui()

    except KeyboardInterrupt:
        print("[INFO] Shutting down Kavach...")
        sys.exit(0)

    