#!/usr/bin/env python3
"""
ECS Deployment Compatibility Tests for Smart Allergen Cartoonizer

This test suite validates that all AgentCore functionality remains unchanged
after ECS Fargate deployment. It tests API endpoints, response formats,
and data structures to ensure complete compatibility.

Requirements validated: 13.6, 13.7 - AgentCore functionality preservation
"""

import json
import requests
import time
import sys
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from urllib.parse import urljoin

@dataclass
class TestResult:
    test_name: str
    passed: bool
    message: str
    response_data: Optional[Dict] = None
    execution_time: float = 0.0

class ECSCompatibilityTester:
    def __init__(self, base_url: str, timeout: int = 30):
        """
        Initialize the compatibility tester
        
        Args:
            base_url: Base URL of the deployed application (ALB DNS)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'ECS-Compatibility-Tester/1.0'
        })
        self.results: List[TestResult] = []
    
    def log_result(self, test_name: str, passed: bool, message: str, 
                   response_data: Optional[Dict] = None, execution_time: float = 0.0):
        """Log a test result"""
        result = TestResult(test_name, passed, message, response_data, execution_time)
        self.results.append(result)
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if execution_time > 0:
            print(f"    Execution time: {execution_time:.2f}s")
    
    def test_frontend_health_endpoints(self):
        """Test that frontend health endpoints are working"""
        
        # Test Patient Frontend Health
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/api/health",
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'healthy' and data.get('service') == 'patient-frontend':
                    self.log_result(
                        "Patient Frontend Health",
                        True,
                        "Health endpoint responding correctly",
                        data,
                        execution_time
                    )
                else:
                    self.log_result(
                        "Patient Frontend Health",
                        False,
                        f"Unexpected health response: {data}",
                        data,
                        execution_time
                    )
            else:
                self.log_result(
                    "Patient Frontend Health",
                    False,
                    f"Health endpoint returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Patient Frontend Health",
                False,
                f"Health endpoint failed: {str(e)}",
                execution_time=time.time() - start_time
            )
        
        # Test Admin Dashboard Health
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/admin/api/health",
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'healthy' and data.get('service') == 'admin-dashboard':
                    self.log_result(
                        "Admin Dashboard Health",
                        True,
                        "Health endpoint responding correctly",
                        data,
                        execution_time
                    )
                else:
                    self.log_result(
                        "Admin Dashboard Health",
                        False,
                        f"Unexpected health response: {data}",
                        data,
                        execution_time
                    )
            else:
                self.log_result(
                    "Admin Dashboard Health",
                    False,
                    f"Health endpoint returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Admin Dashboard Health",
                False,
                f"Health endpoint failed: {str(e)}",
                execution_time=time.time() - start_time
            )
    
    def test_agentcore_endpoints(self):
        """Test that AgentCore endpoints are unchanged"""
        
        # Test AgentCore ping endpoint
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/ping",
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            if response.status_code == 200:
                self.log_result(
                    "AgentCore Ping Endpoint",
                    True,
                    "Ping endpoint responding correctly",
                    execution_time=execution_time
                )
            else:
                self.log_result(
                    "AgentCore Ping Endpoint",
                    False,
                    f"Ping endpoint returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "AgentCore Ping Endpoint",
                False,
                f"Ping endpoint failed: {str(e)}",
                execution_time=time.time() - start_time
            )
        
        # Test AgentCore invocations endpoint structure
        start_time = time.time()
        try:
            test_payload = {
                "prompt": "Hello, this is a test message",
                "session_id": "test-session-123",
                "user_id": "test-user-456"
            }
            
            response = self.session.post(
                f"{self.base_url}/invocations",
                json=test_payload,
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            # We expect this to work or return a specific error format
            # The key is that the endpoint exists and responds
            if response.status_code in [200, 400, 401, 403]:
                try:
                    data = response.json()
                    self.log_result(
                        "AgentCore Invocations Endpoint",
                        True,
                        f"Invocations endpoint accessible (status: {response.status_code})",
                        data,
                        execution_time
                    )
                except json.JSONDecodeError:
                    self.log_result(
                        "AgentCore Invocations Endpoint",
                        True,
                        f"Invocations endpoint accessible (status: {response.status_code}, non-JSON response)",
                        execution_time=execution_time
                    )
            else:
                self.log_result(
                    "AgentCore Invocations Endpoint",
                    False,
                    f"Invocations endpoint returned unexpected status: {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "AgentCore Invocations Endpoint",
                False,
                f"Invocations endpoint failed: {str(e)}",
                execution_time=time.time() - start_time
            )
    
    def test_admin_api_endpoints(self):
        """Test that Admin API endpoints are unchanged"""
        
        # Test Admin API health endpoint
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/api/admin/health",
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            if response.status_code in [200, 401, 403]:
                self.log_result(
                    "Admin API Health Endpoint",
                    True,
                    f"Admin API health endpoint accessible (status: {response.status_code})",
                    execution_time=execution_time
                )
            else:
                self.log_result(
                    "Admin API Health Endpoint",
                    False,
                    f"Admin API health endpoint returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Admin API Health Endpoint",
                False,
                f"Admin API health endpoint failed: {str(e)}",
                execution_time=time.time() - start_time
            )
        
        # Test Admin API v1 endpoints structure
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/api/v1/stats/users",
                timeout=self.timeout
            )
            execution_time = time.time() - start_time
            
            # We expect this to work or return auth error
            if response.status_code in [200, 401, 403]:
                self.log_result(
                    "Admin API v1 Endpoints",
                    True,
                    f"Admin API v1 endpoints accessible (status: {response.status_code})",
                    execution_time=execution_time
                )
            else:
                self.log_result(
                    "Admin API v1 Endpoints",
                    False,
                    f"Admin API v1 endpoints returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Admin API v1 Endpoints",
                False,
                f"Admin API v1 endpoints failed: {str(e)}",
                execution_time=time.time() - start_time
            )
    
    def test_load_balancer_routing(self):
        """Test that load balancer routing works correctly"""
        
        # Test root path routes to patient frontend
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/",
                timeout=self.timeout,
                allow_redirects=False
            )
            execution_time = time.time() - start_time
            
            if response.status_code in [200, 301, 302]:
                self.log_result(
                    "Root Path Routing",
                    True,
                    f"Root path accessible (status: {response.status_code})",
                    execution_time=execution_time
                )
            else:
                self.log_result(
                    "Root Path Routing",
                    False,
                    f"Root path returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Root Path Routing",
                False,
                f"Root path failed: {str(e)}",
                execution_time=time.time() - start_time
            )
        
        # Test admin path routes to admin dashboard
        start_time = time.time()
        try:
            response = self.session.get(
                f"{self.base_url}/admin",
                timeout=self.timeout,
                allow_redirects=False
            )
            execution_time = time.time() - start_time
            
            if response.status_code in [200, 301, 302]:
                self.log_result(
                    "Admin Path Routing",
                    True,
                    f"Admin path accessible (status: {response.status_code})",
                    execution_time=execution_time
                )
            else:
                self.log_result(
                    "Admin Path Routing",
                    False,
                    f"Admin path returned {response.status_code}",
                    execution_time=execution_time
                )
        except Exception as e:
            self.log_result(
                "Admin Path Routing",
                False,
                f"Admin path failed: {str(e)}",
                execution_time=time.time() - start_time
            )
    
    def test_response_format_consistency(self):
        """Test that response formats remain consistent"""
        
        # Test that health endpoints return expected JSON structure
        try:
            response = self.session.get(f"{self.base_url}/api/health", timeout=self.timeout)
            if response.status_code == 200:
                data = response.json()
                required_fields = ['status', 'timestamp', 'service']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    self.log_result(
                        "Health Response Format",
                        True,
                        "Health response contains all required fields"
                    )
                else:
                    self.log_result(
                        "Health Response Format",
                        False,
                        f"Health response missing fields: {missing_fields}"
                    )
            else:
                self.log_result(
                    "Health Response Format",
                    False,
                    f"Could not test response format (status: {response.status_code})"
                )
        except Exception as e:
            self.log_result(
                "Health Response Format",
                False,
                f"Response format test failed: {str(e)}"
            )
    
    def test_performance_benchmarks(self):
        """Test that performance is within acceptable ranges"""
        
        # Test response times for health endpoints
        response_times = []
        for i in range(5):
            start_time = time.time()
            try:
                response = self.session.get(f"{self.base_url}/api/health", timeout=self.timeout)
                response_time = time.time() - start_time
                if response.status_code == 200:
                    response_times.append(response_time)
            except:
                pass
            time.sleep(0.5)  # Small delay between requests
        
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            
            if avg_response_time < 2.0 and max_response_time < 5.0:
                self.log_result(
                    "Performance Benchmark",
                    True,
                    f"Average response time: {avg_response_time:.2f}s, Max: {max_response_time:.2f}s"
                )
            else:
                self.log_result(
                    "Performance Benchmark",
                    False,
                    f"Performance below threshold - Avg: {avg_response_time:.2f}s, Max: {max_response_time:.2f}s"
                )
        else:
            self.log_result(
                "Performance Benchmark",
                False,
                "Could not measure performance - no successful requests"
            )
    
    def run_all_tests(self):
        """Run all compatibility tests"""
        print("🚀 Starting ECS Deployment Compatibility Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Run all test suites
        self.test_frontend_health_endpoints()
        self.test_agentcore_endpoints()
        self.test_admin_api_endpoints()
        self.test_load_balancer_routing()
        self.test_response_format_consistency()
        self.test_performance_benchmarks()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 Test Results Summary")
        print("=" * 60)
        
        passed_tests = [r for r in self.results if r.passed]
        failed_tests = [r for r in self.results if not r.passed]
        
        print(f"Total Tests: {len(self.results)}")
        print(f"Passed: {len(passed_tests)} ✅")
        print(f"Failed: {len(failed_tests)} ❌")
        
        if failed_tests:
            print("\n❌ Failed Tests:")
            for test in failed_tests:
                print(f"  - {test.test_name}: {test.message}")
        
        success_rate = len(passed_tests) / len(self.results) * 100
        print(f"\nSuccess Rate: {success_rate:.1f}%")
        
        if success_rate >= 90:
            print("🎉 ECS deployment compatibility validated!")
            return True
        else:
            print("⚠️ ECS deployment has compatibility issues")
            return False

def main():
    """Main function to run compatibility tests"""
    if len(sys.argv) != 2:
        print("Usage: python test_ecs_deployment_compatibility.py <ALB_DNS_NAME>")
        print("Example: python test_ecs_deployment_compatibility.py smart-allergen-alb-123456789.us-west-2.elb.amazonaws.com")
        sys.exit(1)
    
    alb_dns = sys.argv[1]
    base_url = f"http://{alb_dns}"
    
    tester = ECSCompatibilityTester(base_url)
    success = tester.run_all_tests()
    
    # Export results to JSON for further analysis
    results_data = {
        'base_url': base_url,
        'timestamp': time.time(),
        'total_tests': len(tester.results),
        'passed_tests': len([r for r in tester.results if r.passed]),
        'failed_tests': len([r for r in tester.results if not r.passed]),
        'success_rate': len([r for r in tester.results if r.passed]) / len(tester.results) * 100,
        'results': [
            {
                'test_name': r.test_name,
                'passed': r.passed,
                'message': r.message,
                'execution_time': r.execution_time
            }
            for r in tester.results
        ]
    }
    
    with open('ecs_compatibility_test_results.json', 'w') as f:
        json.dump(results_data, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: ecs_compatibility_test_results.json")
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()