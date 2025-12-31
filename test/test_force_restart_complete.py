#!/usr/bin/env python3
"""
Test script for enhanced force restart functionality.

This script validates that the start_all_services.py script can:
1. Force stop all existing services completely
2. Start fresh services without port conflicts
3. Handle multiple restart cycles reliably
"""

import os
import sys
import time
import subprocess
import signal
from pathlib import Path

def run_command(cmd, timeout=30):
    """Run a command with timeout and return result."""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"

def check_port_usage(port):
    """Check if a port is in use."""
    code, stdout, stderr = run_command(f"lsof -ti :{port}", timeout=5)
    return stdout.strip() != ""

def test_force_stop():
    """Test the enhanced force stop functionality."""
    print("🧪 Testing Enhanced Force Stop Functionality")
    print("=" * 60)
    
    # First, start some services to create port conflicts
    print("📋 Step 1: Starting services to create port conflicts...")
    
    # Start patient frontend in background
    subprocess.Popen(
        ['npm', 'run', 'dev', '--', '--port', '3000'],
        cwd='frontend/patient-app',
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    # Start admin dashboard in background  
    subprocess.Popen(
        ['npm', 'run', 'dev', '--', '--port', '3001'],
        cwd='frontend/admin-dashboard',
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    
    # Wait for services to start
    time.sleep(8)
    
    # Check that ports are in use
    port_3000_used = check_port_usage(3000)
    port_3001_used = check_port_usage(3001)
    
    print(f"   Port 3000 in use: {'✅' if port_3000_used else '❌'}")
    print(f"   Port 3001 in use: {'✅' if port_3001_used else '❌'}")
    
    if not (port_3000_used and port_3001_used):
        print("⚠️  Warning: Not all test services started properly")
    
    # Test force stop
    print("\n📋 Step 2: Testing enhanced force stop...")
    code, stdout, stderr = run_command("python start_all_services.py --force-stop", timeout=60)
    
    print(f"   Force stop exit code: {code}")
    if code != 0:
        print(f"   Error: {stderr}")
        return False
    
    # Wait for complete termination
    time.sleep(3)
    
    # Check that ports are now free
    port_3000_free = not check_port_usage(3000)
    port_3001_free = not check_port_usage(3001)
    
    print(f"   Port 3000 free after force stop: {'✅' if port_3000_free else '❌'}")
    print(f"   Port 3001 free after force stop: {'✅' if port_3001_free else '❌'}")
    
    success = port_3000_free and port_3001_free
    print(f"\n🎯 Force Stop Test Result: {'✅ PASSED' if success else '❌ FAILED'}")
    
    return success

def test_clean_restart():
    """Test clean restart after force stop."""
    print("\n🧪 Testing Clean Restart After Force Stop")
    print("=" * 60)
    
    # Ensure ports are free first
    run_command("python start_all_services.py --force-stop", timeout=60)
    time.sleep(3)
    
    print("📋 Step 1: Verifying ports are free...")
    port_3000_free = not check_port_usage(3000)
    port_3001_free = not check_port_usage(3001)
    
    print(f"   Port 3000 free: {'✅' if port_3000_free else '❌'}")
    print(f"   Port 3001 free: {'✅' if port_3001_free else '❌'}")
    
    if not (port_3000_free and port_3001_free):
        print("❌ Ports not free - cannot test clean restart")
        return False
    
    print("\n📋 Step 2: Testing clean service startup...")
    
    # Start services in background and monitor
    process = subprocess.Popen(
        ['python', 'start_all_services.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Monitor startup for 30 seconds
    startup_success = False
    startup_output = []
    
    try:
        for i in range(30):  # 30 second timeout
            if process.poll() is not None:
                # Process ended
                break
            
            # Read any available output
            try:
                line = process.stdout.readline()
                if line:
                    startup_output.append(line.strip())
                    print(f"   {line.strip()}")
                    
                    # Check for success indicators
                    if "All required services started successfully" in line:
                        startup_success = True
                        break
                    elif "failed to start" in line.lower():
                        break
            except:
                pass
            
            time.sleep(1)
        
        # Terminate the process
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
    
    except Exception as e:
        print(f"   Error during startup monitoring: {e}")
        if process.poll() is None:
            process.kill()
    
    print(f"\n🎯 Clean Restart Test Result: {'✅ PASSED' if startup_success else '❌ FAILED'}")
    
    # Clean up
    run_command("python start_all_services.py --force-stop", timeout=30)
    
    return startup_success

def test_multiple_restart_cycles():
    """Test multiple restart cycles to ensure reliability."""
    print("\n🧪 Testing Multiple Restart Cycles")
    print("=" * 60)
    
    success_count = 0
    total_cycles = 3
    
    for cycle in range(total_cycles):
        print(f"\n📋 Cycle {cycle + 1}/{total_cycles}:")
        
        # Force stop
        print("   Force stopping...")
        code, _, _ = run_command("python start_all_services.py --force-stop", timeout=60)
        if code != 0:
            print(f"   ❌ Force stop failed in cycle {cycle + 1}")
            continue
        
        time.sleep(2)
        
        # Check ports are free
        port_3000_free = not check_port_usage(3000)
        port_3001_free = not check_port_usage(3001)
        
        if port_3000_free and port_3001_free:
            print("   ✅ Ports successfully cleared")
            success_count += 1
        else:
            print(f"   ❌ Ports not cleared (3000: {'free' if port_3000_free else 'used'}, 3001: {'free' if port_3001_free else 'used'})")
    
    success_rate = (success_count / total_cycles) * 100
    print(f"\n🎯 Multiple Cycles Test Result: {success_count}/{total_cycles} cycles successful ({success_rate:.1f}%)")
    
    return success_count == total_cycles

def main():
    """Run all tests."""
    print("🚀 Smart Allergen Cartoonizer - Force Restart Test Suite")
    print("=" * 70)
    
    # Change to project directory
    if not Path('frontend/patient-app').exists():
        print("❌ Error: Please run this script from the smart-allergen-cartoonizer directory")
        sys.exit(1)
    
    # Run tests
    test_results = []
    
    try:
        test_results.append(("Enhanced Force Stop", test_force_stop()))
        test_results.append(("Clean Restart", test_clean_restart()))
        test_results.append(("Multiple Cycles", test_multiple_restart_cycles()))
        
    except KeyboardInterrupt:
        print("\n\n🛑 Tests interrupted by user")
        # Clean up
        run_command("python start_all_services.py --force-stop", timeout=30)
        sys.exit(1)
    
    # Final cleanup
    print("\n🧹 Final cleanup...")
    run_command("python start_all_services.py --force-stop", timeout=30)
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    passed_tests = 0
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<20} {status}")
        if result:
            passed_tests += 1
    
    total_tests = len(test_results)
    success_rate = (passed_tests / total_tests) * 100
    
    print("=" * 70)
    print(f"Overall Result: {passed_tests}/{total_tests} tests passed ({success_rate:.1f}%)")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! Enhanced force restart functionality is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Enhanced force restart functionality needs improvement.")
        return 1

if __name__ == "__main__":
    sys.exit(main())