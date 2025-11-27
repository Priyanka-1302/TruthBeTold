#!/usr/bin/env python3
"""
Development server that runs the Python backend with the React frontend.
This script handles both building the frontend and running the Flask API.
"""

import os
import sys
import subprocess
import threading
import time
import signal
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE_DIR)

def log(message: str, source: str = "runner"):
    formatted_time = datetime.now().strftime("%I:%M:%S %p")
    print(f"{formatted_time} [{source}] {message}")

def run_vite_dev():
    """Run Vite development server for hot reload."""
    log("Starting Vite development server...")
    env = os.environ.copy()
    env["VITE_API_URL"] = ""
    
    process = subprocess.Popen(
        ["npm", "run", "dev:frontend"],
        cwd=BASE_DIR,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    
    for line in process.stdout:
        log(line.strip(), "vite")
    
    return process

def run_flask_api():
    """Run Flask API server."""
    log("Starting Flask API server...")
    
    sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
    os.chdir(os.path.join(BASE_DIR, "backend"))
    
    from app import app
    from seed_data import seed_initial_data
    
    def delayed_seed():
        time.sleep(2)
        try:
            seed_initial_data()
        except Exception as e:
            log(f"Error seeding initial data: {e}")
    
    seed_thread = threading.Thread(target=delayed_seed)
    seed_thread.daemon = True
    seed_thread.start()
    
    port = int(os.environ.get('PORT', 5000))
    log(f"Flask API serving on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

def main():
    """Main entry point."""
    log("Starting TruthGuardAI development server...")
    
    run_flask_api()

if __name__ == "__main__":
    main()
