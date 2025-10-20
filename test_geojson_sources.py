#!/usr/bin/env python3
"""
Test script to verify all GeoJSON sources and TIGER/Line services.
This will help us identify which sources actually work and which need fallbacks.
"""

import requests
import json
import time
from typing import Dict, List, Optional, Tuple

# State FIPS code lookup table for TIGER/Line data
STATE_FIPS_LOOKUP = {
    '01': 'Alabama', '02': 'Alaska', '04': 'Arizona', '05': 'Arkansas', '06': 'California',
    '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware', '11': 'District of Columbia',
    '12': 'Florida', '13': 'Georgia', '15': 'Hawaii', '16': 'Idaho', '17': 'Illinois',
    '18': 'Indiana', '19': 'Iowa', '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana',
    '23': 'Maine', '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota',
    '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska', '32': 'Nevada',
    '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico', '36': 'New York',
    '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio', '40': 'Oklahoma',
    '41': 'Oregon', '42': 'Pennsylvania', '44': 'Rhode Island', '45': 'South Carolina',
    '46': 'South Dakota', '47': 'Tennessee', '48': 'Texas', '49': 'Utah', '50': 'Vermont',
    '51': 'Virginia', '53': 'Washington', '54': 'West Virginia', '55': 'Wisconsin',
    '56': 'Wyoming', '72': 'Puerto Rico'
}

# Available SLDU (State Legislative District Upper) states based on Census directory
AVAILABLE_SLDU_STATES = {
    '01', '02', '04', '05', '06', '08', '09', '10', '11', '12', '13', '15', '16', '17',
    '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31',
    '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', '42', '44', '45', '46',
    '47', '48', '49', '50', '51', '53', '54', '55', '56', '72'
}

def get_state_name(fips: str) -> str:
    """Get state name from FIPS code."""
    return STATE_FIPS_LOOKUP.get(fips, f"Unknown State ({fips})")

def get_available_sldu_states() -> List[Tuple[str, str]]:
    """Get list of available SLDU states with names."""
    return [(fips, get_state_name(fips)) for fips in sorted(AVAILABLE_SLDU_STATES)]

def get_sldu_url(state_fips: str) -> Optional[str]:
    """Get SLDU URL for a specific state FIPS code."""
    if state_fips in AVAILABLE_SLDU_STATES:
        return f'https://www2.census.gov/geo/tiger/TIGER2024/SLDU/tl_2024_{state_fips}_sldu.zip'
    return None

def get_geography_url(geography_type: str, state_fips: str = None) -> Optional[str]:
    """
    Get TIGER/Line URL for a specific geography type and state.
    
    Args:
        geography_type: Type of geography (tract, bg, place, sldu, sldl)
        state_fips: State FIPS code (required for state-specific geographies)
        
    Returns:
        URL string or None if not available
    """
    base_url = "https://www2.census.gov/geo/tiger/TIGER2024"
    
    if geography_type == 'sldu':
        if state_fips and state_fips in AVAILABLE_SLDU_STATES:
            return f'{base_url}/SLDU/tl_2024_{state_fips}_sldu.zip'
        return None
    elif geography_type == 'tract':
        if state_fips:
            return f'{base_url}/TRACT/tl_2024_{state_fips}_tract.zip'
        return None
    elif geography_type == 'bg':
        if state_fips:
            return f'{base_url}/BG/tl_2024_{state_fips}_bg.zip'
        return None
    elif geography_type == 'place':
        if state_fips:
            return f'{base_url}/PLACE/tl_2024_{state_fips}_place.zip'
        return None
    elif geography_type == 'county':
        return f'{base_url}/COUNTY/tl_2024_us_county.zip'
    elif geography_type == 'zcta':
        return f'{base_url}/ZCTA5/tl_2024_us_zcta520.zip'
    
    return None

