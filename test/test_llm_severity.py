#!/usr/bin/env python3
"""
Test LLM-based severity scoring fallback.
"""

import sys
sys.path.append('/home/ec2-user/project/HealthcareAgent/smart-allergen-cartoonizer/agents/patient-agent')

from enhanced_main import EnhancedPatientAgent

def test_llm_severity():
    agent = EnhancedPatientAgent()
    
    # Test cases
    test_cases = [
        ("No medical content here, just random text", 0),
        ("Patient has severe cat allergy with very high IgE levels", 4),
        ("Mild pollen sensitivity detected", 1),
        ("Multiple high-grade allergies to dust mites, cats, and peanuts", 5)
    ]
    
    for content, expected_range in test_cases:
        score = agent._get_llm_severity_score(content)
        print(f"Content: {content[:50]}...")
        print(f"LLM Severity Score: {score}")
        print(f"Expected range: around {expected_range}")
        print("---")

if __name__ == "__main__":
    test_llm_severity()
