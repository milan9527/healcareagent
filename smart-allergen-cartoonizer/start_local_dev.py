#!/usr/bin/env python3
"""
Start the Smart Allergen Cartoonizer development environment.
"""

import os
import sys
import subprocess
import time
import signal
import psutil
from pathlib import Path

def kill_existing_services():
    """Kill any existing services on the required ports."""
    print("🔄 Stopping existing services...")
    
    # Kill processes by name patterns
    patterns = [
        "python.*main.py",  # Patient agent
        "uvicorn.*main:app",  # Admin API
        "npm.*start",  # Frontend services
        "next.*dev"  # Next.js dev servers
    ]
    
    killed_count = 0
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = ' '.join(proc.info['cmdline'] or [])
            for pattern in patterns:
                if pattern in cmdline.lower():
                    print(f"  Killing process {proc.info['pid']}: {cmdline[:80]}...")
                    proc.kill()
                    killed_count += 1
                    break
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    
    # Also kill by port
    ports_to_kill = [8080, 8001, 3000, 3001]
    for port in ports_to_kill:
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
                        print(f"  Killed process {pid} on port {port}")
                        killed_count += 1
                    except (ProcessLookupError, ValueError):
                        pass
        except FileNotFoundError:
            # lsof not available, skip
            pass
    
    if killed_count > 0:
        print(f"✅ Stopped {killed_count} existing processes")
        time.sleep(2)  # Wait for processes to fully stop
    else:
        print("✅ No existing services to stop")

def start_patient_agent():
    """Start the patient agent in background."""
    print("🚀 Starting Patient Agent on port 8080...")
    
    # Set up environment
    env = os.environ.copy()
    env['PYTHONPATH'] = str(Path(__file__).parent)
    env['AWS_REGION'] = 'us-west-2'
    env['ENVIRONMENT'] = 'local'
    env['PORT'] = '8080'
    
    # Change to agent directory
    agent_dir = Path(__file__).parent / "agents" / "patient-agent"
    
    try:
        # Start the agent in background
        process = subprocess.Popen(
            [sys.executable, "src/main.py"],
            cwd=agent_dir,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True  # Detach from parent
        )
        
        print(f"✅ Patient Agent started (PID: {process.pid})")
        
        # Wait and verify it's running
        time.sleep(3)
        if process.poll() is None:
            print("✅ Patient Agent is running successfully")
            return process.pid
        else:
            print("❌ Patient Agent failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Failed to start Patient Agent: {e}")
        return None

def start_admin_api():
    """Start the admin API in background."""
    print("🚀 Starting Admin API on port 8001...")
    
    # Set up environment
    env = os.environ.copy()
    env['PYTHONPATH'] = str(Path(__file__).parent)
    env['AWS_REGION'] = 'us-west-2'
    env['ENVIRONMENT'] = 'local'
    
    # Change to admin API directory
    api_dir = Path(__file__).parent / "admin-api"
    
    try:
        # Start the API in background
        process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001", "--reload"],
            cwd=api_dir,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True  # Detach from parent
        )
        
        print(f"✅ Admin API started (PID: {process.pid})")
        
        # Wait and verify it's running
        time.sleep(3)
        if process.poll() is None:
            print("✅ Admin API is running successfully")
            return process.pid
        else:
            print("❌ Admin API failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Failed to start Admin API: {e}")
        return None

def start_frontend_services():
    """Start frontend services in background."""
    print("🚀 Starting Frontend Services...")
    
    pids = []
    
    # Start Patient App (port 3000)
    patient_app_dir = Path(__file__).parent / "frontend" / "patient-app"
    if patient_app_dir.exists():
        try:
            process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=patient_app_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            print(f"✅ Patient App started (PID: {process.pid})")
            pids.append(process.pid)
        except Exception as e:
            print(f"❌ Failed to start Patient App: {e}")
    
    # Start Admin Dashboard (port 3001)
    admin_dashboard_dir = Path(__file__).parent / "frontend" / "admin-dashboard"
    if admin_dashboard_dir.exists():
        try:
            # Set port for admin dashboard
            env = os.environ.copy()
            env['PORT'] = '3001'
            
            process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=admin_dashboard_dir,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            print(f"✅ Admin Dashboard started (PID: {process.pid})")
            pids.append(process.pid)
        except Exception as e:
            print(f"❌ Failed to start Admin Dashboard: {e}")
    
    return pids

