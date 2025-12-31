"""
Run all test scripts in the test directory.
"""

import os
import sys
import subprocess
from pathlib import Path


def run_test_script(script_path):
    """Run a single test script and return success status."""
    print(f"\n{'='*60}")
    print(f"Running: {script_path}")
    print('='*60)
    
    try:
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=True, 
                              text=True, 
                              cwd=os.path.dirname(script_path))
        
        print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        success = result.returncode == 0
        
        if success:
            print(f"✅ {os.path.basename(script_path)} PASSED")
        else:
            print(f"❌ {os.path.basename(script_path)} FAILED (exit code: {result.returncode})")
        
        return success
        
    except Exception as e:
        print(f"❌ Error running {script_path}: {str(e)}")
        return False


def main():
    """Run all test scripts in the test directory."""
    print("Smart Allergen Cartoonizer - Running All Tests")
    print("=" * 60)
    
    # Get the test directory path
    test_dir = Path(__file__).parent
    
    # Find all test scripts (excluding this runner script)
    test_scripts = []
    for file_path in test_dir.glob("test_*.py"):
        if file_path.name != "run_all_tests.py":
            test_scripts.append(file_path)
    
    if not test_scripts:
        print("No test scripts found in the test directory!")
        return False
    
    print(f"Found {len(test_scripts)} test scripts:")
    for script in test_scripts:
        print(f"  - {script.name}")
    
    # Run all test scripts
    results = {}
    for script_path in test_scripts:
        script_name = script_path.name
        results[script_name] = run_test_script(str(script_path))
    
    # Print summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print('='*60)
    
    passed = 0
    failed = 0
    
    for script_name, success in results.items():
        status = "PASSED" if success else "FAILED"
        icon = "✅" if success else "❌"
        print(f"{icon} {script_name}: {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)