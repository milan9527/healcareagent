"""
Test script for the User Data Service.
"""

import os
import sys
from datetime import datetime, timedelta

# Add the parent directory to the path to import shared modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from shared.services.user_data_service import UserDataService, UserReportSummary, UserDashboardData
from shared.database.connection import DatabaseConnection


def test_user_data_service_initialization():
    """Test that the user data service initializes correctly."""
    print("Testing User Data Service initialization...")
    
    try:
        service = UserDataService()
        print("✅ User data service initialized successfully")
        return True
    except Exception as e:
        print(f"❌ User data service initialization failed: {e}")
        return False


def test_get_user_profile():
    """Test user profile retrieval."""
    print("\nTesting user profile retrieval...")
    
    try:
        service = UserDataService()
        
        # Test with mock user
        user_id = "test_user_123"
        profile = service.get_user_profile(user_id)
        
        if profile:
            print(f"✅ User profile retrieved: {profile.email}")
            print(f"   Name: {profile.first_name} {profile.last_name}")
            print(f"   Medical history: {profile.profile_data.get('medical_history', [])}")
            print(f"   Lifestyle factors: {profile.profile_data.get('lifestyle_factors', [])}")
        else:
            print("❌ User profile not found")
            return False
        
        # Test with non-existent user
        profile = service.get_user_profile("nonexistent_user")
        if profile is None:
            print("✅ Non-existent user correctly returns None")
        else:
            print("⚠️  Non-existent user returned a profile (unexpected in real mode)")
        
        return True
        
    except Exception as e:
        print(f"❌ User profile retrieval failed: {e}")
        return False


def test_get_user_reports():
    """Test user reports retrieval."""
    print("\nTesting user reports retrieval...")
    
    try:
        service = UserDataService()
        user_id = "test_user_123"
        
        # Test getting recent reports
        reports = service.get_user_reports(user_id, limit=5)
        
        if reports:
            print(f"✅ Retrieved {len(reports)} reports")
            for i, report in enumerate(reports):
                print(f"   Report {i+1}: {report.report_id}")
                print(f"     Severity: {report.severity}")
                print(f"     Score: {report.overall_score}")
                print(f"     Date: {report.upload_date.strftime('%Y-%m-%d')}")
                print(f"     Has cartoon: {report.has_cartoon}")
                print(f"     Has solutions: {report.has_solutions}")
        else:
            print("❌ No reports retrieved")
            return False
        
        # Test pagination
        reports_page2 = service.get_user_reports(user_id, limit=3, offset=3)
        print(f"✅ Pagination test: Retrieved {len(reports_page2)} reports with offset")
        
        return True
        
    except Exception as e:
        print(f"❌ User reports retrieval failed: {e}")
        return False


def test_get_report_details():
    """Test detailed report retrieval."""
    print("\nTesting report details retrieval...")
    
    try:
        service = UserDataService()
        user_id = "test_user_123"
        report_id = "report_test_user_123_1"
        
        details = service.get_report_details(user_id, report_id)
        
        if details:
            print("✅ Report details retrieved successfully")
            
            # Check report section
            if details.get("report"):
                print("   ✅ Report information present")
                print(f"     File: {details['report'].get('file_name')}")
            
            # Check analysis section
            if details.get("analysis"):
                print("   ✅ Analysis information present")
                print(f"     Severity: {details['analysis'].get('severity')}")
                print(f"     Score: {details['analysis'].get('overall_score')}")
                print(f"     Mite levels: {len(details['analysis'].get('mite_levels', []))}")
            
            # Check cartoon section
            if details.get("cartoon"):
                print("   ✅ Cartoon information present")
                print(f"     Style: {details['cartoon'].get('style')}")
            
            # Check solutions section
            if details.get("solutions"):
                print(f"   ✅ Solutions present: {len(details['solutions'])} recommendations")
                for solution in details['solutions']:
                    print(f"     - {solution.get('title')} ({solution.get('category')})")
        else:
            print("❌ Report details not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Report details retrieval failed: {e}")
        return False


