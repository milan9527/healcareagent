#!/usr/bin/env python3
"""
Switch between Mock and Real AWS modes for Smart Allergen Cartoonizer

This script helps switch between:
- Mock mode: For local development without AWS costs
- Real mode: For testing with actual AWS services
"""

import os
import sys
import shutil
from pathlib import Path

def switch_to_mock_mode():
    """Switch to mock mode (local development)."""
    print("🔄 Switching to Mock Mode...")
    
    project_root = Path(__file__).parent.parent
    
    # Create mock environment file
    mock_env_content = """# Mock Mode Configuration for Smart Allergen Cartoonizer
# Local development environment variables
AWS_PROFILE=pdx
AWS_REGION=us-west-2
ENVIRONMENT=local
DEBUG=true

# AgentCore Configuration
AGENTCORE_DEV_MODE=true
AGENTCORE_LOG_LEVEL=DEBUG

# Database Configuration (Mock Mode)
DATABASE_MODE=mock
# DATABASE_CLUSTER_ARN=arn:aws:rds:us-west-2:123456789012:cluster:allergen-db
# DATABASE_SECRET_ARN=arn:aws:secretsmanager:us-west-2:123456789012:secret:allergen-db-secret

# S3 Configuration (Mock Mode)
S3_MODE=mock
# S3_BUCKET_NAME=smart-allergen-cartoonizer-dev

# Cognito Configuration (Mock Mode)
COGNITO_MODE=mock
# COGNITO_USER_POOL_ID=us-west-2_XXXXXXXXX
# COGNITO_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXX

# Bedrock Configuration (Mock Mode)
BEDROCK_MODE=mock
"""
    
    # Write mock configuration
    mock_env_file = project_root / ".env.mock"
    with open(mock_env_file, 'w') as f:
        f.write(mock_env_content)
    
    # Copy to active environment file
    active_env_file = project_root / ".env.local"
    shutil.copy2(mock_env_file, active_env_file)
    
    # Update agent environment
    agent_env_content = """# Local development environment variables (Mock Mode)
# Copy this file and update with your actual values

# AWS Configuration
AWS_PROFILE=pdx
AWS_REGION=us-west-2

# AgentCore Memory (mock mode)
BEDROCK_AGENTCORE_MEMORY_ID=

# Database Configuration (mock mode)
DATABASE_SECRET_ARN=
DATABASE_CLUSTER_ARN=

# S3 Configuration (mock mode)
S3_BUCKET_NAME=

# Development flags
LOCAL_DEV=1
DEBUG=true
LOG_LEVEL=INFO
MOCK_MODE=true
"""
    
    agent_env_file = project_root / "agents" / "patient-agent" / ".env.local"
    with open(agent_env_file, 'w') as f:
        f.write(agent_env_content)
    
    print("✅ Switched to Mock Mode")
    print("📁 Configuration files updated:")
    print(f"   • {active_env_file}")
    print(f"   • {agent_env_file}")
    print("\n🔄 Restart your services to apply changes:")
    print("   python start_local_dev.py")

def switch_to_real_mode_auto():
    """Switch to real AWS mode automatically."""
    print("🔄 Switching to Real AWS Mode...")
    
    project_root = Path(__file__).parent.parent
    aws_env_file = project_root / ".env.aws"
    
    if not aws_env_file.exists():
        print("❌ AWS configuration file not found!")
        print("🔧 Run the AWS setup first:")
        print("   python scripts/setup_aws_integration.py")
        return False
    
    # Copy AWS configuration to active environment file
    active_env_file = project_root / ".env.local"
    shutil.copy2(aws_env_file, active_env_file)
    
    # Read AWS configuration
    with open(aws_env_file, 'r') as f:
        aws_config = f.read()
    
    # Extract key values for agent configuration
    config_lines = aws_config.split('\n')
    config_dict = {}
    
    for line in config_lines:
        if '=' in line and not line.startswith('#'):
            key, value = line.split('=', 1)
            config_dict[key.strip()] = value.strip()
    
    # Update agent environment
    agent_env_content = f"""# AWS Integration environment variables
# Generated from AWS setup

# AWS Configuration
AWS_PROFILE=pdx
AWS_REGION={config_dict.get('AWS_REGION', 'us-west-2')}

# AgentCore Memory
BEDROCK_AGENTCORE_MEMORY_ID=

# Database Configuration
DATABASE_SECRET_ARN={config_dict.get('DATABASE_SECRET_ARN', '')}
DATABASE_CLUSTER_ARN={config_dict.get('DATABASE_CLUSTER_ARN', '')}

# S3 Configuration
S3_BUCKET_NAME={config_dict.get('S3_BUCKET_NAME', '')}

# Cognito Configuration
COGNITO_USER_POOL_ID={config_dict.get('COGNITO_USER_POOL_ID', '')}
COGNITO_CLIENT_ID={config_dict.get('COGNITO_CLIENT_ID', '')}

# Development flags
LOCAL_DEV=1
DEBUG=true
LOG_LEVEL=INFO
MOCK_MODE=false
"""
    
    agent_env_file = project_root / "agents" / "patient-agent" / ".env.local"
    with open(agent_env_file, 'w') as f:
        f.write(agent_env_content)
    
    print("✅ Switched to Real AWS Mode")
    print("📁 Configuration files updated:")
    print(f"   • {active_env_file}")
    print(f"   • {agent_env_file}")
    
    return True

def show_current_mode():
    """Show current AWS mode."""
    project_root = Path(__file__).parent.parent
    active_env_file = project_root / ".env.local"
    
    if not active_env_file.exists():
        print("❓ No active configuration found")
        return
    
    with open(active_env_file, 'r') as f:
        content = f.read()
    
    # Check for mock mode indicators
    if 'S3_MODE=mock' in content or 'DATABASE_MODE=mock' in content:
        mode = "Mock Mode"
        icon = "🧪"
        description = "Local development with simulated AWS services"
    elif 'S3_MODE=real' in content or 'S3_BUCKET_NAME=' in content:
        mode = "Real AWS Mode"
        icon = "☁️"
        description = "Using actual AWS services (costs apply)"
    else:
        mode = "Unknown"
        icon = "❓"
        description = "Configuration unclear"
    
    print(f"{icon} Current Mode: {mode}")
    print(f"📝 Description: {description}")
    
    if mode == "Real AWS Mode":
        print("⚠️  Warning: Real AWS services are active - monitor costs!")

def main():
    """Main function."""
    print("Smart Allergen Cartoonizer - AWS Mode Switcher")
    print("=" * 60)
    
    # Show current mode
    show_current_mode()
    print()
    
    print("Available options:")
    print("1. Switch to Mock Mode (local development)")
    print("2. Switch to Real AWS Mode (actual services)")
    print("3. Show current configuration")
    print("4. Exit")
    print()
    
    try:
        choice = input("Select an option (1-4): ").strip()
        
        if choice == '1':
            print()
            switch_to_mock_mode()
        elif choice == '2':
            print()
            confirm = input("⚠️  This will use real AWS services and incur costs. Continue? (y/N): ").lower().strip()
            if confirm == 'y':
                print()
                switch_to_real_mode_auto()
            else:
                print("Cancelled.")
        elif choice == '3':
            print()
            show_current_mode()
        elif choice == '4':
            print("Goodbye!")
        else:
            print("Invalid option. Please select 1-4.")
            
    except KeyboardInterrupt:
        print("\nCancelled.")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()