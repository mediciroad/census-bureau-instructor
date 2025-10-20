#!/usr/bin/env python3
"""
Test script to verify TIGER2024 tract download functionality.
"""

import sys
import os
sys.path.append('src')

from visualization.tiger_loader import TigerLineLoader

def test_tiger2024_tracts():
    """Test TIGER2024 tract download for different states."""
    print("🧪 Testing TIGER2024 Tract Download Functionality")
    print("=" * 60)
    
    # Initialize the loader
    loader = TigerLineLoader()
    
    # Test states
    test_states = [
        ('11', 'Washington DC'),  # Small file (359K)
        ('06', 'California'),     # Large file (31M)
        ('48', 'Texas'),          # Large file (31M)
        ('12', 'Florida'),        # Medium file (13M)
    ]
    
    for state_fips, state_name in test_states:
        print(f"\n🗺️  Testing {state_name} (FIPS: {state_fips})")
        print("-" * 40)
        
        # Generate URL
        url = loader._get_tiger2024_tract_url(state_fips)
        print(f"📡 URL: {url}")
        
        # Try to download and process
        try:
            geojson_data = loader._download_and_process_tiger2024_tract(url, state_fips)
            
            if geojson_data:
                print(f"✅ Success! Loaded {len(geojson_data.get('features', []))} tract features")
                
                # Show sample properties
                if geojson_data.get('features'):
                    first_feature = geojson_data['features'][0]
                    if 'properties' in first_feature:
                        props = first_feature['properties']
                        print(f"🔍 Sample properties: {list(props.keys())[:5]}")
                        
                        # Check for key fields
                        key_fields = ['GEOID', 'TRACT', 'NAME', 'STATE', 'COUNTY']
                        for field in key_fields:
                            if field in props:
                                print(f"  {field}: {props[field]}")
            else:
                print(f"❌ Failed to process tract data")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()  # Empty line for readability

if __name__ == "__main__":
    test_tiger2024_tracts() 