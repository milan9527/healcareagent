#!/usr/bin/env python3
"""
Start the complete development environment.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def start_patient_agent():
    """Start the patient agent in development mode."""
    print("🚀 Starting Patient Agent...")
    
    agent_dir = Path(__file__).parent.parent / "agents" / "patient-agent"
    
    # Set environment variables
    env = os.environ.copy()
    env.update({
        "AWS_PROFILE": "pdx",
        "ENVIRONMENT": "local",
        "DEBUG": "true",
        "AGENTCORE_DEV_MODE": "true"
    })
    
    try:
        # Start the agent using AgentCore CLI
        process = subprocess.Popen(
            ["python", "-m", "bedrock_agentcore.cli", "dev"],
            cwd=agent_dir,
            env=env
        )
        print(f"✅ Patient Agent started (PID: {process.pid})")
        return process
    except Exception as e:
        print(f"❌ Failed to start Patient Agent: {e}")
        return None

def start_admin_api():
    """Start the admin API server."""
    print("🚀 Starting Admin API...")
    
    api_dir = Path(__file__).parent.parent / "admin-api"
    
    # Set environment variables
    env = os.environ.copy()
    env.update({
        "AWS_PROFILE": "pdx",
        "ENVIRONMENT": "local",
        "DEBUG": "true"
    })
    
    try:
        # Start the FastAPI server
        process = subprocess.Popen(
            ["python", "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8001"],
            cwd=api_dir,
            env=env
        )
        print(f"✅ Admin API started (PID: {process.pid})")
        return process
    except Exception as e:
        print(f"❌ Failed to start Admin API: {e}")
        return None

def main():
    """Start all development services."""
    print("Smart Allergen Cartoonizer - Development Environment")
    print("=" * 60)
    
    processes = []
    
    # Start patient agent
    agent_process = start_patient_agent()
    if agent_process:
        processes.append(("Patient Agent", agent_process))
    
    # Wait a bit before starting API
    time.sleep(2)
    
    # Start admin API
    api_process = start_admin_api()
    if api_process:
        processes.append(("Admin API", api_process))
    
    if processes:
        print("\n" + "=" * 60)
        print("🎉 Development environment started!")
        print("=" * 60)
        print("Services running:")
        for name, process in processes:
            print(f"  - {name}: PID {process.pid}")
        
        print("\nEndpoints:")
        print("  - Patient Agent: http://localhost:8000")
        print("  - Admin API: http://localhost:8001")
        print("  - Admin API Docs: http://localhost:8001/docs")
        
        print("\nPress Ctrl+C to stop all services...")
        
        try:
            # Wait for processes
            for name, process in processes:
                process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping services...")
            for name, process in processes:
                process.terminate()
                print(f"✅ {name} stopped")
    else:
        print("❌ Failed to start development environment")
        sys.exit(1)

if __name__ == "__main__":
    main()
