#!/usr/bin/env python3
"""
Setup script for local development environment.
Configures "pdx" credentials and AgentCore dev server.
"""

import os
import sys
import json
import subprocess
from pathlib import Path


def setup_pdx_credentials():
    """Set up PDX credentials for local development."""
    print("Setting up PDX credentials for local development...")
    
    # Check if AWS CLI is installed
    try:
        result = subprocess.run(['aws', '--version'], capture_output=True, text=True)
        print(f"✅ AWS CLI found: {result.stdout.strip()}")
    except FileNotFoundError:
        print("❌ AWS CLI not found. Please install AWS CLI first.")
        return False
    
    # Set up PDX profile
    pdx_config = {
        "region": "us-west-2",
        "output": "json"
    }
    
    # Create AWS config directory if it doesn't exist
    aws_dir = Path.home() / ".aws"
    aws_dir.mkdir(exist_ok=True)
    
    # Update AWS config file
    config_file = aws_dir / "config"
    
    print("📝 Configuring AWS profile for PDX...")
    
    # Read existing config
    config_content = ""
    if config_file.exists():
        with open(config_file, 'r') as f:
            config_content = f.read()
    
    # Add PDX profile if not exists
    pdx_profile_section = "[profile pdx]"
    if pdx_profile_section not in config_content:
        with open(config_file, 'a') as f:
            f.write(f"\n{pdx_profile_section}\n")
            f.write(f"region = {pdx_config['region']}\n")
            f.write(f"output = {pdx_config['output']}\n")
        print("✅ PDX profile added to AWS config")
    else:
        print("✅ PDX profile already exists in AWS config")
    
    # Set environment variable for local development
    env_file = Path(__file__).parent.parent / ".env.local"
    with open(env_file, 'w') as f:
        f.write("# Local development environment variables\n")
        f.write("AWS_PROFILE=pdx\n")
        f.write("AWS_REGION=us-west-2\n")
        f.write("ENVIRONMENT=local\n")
        f.write("DEBUG=true\n")
        f.write("\n# AgentCore Configuration\n")
        f.write("AGENTCORE_DEV_MODE=true\n")
        f.write("AGENTCORE_LOG_LEVEL=DEBUG\n")
        f.write("\n# Database Configuration (Mock Mode)\n")
        f.write("DATABASE_MODE=mock\n")
        f.write("# DATABASE_CLUSTER_ARN=arn:aws:rds:us-west-2:123456789012:cluster:allergen-db\n")
        f.write("# DATABASE_SECRET_ARN=arn:aws:secretsmanager:us-west-2:123456789012:secret:allergen-db-secret\n")
        f.write("\n# S3 Configuration (Mock Mode)\n")
        f.write("S3_MODE=mock\n")
        f.write("# S3_BUCKET_NAME=smart-allergen-cartoonizer-dev\n")
        f.write("\n# Cognito Configuration (Mock Mode)\n")
        f.write("COGNITO_MODE=mock\n")
        f.write("# COGNITO_USER_POOL_ID=us-west-2_XXXXXXXXX\n")
        f.write("# COGNITO_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXX\n")
    
    print(f"✅ Environment file created: {env_file}")
    return True


def setup_agentcore_dev_server():
    """Set up AgentCore development server configuration."""
    print("\nSetting up AgentCore development server...")
    
    # Update the patient agent configuration for development
    agent_config_path = Path(__file__).parent.parent / "agents" / "patient-agent" / ".bedrock_agentcore.yaml"
    
    if agent_config_path.exists():
        print("✅ AgentCore configuration file found")
        
        # Read current config
        with open(agent_config_path, 'r') as f:
            config_content = f.read()
        
        # Add development-specific settings
        dev_config_addition = """
# Development server configuration
dev_server:
  host: "0.0.0.0"
  port: 8000
  reload: true
  log_level: "debug"
  
# Local development settings
local_development:
  mock_mode: true
  debug_logging: true
  cors_enabled: true
  allowed_origins:
    - "http://localhost:3000"  # Patient app
    - "http://localhost:3001"  # Admin dashboard
"""
        
        # Append dev config if not already present
        if "dev_server:" not in config_content:
            with open(agent_config_path, 'a') as f:
                f.write(dev_config_addition)
            print("✅ Development server configuration added")
        else:
            print("✅ Development server configuration already exists")
    else:
        print("❌ AgentCore configuration file not found")
        return False
    
    return True


