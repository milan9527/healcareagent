#!/usr/bin/env python3
"""
Stop all Smart Allergen Cartoonizer development services.
"""

import os
import signal
import psutil
from pathlib import Path

def stop_services_by_pids():
    """Stop services using saved PIDs."""
    pid_file = Path(__file__).parent / ".dev_pids"
    
    if not pid_file.exists():
        print("📝 No PID file found")
        return 0
    
    stopped_count = 0
    with open(pid_file, 'r') as f:
        for line in f:
            try:
                pid = int(line.strip())
                os.kill(pid, signal.SIGTERM)
                print(f"✅ Stopped process {pid}")
                stopped_count += 1
            except (ProcessLookupError, ValueError):
                print(f"⚠️  Process {pid} not found (already stopped)")
    
    # Remove PID file
    pid_file.unlink()
    return stopped_count

def stop_services_by_pattern():
    """Stop services by process name patterns."""
    patterns = [
        "python.*main.py",  # Patient agent
        "uvicorn.*main:app",  # Admin API
        "npm.*start",  # Frontend services
        "next.*dev"  # Next.js dev servers
    ]
    
    stopped_count = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            for pattern in patterns:
                if pattern in cmdline.lower():
                    print(f"✅ Stopping process {proc.info['pid']}: {cmdline[:80]}...")
                    proc.terminate()
                    stopped_count += 1
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    
    return stopped_count

def stop_services_by_port():
    """Stop services by port."""
    import subprocess
    
    ports = [8080, 8001, 3000, 3001]
    stopped_count = 0
    
    for port in ports:
        try:
            result = subprocess.run(
                ["lsof", "-ti", f":{port}"],
                capture_output=True,
                text=True
            )
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    try:
                        os.kill(int(pid), signal.SIGTERM)
                        print(f"✅ Stopped process {pid} on port {port}")
                        stopped_count += 1
                    except (ProcessLookupError, ValueError):
                        pass
        except FileNotFoundError:
            # lsof not available, skip
            pass
    
    return stopped_count

def main():
    """Stop all development services."""
    print("Smart Allergen Cartoonizer - Stop Services")
    print("=" * 60)
    
    total_stopped = 0
    
    # Method 1: Stop by saved PIDs
    print("🛑 Stopping services by PID file...")
    total_stopped += stop_services_by_pids()
    
    # Method 2: Stop by process patterns
    print("🛑 Stopping services by process patterns...")
    total_stopped += stop_services_by_pattern()
    
    # Method 3: Stop by ports
    print("🛑 Stopping services by ports...")
    total_stopped += stop_services_by_port()
    
    print("=" * 60)
    if total_stopped > 0:
        print(f"✅ Stopped {total_stopped} processes")
    else:
        print("✅ No services were running")
    
    print("🎉 All services stopped!")

if __name__ == "__main__":
    main()