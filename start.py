#!/usr/bin/env python3
"""
Simple start script for Smart Allergen Cartoonizer frontends
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def kill_existing_processes():
    """Kill existing processes on ports 3000 and 3001"""
    for port in [3000, 3001]:
        try:
            result = subprocess.run(['lsof', '-ti', f':{port}'], 
                                  capture_output=True, text=True)
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    if pid:
                        subprocess.run(['kill', '-9', pid], check=False)
                        print(f"Killed process {pid} on port {port}")
        except:
            pass

def start_frontend():
    """Start patient frontend on port 3000"""
    print("Starting Patient Frontend on port 3000...")
    subprocess.Popen(
        ['npm', 'run', 'dev', '--', '--port', '3000'],
        cwd='frontend/patient-app'
    )

def start_admin():
    """Start admin dashboard on port 3001"""
    print("Starting Admin Dashboard on port 3001...")
    subprocess.Popen(
        ['npm', 'run', 'dev', '--', '--port', '3001'],
        cwd='frontend/admin-dashboard'
    )

def main():
    # Check if we're in the right directory
    if not Path('frontend/patient-app').exists():
        print("Error: Run this from the smart-allergen-cartoonizer directory")
        sys.exit(1)
    
    # Kill existing processes
    kill_existing_processes()
    time.sleep(2)
    
    # Start services
    start_frontend()
    start_admin()
    
    print("\n✅ Services started:")
    print("🌐 Patient Frontend:  http://localhost:3000")
    print("🔧 Admin Dashboard:   http://localhost:3001")
    print("\nPress Ctrl+C to stop")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping services...")

if __name__ == "__main__":
    main()