def check_service_health():
    """Check if services are responding."""
    print("🔍 Checking service health...")
    
    import urllib.request
    import urllib.error
    import json
    
    services = [
        ("Patient Agent", "http://localhost:8080"),  # AgentCore - will test with POST to /invocations
        ("Admin API", "http://localhost:8001/health"),
        ("Patient App", "http://localhost:3000"),
        ("Admin Dashboard", "http://localhost:3001")
    ]
    
    healthy_services = []
    
    for name, url in services:
        try:
            if name == "Patient Agent":
                # Test AgentCore endpoint with POST to /invocations
                test_payload = json.dumps({"prompt": "health check"}).encode('utf-8')
                req = urllib.request.Request(
                    url + "/invocations",
                    data=test_payload,
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                response = urllib.request.urlopen(req, timeout=5)
                if response.status == 200:
                    print(f"✅ {name}: Healthy (AgentCore responding)")
                    healthy_services.append(name)
                else:
                    print(f"⚠️  {name}: Responding but status {response.status}")
            else:
                # Regular GET request for other services
                response = urllib.request.urlopen(url, timeout=5)
                if response.status == 200:
                    print(f"✅ {name}: Healthy")
                    healthy_services.append(name)
                else:
                    print(f"⚠️  {name}: Responding but status {response.status}")
        except urllib.error.URLError as e:
            print(f"❌ {name}: Not responding - {e}")
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
    
    return healthy_services

def save_pids(pids):
    """Save process IDs to a file for later cleanup."""
    pid_file = Path(__file__).parent / ".dev_pids"
    with open(pid_file, 'w') as f:
        for pid in pids:
            f.write(f"{pid}\n")
    print(f"📝 Process IDs saved to {pid_file}")

def main():
    """Start all services in background."""
    print("Smart Allergen Cartoonizer - Development Environment")
    print("=" * 60)
    
    # Step 1: Kill existing services
    kill_existing_services()
    
    # Step 2: Start backend services
    pids = []
    
    # Start patient agent
    agent_pid = start_patient_agent()
    if agent_pid:
        pids.append(agent_pid)
    
    # Wait before starting next service
    time.sleep(2)
    
    # Start admin API
    api_pid = start_admin_api()
    if api_pid:
        pids.append(api_pid)
    
    # Wait before starting frontend
    time.sleep(2)
    
    # Step 3: Start frontend services
    frontend_pids = start_frontend_services()
    pids.extend(frontend_pids)
    
    # Step 4: Wait for services to fully start
    print("⏳ Waiting for services to initialize...")
    time.sleep(10)
    
    # Step 5: Check health
    healthy_services = check_service_health()
    
    # Step 6: Save PIDs for cleanup
    if pids:
        save_pids(pids)
    
    # Step 7: Summary
    print("\n" + "=" * 60)
    print("🎉 Development environment started!")
    print("=" * 60)
    print(f"Services running: {len(pids)} processes")
    print(f"Healthy services: {len(healthy_services)}")
    
    print("\nEndpoints:")
    print("  - Patient Agent: http://localhost:8080")
    print("  - Admin API: http://localhost:8001")
    print("  - Admin API Docs: http://localhost:8001/docs")
    print("  - Patient App: http://localhost:3000")
    print("  - Admin Dashboard: http://localhost:3001")
    
    print("\nServices are running in background.")
    print("Use 'python check_services.py' to check status.")
    print("Use 'python stop_services.py' to stop all services.")
    
    if len(healthy_services) >= 2:  # At least backend services
        print("\n✅ Development environment ready!")
        return True
    else:
        print("\n⚠️  Some services may not be ready. Check logs if needed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)