def test_url(url: str, timeout: int = 10, verify_ssl: bool = True) -> Tuple[bool, str, Optional[Dict]]:
    """
    Test a URL and return success status, message, and data if successful.
    
    Args:
        url: URL to test
        timeout: Request timeout in seconds
        verify_ssl: Whether to verify SSL certificates
        
    Returns:
        Tuple of (success, message, data)
    """
    try:
        print(f"🔍 Testing: {url}")
        response = requests.get(url, timeout=timeout, verify=verify_ssl)
        
        if response.status_code == 200:
            # Check if it's a zip file (Census TIGER/Line data)
            if url.endswith('.zip'):
                content_length = len(response.content)
                return True, f"✅ Success: ZIP file ({content_length} bytes)", None
            
            # Try to parse as JSON for GeoJSON
            try:
                data = response.json()
                if 'features' in data:
                    feature_count = len(data['features'])
                    return True, f"✅ Success: {feature_count} features", data
                else:
                    return False, f"❌ No 'features' key found", None
            except json.JSONDecodeError:
                return False, f"❌ Invalid JSON response", None
        else:
            return False, f"❌ HTTP {response.status_code}: {response.reason}", None
            
    except requests.exceptions.Timeout:
        return False, "❌ Timeout", None
    except requests.exceptions.RequestException as e:
        return False, f"❌ Request failed: {e}", None
    except Exception as e:
        return False, f"❌ Unexpected error: {e}", None

def test_tiger_line_service(service: str, layer: str, state_fips: str = "06") -> Tuple[bool, str]:
    """
    Test a TIGER/Line service endpoint.
    
    Args:
        service: Service name
        layer: Layer number
        state_fips: State FIPS code to test with
        
    Returns:
        Tuple of (success, message)
    """
    base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb"
    url = f"{base_url}/{service}/MapServer/{layer}/query"
    
    params = {
        'where': f"STATE='{state_fips}'",
        'outFields': '*',
        'outSR': '4326',
        'f': 'geojson'
    }
    
    param_string = '&'.join([f"{k}={v}" for k, v in params.items()])
    full_url = f"{url}?{param_string}"
    
    return test_url(full_url)

