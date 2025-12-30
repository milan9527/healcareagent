"""
User Data Service for retrieving and formatting user data for frontend display.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

from ..database.connection import DatabaseConnection
from ..database.data_access import DataAccessLayer
from ..models.user_profile import UserProfile
from ..models.allergen_report import AllergenReport
from ..models.allergen_analysis import AllergenAnalysis
from ..models.cartoon_profile import CartoonProfile
from ..models.treatment_solution import TreatmentSolution

logger = logging.getLogger(__name__)


@dataclass
class UserReportSummary:
    """Summary of a user's allergen report."""
    report_id: str
    upload_date: datetime
    severity: str
    overall_score: float
    confidence: float
    has_cartoon: bool
    has_solutions: bool
    file_name: str


@dataclass
class UserDashboardData:
    """Complete dashboard data for a user."""
    user_profile: UserProfile
    recent_reports: List[UserReportSummary]
    total_reports: int
    severity_distribution: Dict[str, int]
    improvement_trend: List[Dict[str, Any]]
    latest_recommendations: List[Dict[str, Any]]


class UserDataService:
    """Service for retrieving and formatting user data."""
    
    def __init__(self, db_connection: DatabaseConnection = None):
        """Initialize the user data service."""
        self.db_connection = db_connection or DatabaseConnection()
        self.data_access = DataAccessLayer(self.db_connection)
        logger.info("User data service initialized")
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """
        Retrieve user profile by ID.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            UserProfile object or None if not found
        """
        try:
            # In mock mode, return a sample profile
            if self.db_connection.mock_mode:
                logger.info(f"MOCK: Retrieving user profile for {user_id}")
                return UserProfile(
                    user_id=user_id,
                    email=f"{user_id}@example.com",
                    first_name="John",
                    last_name="Doe",
                    user_type="patient",
                    cognito_user_id=f"cognito_{user_id}",
                    profile_data={
                        "date_of_birth": "1985-05-15",
                        "phone_number": "+1-555-0123",
                        "address": "123 Main St, Anytown, USA",
                        "emergency_contact": "Jane Doe (+1-555-0124)",
                        "medical_history": ["asthma", "seasonal allergies"],
                        "current_medications": ["albuterol", "loratadine"],
                        "allergies": ["peanuts", "shellfish"],
                        "lifestyle_factors": ["pet_owner", "urban_environment"]
                    },
                    privacy_settings={
                        "communication": "email",
                        "language": "en"
                    }
                )
            
            # Real database query would go here
            return self.data_access.get_user_profile(user_id)
            
        except Exception as e:
            logger.error(f"Error retrieving user profile {user_id}: {e}")
            return None
    
    def get_user_reports(self, user_id: str, limit: int = 10, offset: int = 0) -> List[UserReportSummary]:
        """
        Retrieve user's allergen reports with summary information.
        
        Args:
            user_id: The user's unique identifier
            limit: Maximum number of reports to return
            offset: Number of reports to skip
            
        Returns:
            List of UserReportSummary objects
        """
        try:
            # In mock mode, return sample reports
            if self.db_connection.mock_mode:
                logger.info(f"MOCK: Retrieving {limit} reports for user {user_id} (offset: {offset})")
                
                sample_reports = []
                for i in range(min(limit, 5)):  # Return up to 5 sample reports
                    report_date = datetime.now() - timedelta(days=i * 30)
                    severity = ["low", "moderate", "high", "severe"][i % 4]
                    
                    sample_reports.append(UserReportSummary(
                        report_id=f"report_{user_id}_{i+1}",
                        upload_date=report_date,
                        severity=severity,
                        overall_score=7.5 - (i * 0.5),
                        confidence=0.95 - (i * 0.05),
                        has_cartoon=True,
                        has_solutions=True,
                        file_name=f"allergen_test_{i+1}.pdf"
                    ))
                
                return sample_reports
            
            # Real database query would go here
            reports = self.data_access.get_user_reports(user_id, limit, offset)
            return [self._format_report_summary(report) for report in reports]
            
        except Exception as e:
            logger.error(f"Error retrieving reports for user {user_id}: {e}")
            return []
    
    def get_report_details(self, user_id: str, report_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve detailed information for a specific report.
        
        Args:
            user_id: The user's unique identifier
            report_id: The report's unique identifier
            
        Returns:
            Dictionary with complete report details
        """
        try:
            # In mock mode, return sample report details
            if self.db_connection.mock_mode:
                logger.info(f"MOCK: Retrieving report details for {report_id}")
                
                return {
                    "report": {
                        "report_id": report_id,
                        "user_id": user_id,
                        "upload_date": datetime.now().isoformat(),
                        "file_name": "sample_report.pdf",
                        "file_size": 1024000,
                        "file_type": "application/pdf"
                    },
                    "analysis": {
                        "analysis_id": f"analysis_{report_id}",
                        "severity": "moderate",
                        "overall_score": 6.5,
                        "confidence": 0.92,
                        "mite_levels": [
                            {"allergen": "Der p 1", "level": 15.2, "unit": "μg/g"},
                            {"allergen": "Der p 2", "level": 8.7, "unit": "μg/g"}
                        ],
                        "risk_factors": ["high_humidity", "carpet_flooring"],
                        "recommendations": [
                            "Use allergen-proof mattress covers",
                            "Maintain humidity below 50%",
                            "Wash bedding in hot water weekly"
                        ]
                    },
                    "cartoon": {
                        "cartoon_id": f"cartoon_{report_id}",
                        "style": "friendly",
                        "image_url": f"https://mock-bucket.s3.amazonaws.com/cartoons/{report_id}.png",
                        "generated_date": datetime.now().isoformat()
                    },
                    "solutions": [
                        {
                            "category": "environmental_control",
                            "title": "Bedroom Environment Control",
                            "description": "Comprehensive bedroom allergen reduction strategy",
                            "priority": "high",
                            "evidence_level": "strong"
                        },
                        {
                            "category": "medication",
                            "title": "Antihistamine Therapy",
                            "description": "Daily antihistamine for symptom management",
                            "priority": "medium",
                            "evidence_level": "moderate"
                        }
                    ]
                }
            
            # Real database queries would go here
            report = self.data_access.get_allergen_report(report_id)
            analysis = self.data_access.get_allergen_analysis(report_id)
            cartoon = self.data_access.get_cartoon_profile(report_id)
            solutions = self.data_access.get_treatment_solutions(report_id)
            
            return self._format_report_details(report, analysis, cartoon, solutions)
            
        except Exception as e:
            logger.error(f"Error retrieving report details {report_id}: {e}")
            return None
    
    def get_user_dashboard_data(self, user_id: str) -> Optional[UserDashboardData]:
        """
        Retrieve complete dashboard data for a user.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            UserDashboardData object with all dashboard information
        """
        try:
            # Get user profile
            user_profile = self.get_user_profile(user_id)
            if not user_profile:
                return None
            
            # Get recent reports
            recent_reports = self.get_user_reports(user_id, limit=5)
            
            # Calculate statistics
            total_reports = self._get_total_report_count(user_id)
            severity_distribution = self._calculate_severity_distribution(user_id)
            improvement_trend = self._calculate_improvement_trend(user_id)
            latest_recommendations = self._get_latest_recommendations(user_id)
            
            return UserDashboardData(
                user_profile=user_profile,
                recent_reports=recent_reports,
                total_reports=total_reports,
                severity_distribution=severity_distribution,
                improvement_trend=improvement_trend,
                latest_recommendations=latest_recommendations
            )
            
        except Exception as e:
            logger.error(f"Error retrieving dashboard data for user {user_id}: {e}")
            return None
    
    def update_user_profile(self, user_id: str, profile_data: Dict[str, Any]) -> bool:
        """
        Update user profile information.
        
        Args:
            user_id: The user's unique identifier
            profile_data: Dictionary with updated profile fields
            
        Returns:
            True if update was successful, False otherwise
        """
        try:
            # In mock mode, simulate successful update
            if self.db_connection.mock_mode:
                logger.info(f"MOCK: Updating profile for user {user_id}")
                logger.info(f"MOCK: Profile data: {profile_data}")
                return True
            
            # Real database update would go here
            return self.data_access.update_user_profile(user_id, profile_data)
            
        except Exception as e:
            logger.error(f"Error updating user profile {user_id}: {e}")
            return False
    
    def get_user_statistics(self, user_id: str) -> Dict[str, Any]:
        """
        Get statistical information about a user's allergen management.
        
        Args:
            user_id: The user's unique identifier
            
        Returns:
            Dictionary with user statistics
        """
        try:
            # In mock mode, return sample statistics
            if self.db_connection.mock_mode:
                logger.info(f"MOCK: Calculating statistics for user {user_id}")
                
                return {
                    "total_reports": 12,
                    "reports_this_year": 8,
                    "average_severity_score": 6.2,
                    "improvement_percentage": 15.3,
                    "last_report_date": (datetime.now() - timedelta(days=7)).isoformat(),
                    "most_common_severity": "moderate",
                    "cartoons_generated": 12,
                    "solutions_provided": 48,
                    "engagement_score": 0.85
                }
            
            # Real calculations would go here
            return self._calculate_user_statistics(user_id)
            
        except Exception as e:
            logger.error(f"Error calculating statistics for user {user_id}: {e}")
            return {}
    
    def _format_report_summary(self, report: AllergenReport) -> UserReportSummary:
        """Format a report into a summary object."""
        # This would extract summary information from the full report
        return UserReportSummary(
            report_id=report.report_id,
            upload_date=report.upload_date,
            severity="moderate",  # Would be extracted from analysis
            overall_score=6.5,    # Would be extracted from analysis
            confidence=0.92,      # Would be extracted from analysis
            has_cartoon=True,     # Would check if cartoon exists
            has_solutions=True,   # Would check if solutions exist
            file_name=report.original_filename
        )
    
    def _format_report_details(self, report: AllergenReport, analysis: AllergenAnalysis, 
                             cartoon: CartoonProfile, solutions: List[TreatmentSolution]) -> Dict[str, Any]:
        """Format complete report details."""
        return {
            "report": report.dict() if report else None,
            "analysis": analysis.dict() if analysis else None,
            "cartoon": cartoon.dict() if cartoon else None,
            "solutions": [solution.dict() for solution in solutions] if solutions else []
        }
    
    def _get_total_report_count(self, user_id: str) -> int:
        """Get total number of reports for a user."""
        if self.db_connection.mock_mode:
            return 12  # Mock count
        
        # Real database query would go here
        return self.data_access.get_user_report_count(user_id)
    
    def _calculate_severity_distribution(self, user_id: str) -> Dict[str, int]:
        """Calculate distribution of severity levels for a user."""
        if self.db_connection.mock_mode:
            return {
                "low": 2,
                "moderate": 6,
                "high": 3,
                "severe": 1
            }
        
        # Real calculation would go here
        return self.data_access.get_severity_distribution(user_id)
    
    def _calculate_improvement_trend(self, user_id: str) -> List[Dict[str, Any]]:
        """Calculate improvement trend over time."""
        if self.db_connection.mock_mode:
            trend_data = []
            for i in range(6):  # Last 6 months
                month_date = datetime.now() - timedelta(days=i * 30)
                trend_data.append({
                    "month": month_date.strftime("%Y-%m"),
                    "average_score": 7.0 - (i * 0.2),
                    "report_count": 2 if i < 4 else 1
                })
            return list(reversed(trend_data))
        
        # Real calculation would go here
        return self.data_access.get_improvement_trend(user_id)
    
    def _get_latest_recommendations(self, user_id: str) -> List[Dict[str, Any]]:
        """Get latest recommendations for a user."""
        if self.db_connection.mock_mode:
            return [
                {
                    "category": "environmental_control",
                    "title": "Humidity Control",
                    "description": "Maintain indoor humidity below 50%",
                    "priority": "high",
                    "date_provided": datetime.now().isoformat()
                },
                {
                    "category": "lifestyle",
                    "title": "Bedding Management",
                    "description": "Wash bedding weekly in hot water (>60°C)",
                    "priority": "medium",
                    "date_provided": datetime.now().isoformat()
                }
            ]
        
        # Real query would go here
        return self.data_access.get_latest_recommendations(user_id)
    
    def _calculate_user_statistics(self, user_id: str) -> Dict[str, Any]:
        """Calculate comprehensive user statistics."""
        # Real implementation would aggregate data from multiple tables
        return {}