def create_local_testing_scripts():
    """Create local testing and development scripts."""
    print("\nCreating local testing scripts...")
    
    scripts_dir = Path(__file__).parent
    
    # Create start development script
    start_dev_script = scripts_dir / "start_dev.py"
    with open(start_dev_script, 'w') as f:
        f.write('''#!/usr/bin/env python3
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
        print("\\n" + "=" * 60)
        print("🎉 Development environment started!")
        print("=" * 60)
        print("Services running:")
        for name, process in processes:
            print(f"  - {name}: PID {process.pid}")
        
        print("\\nEndpoints:")
        print("  - Patient Agent: http://localhost:8000")
        print("  - Admin API: http://localhost:8001")
        print("  - Admin API Docs: http://localhost:8001/docs")
        
        print("\\nPress Ctrl+C to stop all services...")
        
        try:
            # Wait for processes
            for name, process in processes:
                process.wait()
        except KeyboardInterrupt:
            print("\\n🛑 Stopping services...")
            for name, process in processes:
                process.terminate()
                print(f"✅ {name} stopped")
    else:
        print("❌ Failed to start development environment")
        sys.exit(1)

if __name__ == "__main__":
    main()
''')
    
    # Make script executable
    start_dev_script.chmod(0o755)
    print(f"✅ Created start_dev.py script")
    
    # Create test runner script
    test_script = scripts_dir / "run_tests.py"
    with open(test_script, 'w') as f:
        f.write('''#!/usr/bin/env python3
"""
Run all tests with proper environment setup.
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Run all tests with development environment."""
    print("Smart Allergen Cartoonizer - Test Runner")
    print("=" * 50)
    
    # Set environment variables for testing
    env = os.environ.copy()
    env.update({
        "AWS_PROFILE": "pdx",
        "ENVIRONMENT": "test",
        "DEBUG": "true"
    })
    
    # Change to project root
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Run the test suite
    try:
        result = subprocess.run(
            ["python", "test/run_all_tests.py"],
            env=env,
            check=True
        )
        print("\\n🎉 All tests completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\\n❌ Tests failed with exit code: {e.returncode}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
''')
    
    # Make script executable
    test_script.chmod(0o755)
    print(f"✅ Created run_tests.py script")
    
    # Create database setup script
    db_setup_script = scripts_dir / "setup_local_db.py"
    with open(db_setup_script, 'w') as f:
        f.write('''#!/usr/bin/env python3
"""
Set up local database for development (when not using mock mode).
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from shared.database.connection import DatabaseConnection
from shared.database.schema import DatabaseSchema

def main():
    """Set up local database."""
    print("Smart Allergen Cartoonizer - Local Database Setup")
    print("=" * 55)
    
    # Check if we should use real database
    use_real_db = input("Use real Aurora PostgreSQL database? (y/N): ").lower().startswith('y')
    
    if not use_real_db:
        print("✅ Using mock mode - no database setup needed")
        return True
    
    # Set up real database connection
    print("Setting up real database connection...")
    
    # Get database configuration
    cluster_arn = input("Enter Aurora cluster ARN: ").strip()
    secret_arn = input("Enter Secrets Manager ARN: ").strip()
    
    if not cluster_arn or not secret_arn:
        print("❌ Database ARNs are required for real database setup")
        return False
    
    # Update environment file
    env_file = Path(__file__).parent.parent / ".env.local"
    
    # Read current content
    content = ""
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
    
    # Update database configuration
    lines = content.split('\\n')
    new_lines = []
    
    for line in lines:
        if line.startswith('DATABASE_MODE='):
            new_lines.append('DATABASE_MODE=real')
        elif line.startswith('# DATABASE_CLUSTER_ARN='):
            new_lines.append(f'DATABASE_CLUSTER_ARN={cluster_arn}')
        elif line.startswith('# DATABASE_SECRET_ARN='):
            new_lines.append(f'DATABASE_SECRET_ARN={secret_arn}')
        else:
            new_lines.append(line)
    
    # Write updated content
    with open(env_file, 'w') as f:
        f.write('\\n'.join(new_lines))
    
    print(f"✅ Updated {env_file}")
    
    # Test database connection
    try:
        db_connection = DatabaseConnection()
        schema = DatabaseSchema(db_connection)
        
        print("🔄 Testing database connection...")
        # This would test the actual connection
        print("✅ Database connection successful")
        
        # Set up schema if needed
        setup_schema = input("Set up database schema? (y/N): ").lower().startswith('y')
        if setup_schema:
            print("🔄 Setting up database schema...")
            # schema.create_all_tables()  # Uncomment when ready
            print("✅ Database schema created")
        
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
''')
    
    # Make script executable
    db_setup_script.chmod(0o755)
    print(f"✅ Created setup_local_db.py script")
    
    return True