def main():
    """Test all GeoJSON sources and TIGER/Line services."""
    print("🌐 Testing All GeoJSON Sources and TIGER/Line Services")
    print("=" * 60)
    
    # Test hardcoded GeoJSON sources
    print("\n📊 Testing Hardcoded GeoJSON Sources:")
    print("-" * 40)
    
    hardcoded_sources = {
        'us': 'https://raw.githubusercontent.com/holtzy/D3-graph-gallery/master/DATA/world.geojson',
        'county': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
        'metropolitan': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json'
    }
    
    hardcoded_results = {}
    for name, url in hardcoded_sources.items():
        success, message, data = test_url(url)
        hardcoded_results[name] = success
        print(f"{name}: {message}")
        time.sleep(0.5)  # Be nice to servers
    
    # Test TIGER/Line services
    print("\n🗺️  Testing TIGER/Line Services (with California FIPS 06):")
    print("-" * 50)
    
    tiger_services = {
        'Census_Tracts': '8',
        'tigerWMS_CensusTracts': '0',
        'Block_Groups': '10',
        'Legislative': '14',  # Congressional Districts
        'State_County': '84',  # States
        'Places': '12',
        'ZCTA': '2'
    }
    
    tiger_results = {}
    for service, layer in tiger_services.items():
        success, message, _ = test_tiger_line_service(service, layer, "06")
        tiger_results[service] = success
        print(f"{service} (layer {layer}): {message}")
        time.sleep(1)  # Be extra nice to TIGER/Line
    
    # Test specific geography types
    print("\n🎯 Testing Specific Geography Types:")
    print("-" * 35)
    
    geography_tests = [
        ('congressional district', 'Legislative', '14'),
        ('state legislative district (upper chamber)', 'Legislative', '16'),
        ('state legislative district (lower chamber)', 'Legislative', '18'),
        ('tract', 'tigerWMS_CensusTracts', '0'),
        ('block group', 'Block_Groups', '10'),
        ('place', 'Places', '12'),
        ('zip code tabulation area', 'ZCTA', '2')
    ]
    
    geography_results = {}
    for geo_type, service, layer in geography_tests:
        success, message, _ = test_tiger_line_service(service, layer, "06")
        geography_results[geo_type] = success
        print(f"{geo_type}: {message}")
        time.sleep(1)
    
    # Summary
    print("\n📋 Summary of Results:")
    print("=" * 60)
    
    print("\n✅ Working Hardcoded Sources:")
    for name, success in hardcoded_results.items():
        status = "✅" if success else "❌"
        print(f"  {status} {name}")
    
    print("\n✅ Working TIGER/Line Services:")
    for service, success in tiger_results.items():
        status = "✅" if success else "❌"
        print(f"  {status} {service}")
    
    print("\n✅ Working Geography Types:")
    for geo_type, success in geography_results.items():
        status = "✅" if success else "❌"
        print(f"  {status} {geo_type}")
    
    # Recommendations
    print("\n💡 Recommendations:")
    print("-" * 20)
    
    working_hardcoded = [name for name, success in hardcoded_results.items() if success]
    working_tiger = [service for service, success in tiger_results.items() if success]
    working_geography = [geo_type for geo_type, success in geography_results.items() if success]
    
    if working_hardcoded:
        print(f"✅ Keep using hardcoded sources for: {', '.join(working_hardcoded)}")
    
    if working_tiger:
        print(f"✅ TIGER/Line services working for: {', '.join(working_tiger)}")
    
    if not working_tiger:
        print("❌ All TIGER/Line services failed - need alternative approach")
    
    print(f"\n🎯 Geography types that need fallbacks: {len([g for g, s in geography_results.items() if not s])}")
    
    # Test alternative sources
    print("\n🔍 Testing Alternative Sources:")
    print("-" * 30)
    
    # Test California (FIPS 06) specific sources
    california_sources = {
        'census_tracts_2024': 'https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_06_tract.zip',
        'block_groups_2024': 'https://www2.census.gov/geo/tiger/TIGER2024/BG/tl_2024_06_bg.zip',
        'places_2024': 'https://www2.census.gov/geo/tiger/TIGER2024/PLACE/tl_2024_06_place.zip',
        'sldu_2024': 'https://www2.census.gov/geo/tiger/TIGER2024/SLDU/tl_2024_06_sldu.zip'
    }
    
    print("📍 Testing California (FIPS 06) Sources:")
    for name, url in california_sources.items():
        verify_ssl = not url.startswith('https://www2.census.gov')
        success, message, _ = test_url(url, verify_ssl=verify_ssl)
        print(f"  {name}: {message}")
        time.sleep(0.5)
    
    # Test SLDU availability for different states
    print("\n🗺️  Testing SLDU (State Legislative District Upper) Availability:")
    test_states = ['06', '36', '48', '12']  # CA, NY, TX, FL
    sldu_results = {}
    
    for state_fips in test_states:
        state_name = get_state_name(state_fips)
        url = f'https://www2.census.gov/geo/tiger/TIGER2024/SLDU/tl_2024_{state_fips}_sldu.zip'
        success, message, _ = test_url(url, verify_ssl=False)
        sldu_results[state_fips] = success
        print(f"  {state_name} ({state_fips}): {message}")
        time.sleep(0.5)
    
    # Test other geography types
    print("\n🌍 Testing Other Geography Types:")
    other_sources = {
        'counties_national': 'https://www2.census.gov/geo/tiger/TIGER2024/COUNTY/tl_2024_us_county.zip',
        'zcta_national': 'https://www2.census.gov/geo/tiger/TIGER2024/ZCTA5/tl_2024_us_zcta520.zip'
    }
    
    for name, url in other_sources.items():
        verify_ssl = not url.startswith('https://www2.census.gov')
        success, message, _ = test_url(url, verify_ssl=verify_ssl)
        print(f"  {name}: {message}")
        time.sleep(0.5)
    
    # Demonstrate lookup functionality
    print("\n🔍 Demonstrating Lookup Functionality:")
    print("-" * 40)
    
    # Show available SLDU states
    print("📊 Available SLDU States:")
    available_states = get_available_sldu_states()
    for fips, name in available_states[:10]:  # Show first 10
        print(f"  {fips}: {name}")
    if len(available_states) > 10:
        print(f"  ... and {len(available_states) - 10} more states")
    
    # Demonstrate URL generation
    print("\n🔗 Example URL Generation:")
    test_cases = [
        ('sldu', '06', 'California'),
        ('tract', '36', 'New York'),
        ('place', '48', 'Texas'),
        ('county', None, 'National')
    ]
    
    for geo_type, fips, description in test_cases:
        url = get_geography_url(geo_type, fips)
        if url:
            print(f"  {geo_type.upper()} for {description}: ✅ Available")
            print(f"    URL: {url}")
        else:
            print(f"  {geo_type.upper()} for {description}: ❌ Not available")
        print()

if __name__ == "__main__":
    main() 