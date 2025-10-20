#!/usr/bin/env python3
"""
Test script for the geography resolution system.
"""

import sys
import os
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from geography import GeographyResolver
from geography.models import GeographyType

load_dotenv()

def test_fips_loader():
    """Test the FIPS data loader."""
    print("🗺️  Testing FIPS Data Loader")
    print("=" * 50)
    
    try:
        resolver = GeographyResolver()
        loader = resolver.fips_loader
        
        # Test state lookups
        print("✅ FIPS loader created successfully")
        print(f"✅ Loaded {len(loader.states)} states")
        print(f"✅ Loaded {len(loader.counties)} counties")
        
        # Test specific lookups
        ca_state = loader.get_state_by_abbr("CA")
        if ca_state:
            print(f"✅ California lookup: {ca_state.state_name} (FIPS: {ca_state.state_fips})")
        
        tx_state = loader.get_state_by_name("Texas")
        if tx_state:
            print(f"✅ Texas lookup: {tx_state.state_name} (FIPS: {tx_state.state_fips})")
        
        # Test comprehensive coverage
        print(f"✅ Total states available: {resolver.get_state_count()}")
        print(f"✅ Total counties available: {resolver.get_county_count()}")
        
        # Show a few examples of states
        all_states = resolver.list_all_states()
        print(f"✅ Sample states: {[s['name'] for s in all_states[:5]]}...")
        print(f"✅ Sample states: {[s['name'] for s in all_states[-5:]]}...")
        
        # Test county lookup
        la_county = loader.get_county_by_name("Los Angeles", "CA")
        if la_county:
            print(f"✅ Los Angeles County lookup: {la_county[0].county_name} (FIPS: {la_county[0].full_fips})")
        
        # Test county search
        la_county_search = loader.search_counties("Los Angeles", "CA")
        if la_county_search:
            print(f"✅ Los Angeles County search: {la_county_search[0].county_name} (FIPS: {la_county_search[0].full_fips})")
        
    except Exception as e:
        print(f"❌ FIPS loader test failed: {e}")

def test_geography_resolution():
    """Test the geography resolution system."""
    print("\n🔍 Testing Geography Resolution")
    print("=" * 50)
    
    try:
        resolver = GeographyResolver()
        
        # Test queries with various states
        test_queries = [
            "Give me poverty data for California",
            "Show me population data for Texas counties",
            "What's the median income in Los Angeles County, CA?",
            "Give me demographic data for New York",
            "Show me housing data for Florida",
            "Give me data for Alaska",
            "Show me statistics for Hawaii",
            "What about Vermont?",
            "Give me info for Wyoming"
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            result = resolver.resolve_query(query)
            
            if result.matches:
                print(f"✅ Found {len(result.matches)} matches:")
                for match in result.matches:
                    print(f"  - {match.name} ({match.type.value}): FIPS {match.state_fips}, confidence {match.confidence:.2f}")
                
                if result.primary_match:
                    print(f"  Primary match: {result.primary_match.name}")
            else:
                print("❌ No matches found")
            
            if result.unresolved_terms:
                print(f"⚠️  Unresolved terms: {result.unresolved_terms}")
        
    except Exception as e:
        print(f"❌ Geography resolution test failed: {e}")

def test_direct_lookups():
    """Test direct FIPS lookups."""
    print("\n📍 Testing Direct FIPS Lookups")
    print("=" * 50)
    
    try:
        resolver = GeographyResolver()
        
        # Test state FIPS lookups (comprehensive)
        test_states = ["California", "CA", "Texas", "TX", "Florida", "FL", "Alaska", "AK", "Hawaii", "HI", "Vermont", "VT", "Wyoming", "WY"]
        
        for state in test_states:
            fips = resolver.get_state_fips(state)
            if fips:
                print(f"✅ {state} -> FIPS {fips}")
            else:
                print(f"❌ {state} -> Not found")
        
        # Test county FIPS lookups
        test_counties = [
            ("Los Angeles", "CA"),
            ("Harris", "TX"),
            ("Miami-Dade", "FL"),
            ("Cook", "IL"),
            ("King", "WA")
        ]
        
        for county, state in test_counties:
            fips = resolver.get_county_fips(county, state)
            if fips:
                print(f"✅ {county} County, {state} -> FIPS {fips}")
            else:
                print(f"❌ {county} County, {state} -> Not found")
        
    except Exception as e:
        print(f"❌ Direct lookup test failed: {e}")

def main():
    """Run all geography tests."""
    print("🗺️  Testing Geography Resolution System")
    print("=" * 60)
    
    test_fips_loader()
    test_geography_resolution()
    test_direct_lookups()
    
    print("\n✅ All geography tests completed!")

if __name__ == "__main__":
    main() 