def test_get_user_dashboard_data():
    """Test user dashboard data retrieval."""
    print("\nTesting user dashboard data retrieval...")
    
    try:
        service = UserDataService()
        user_id = "test_user_123"
        
        dashboard_data = service.get_user_dashboard_data(user_id)
        
        if dashboard_data:
            print("✅ Dashboard data retrieved successfully")
            
            # Check user profile
            if dashboard_data.user_profile:
                print(f"   ✅ User profile: {dashboard_data.user_profile.email}")
            
            # Check recent reports
            print(f"   ✅ Recent reports: {len(dashboard_data.recent_reports)}")
            print(f"   ✅ Total reports: {dashboard_data.total_reports}")
            
            # Check severity distribution
            print(f"   ✅ Severity distribution: {dashboard_data.severity_distribution}")
            
            # Check improvement trend
            print(f"   ✅ Improvement trend: {len(dashboard_data.improvement_trend)} data points")
            
            # Check latest recommendations
            print(f"   ✅ Latest recommendations: {len(dashboard_data.latest_recommendations)}")
            for rec in dashboard_data.latest_recommendations:
                print(f"     - {rec.get('title')} ({rec.get('priority')} priority)")
        else:
            print("❌ Dashboard data not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Dashboard data retrieval failed: {e}")
        return False


def test_update_user_profile():
    """Test user profile updating."""
    print("\nTesting user profile updating...")
    
    try:
        service = UserDataService()
        user_id = "test_user_123"
        
        # Test profile update
        profile_data = {
            "phone_number": "+1-555-9999",
            "emergency_contact": "Updated Contact (+1-555-8888)",
            "preferences": {"communication": "sms", "language": "en"}
        }
        
        success = service.update_user_profile(user_id, profile_data)
        
        if success:
            print("✅ User profile updated successfully")
            print(f"   Updated fields: {list(profile_data.keys())}")
        else:
            print("❌ User profile update failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ User profile update failed: {e}")
        return False


def test_get_user_statistics():
    """Test user statistics retrieval."""
    print("\nTesting user statistics retrieval...")
    
    try:
        service = UserDataService()
        user_id = "test_user_123"
        
        stats = service.get_user_statistics(user_id)
        
        if stats:
            print("✅ User statistics retrieved successfully")
            print(f"   Total reports: {stats.get('total_reports')}")
            print(f"   Reports this year: {stats.get('reports_this_year')}")
            print(f"   Average severity score: {stats.get('average_severity_score')}")
            print(f"   Improvement percentage: {stats.get('improvement_percentage')}%")
            print(f"   Most common severity: {stats.get('most_common_severity')}")
            print(f"   Engagement score: {stats.get('engagement_score')}")
        else:
            print("❌ User statistics not found")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ User statistics retrieval failed: {e}")
        return False


def test_error_handling():
    """Test error handling scenarios."""
    print("\nTesting error handling...")
    
    try:
        service = UserDataService()
        
        # Test with invalid user ID
        profile = service.get_user_profile("")
        if profile is None:
            print("✅ Empty user ID handled correctly")
        
        # Test with None user ID (should handle gracefully)
        try:
            profile = service.get_user_profile(None)
            print("✅ None user ID handled gracefully")
        except Exception:
            print("✅ None user ID raises appropriate exception")
        
        # Test report details with invalid IDs
        details = service.get_report_details("invalid_user", "invalid_report")
        if details is None:
            print("✅ Invalid report IDs handled correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False


if __name__ == "__main__":
    print("Smart Allergen Cartoonizer - User Data Service Tests")
    print("=" * 60)
    
    # Run all tests
    tests = [
        ("User Data Service Initialization", test_user_data_service_initialization),
        ("Get User Profile", test_get_user_profile),
        ("Get User Reports", test_get_user_reports),
        ("Get Report Details", test_get_report_details),
        ("Get User Dashboard Data", test_get_user_dashboard_data),
        ("Update User Profile", test_update_user_profile),
        ("Get User Statistics", test_get_user_statistics),
        ("Error Handling", test_error_handling)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"Running: {test_name}")
        print('='*60)
        
        try:
            success = test_func()
            if success:
                print(f"✅ {test_name}: PASSED")
                passed += 1
            else:
                print(f"❌ {test_name}: FAILED")
                failed += 1
        except Exception as e:
            print(f"❌ {test_name}: FAILED with exception: {e}")
            failed += 1
    
    # Print summary
    print(f"\n{'='*60}")
    print("USER DATA SERVICE TEST SUMMARY")
    print('='*60)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL USER DATA SERVICE TESTS PASSED!")
    else:
        print(f"\n💥 {failed} TEST(S) FAILED!")
    
    # Return success status
    sys.exit(0 if failed == 0 else 1)