#!/usr/bin/env python3
"""
Test AgentCore CLI output format to debug response parsing.
"""

import subprocess
import json
import os

def test_agentcore_cli():
    """Test AgentCore CLI output format."""
    print("Testing AgentCore CLI Output Format")
    print("=" * 50)
    
    try:
        # Change to agent directory
        agent_dir = "/Users/pingaws/Documents/Kiro/HealthcareAgent/smart-allergen-cartoonizer/agents/patient-agent"
        
        # Prepare test payload
        payload = {
            "prompt": "Hello, this is a test message",
            "session_id": "test_session",
            "user_id": "test_user"
        }
        
        payload_json = json.dumps(payload)
        
        # Execute AgentCore command
        command = f"cd {agent_dir} && agentcore invoke '{payload_json}'"
        
        print(f"🔧 Executing: {command}")
        print()
        
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        print("📤 STDOUT:")
        print("-" * 30)
        print(result.stdout)
        print("-" * 30)
        
        if result.stderr:
            print("📥 STDERR:")
            print("-" * 30)
            print(result.stderr)
            print("-" * 30)
        
        print(f"🔢 Return Code: {result.returncode}")
        
        # Try to parse the response
        print("\n🔍 Parsing Analysis:")
        print("-" * 30)
        
        lines = result.stdout.split('\n')
        print(f"Total lines: {len(lines)}")
        
        for i, line in enumerate(lines):
            line_trimmed = line.strip()
            if line_trimmed:
                print(f"Line {i:2d}: {line_trimmed[:100]}{'...' if len(line_trimmed) > 100 else ''}")
                
                # Check if it looks like JSON
                if line_trimmed.startswith('{') and line_trimmed.endswith('}'):
                    try:
                        parsed = json.loads(line_trimmed)
                        print(f"         ✅ Valid JSON found!")
                        print(f"         Keys: {list(parsed.keys())}")
                        if 'result' in parsed:
                            print(f"         Result: {parsed['result'][:50]}...")
                    except json.JSONDecodeError:
                        print(f"         ❌ Invalid JSON")
        
        # Look for Response: marker
        print(f"\n🔍 Looking for 'Response:' marker...")
        for i, line in enumerate(lines):
            if 'Response:' in line:
                print(f"Found 'Response:' at line {i}: {line.strip()}")
                # Check next few lines
                for j in range(i+1, min(i+5, len(lines))):
                    next_line = lines[j].strip()
                    if next_line:
                        print(f"  Next line {j}: {next_line[:100]}...")
        
    except subprocess.TimeoutExpired:
        print("❌ Command timed out")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_agentcore_cli()