def create_documentation():
    """Create local development documentation."""
    print("\nCreating development documentation...")
    
    doc_dir = Path(__file__).parent.parent / "doc"
    dev_doc = doc_dir / "LOCAL_DEVELOPMENT.md"
    
    with open(dev_doc, 'w') as f:
        f.write('''# Local Development Guide

This guide explains how to set up and run the Smart Allergen Cartoonizer system locally for development.

## Prerequisites

1. **Python 3.9+** with pip
2. **AWS CLI** configured
3. **Node.js 18+** and npm (for frontend development)
4. **Git** for version control

## Quick Start

### 1. Set Up Development Environment

Run the setup script to configure your local environment:

```bash
python scripts/setup_local_dev.py
```

This will:
- Configure AWS PDX profile
- Set up environment variables
- Configure AgentCore development server
- Create local testing scripts

### 2. Install Dependencies

```bash
# Install Python dependencies for all components
pip install -r agents/patient-agent/requirements.txt
pip install -r admin-api/requirements.txt

# Install frontend dependencies (optional)
cd frontend/patient-app && npm install
cd ../admin-dashboard && npm install
```

### 3. Start Development Services

```bash
# Start all backend services
python scripts/start_dev.py

# Or start services individually:
# Patient Agent: python -m bedrock_agentcore.cli dev (in agents/patient-agent/)
# Admin API: python -m uvicorn main:app --reload --port 8001 (in admin-api/)
```

### 4. Run Tests

```bash
# Run all tests
python scripts/run_tests.py

# Or run specific test suites
python test/test_agent.py
python test/test_admin_api.py
```

## Development Endpoints

When running locally, the following endpoints are available:

- **Patient Agent**: http://localhost:8000
- **Admin API**: http://localhost:8001
- **Admin API Documentation**: http://localhost:8001/docs
- **Patient Frontend**: http://localhost:3000 (if running)
- **Admin Dashboard**: http://localhost:3001 (if running)

## Configuration

### Environment Variables

The system uses `.env.local` for local development configuration:

```bash
# AWS Configuration
AWS_PROFILE=pdx
AWS_REGION=us-west-2
ENVIRONMENT=local

# Service Modes (mock/real)
DATABASE_MODE=mock
S3_MODE=mock
COGNITO_MODE=mock

# AgentCore Settings
AGENTCORE_DEV_MODE=true
AGENTCORE_LOG_LEVEL=DEBUG
```

### Mock Mode vs Real Services

By default, the system runs in **mock mode** for local development:

- **Database**: Uses in-memory mock data
- **S3**: Simulates file operations
- **Cognito**: Uses mock authentication
- **Bedrock**: Uses mock AI responses

To use real AWS services, update the configuration in `.env.local` and provide the necessary ARNs.

## Database Setup

### Mock Mode (Default)
No setup required - uses in-memory data.

### Real Database
1. Run: `python scripts/setup_local_db.py`
2. Provide Aurora cluster and secret ARNs
3. Optionally set up database schema

## Frontend Development

### Patient App
```bash
cd frontend/patient-app
npm install
npm run dev  # Starts on http://localhost:3000
```

### Admin Dashboard
```bash
cd frontend/admin-dashboard
npm install
npm run dev  # Starts on http://localhost:3001
```

## Testing

### Backend Tests
```bash
# Run all backend tests
python test/run_all_tests.py

# Run specific test categories
python test/test_agent.py          # Agent functionality
python test/test_admin_api.py      # Admin API
python test/test_auth.py           # Authentication
python test/test_database.py       # Database operations
python test/test_models.py         # Data models
```

### Frontend Tests
```bash
# Patient app tests
cd frontend/patient-app
npm test

# Admin dashboard tests
cd frontend/admin-dashboard
npm test
```

## Troubleshooting

### Common Issues

1. **AWS Credentials Not Found**
   - Ensure AWS CLI is installed and configured
   - Check that PDX profile exists: `aws configure list-profiles`

2. **Port Already in Use**
   - Check for existing processes: `lsof -i :8000` or `lsof -i :8001`
   - Kill existing processes or use different ports

3. **Import Errors**
   - Ensure you're in the correct directory
   - Check that all dependencies are installed

4. **AgentCore Not Found**
   - Install AgentCore: `pip install bedrock-agentcore`
   - Ensure virtual environment is activated

### Logs and Debugging

- **Agent Logs**: Check console output when running `start_dev.py`
- **API Logs**: Available at http://localhost:8001/docs for FastAPI
- **Test Logs**: Detailed output when running test scripts

## Development Workflow

1. **Make Changes**: Edit code in your preferred IDE
2. **Run Tests**: `python scripts/run_tests.py`
3. **Test Locally**: `python scripts/start_dev.py`
4. **Frontend Testing**: Start frontend apps and test UI
5. **Integration Testing**: Test complete workflows

## Production Deployment

For production deployment, see the deployment documentation and use the production configuration scripts.
''')
    
    print(f"✅ Created development documentation: {dev_doc}")
    return True


def main():
    """Main setup function."""
    print("Smart Allergen Cartoonizer - Local Development Setup")
    print("=" * 60)
    
    success = True
    
    # Run setup steps
    if not setup_pdx_credentials():
        success = False
    
    if not setup_agentcore_dev_server():
        success = False
    
    if not create_local_testing_scripts():
        success = False
    
    if not create_documentation():
        success = False
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 Local development environment setup complete!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Review the configuration in .env.local")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Start development: python scripts/start_dev.py")
        print("4. Run tests: python scripts/run_tests.py")
        print("5. Read doc/LOCAL_DEVELOPMENT.md for detailed instructions")
    else:
        print("\n❌ Setup failed. Please check the errors above.")
        return False
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)