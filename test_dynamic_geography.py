#!/usr/bin/env python3
"""
Test script to demonstrate dynamic geography fallback functionality.
"""

import sys
import os
sys.path.append('src')

from src.pipeline.generalized_processor import GeneralizedCensusProcessor

def test_dynamic_geography_fallback():
    """Test various geography scenarios with fallback logic."""
    
    processor = GeneralizedCensusProcessor()
    
    test_cases = [
        {
            "query": "Give me the unemployment rate by state legislative district (lower chamber) in washington dc",
            "description": "DC doesn't have lower chamber districts, should fallback to upper chamber"
        },
        {
            "query": "Give me the unemployment rate by state legislative district (lower chamber) in california", 
            "description": "California has lower chamber districts, should work directly"
        },
        {
            "query": "Give me the unemployment rate by metropolitan statistical area in alaska",
            "description": "Alaska may not have MSA data, should fallback to county"
        },
        {
            "query": "Give me the unemployment rate by congressional district in new york",
            "description": "New York has congressional districts, should work directly"
        }
    ]
    
    print("🧪 Testing Dynamic Geography Fallback Logic")
    print("=" * 60)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {test_case['description']}")
        print("-" * 50)
        
        try:
            api_query, url = processor.process_query(test_case['query'])
            
            print(f"✅ Generated URL: {url}")
            
            # Test the API call
            result = processor.test_api_call(url)
            if result['success']:
                print(f"✅ API call successful! Found {len(result['data'])-1} records")
            else:
                print(f"❌ API call failed: {result['error']}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()

if __name__ == "__main__":
    test_dynamic_geography_fallback() 