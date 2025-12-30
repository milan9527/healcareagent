#!/usr/bin/env python3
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
        print("\n🎉 All tests completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code: {e.returncode}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
