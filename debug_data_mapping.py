#!/usr/bin/env python3
"""
Debug data mapping between Census API results and TIGER/Line GeoJSON.
This shows the exact structure to help fix the choropleth mapping.
"""

import requests
import json
import pandas as pd
import tempfile
import zipfile
import os
import shutil
import urllib3

def get_sample_data():
    """Get sample Census data structure."""
    data = {
        'NAME': [
            'Census Tract 1.01; District of Columbia; District of Columbia',
            'Census Tract 1.02; District of Columbia; District of Columbia',
            'Census Tract 2.01; District of Columbia; District of Columbia',
            'Census Tract 2.02; District of Columbia; District of Columbia',
            'Census Tract 3; District of Columbia; District of Columbia'
        ],
        'B25003_001E': [803, 1830, 0, 1832, 2430],  # Total housing units
        'B25003_002E': [436, 1212, 0, 1340, 1442],  # Owner-occupied units
        'state': ['11', '11', '11', '11', '11'],
        'county': ['001', '001', '001', '001', '001'],
        'tract': ['000101', '000102', '000201', '000202', '000300']
    }
    
    df = pd.DataFrame(data)
    
    # Create different GEOID formats for testing
    df['geoid_11digit'] = (df['state'].astype(str).str.zfill(2) + 
                           df['county'].astype(str).str.zfill(3) + 
                           df['tract'].astype(str).str.zfill(6))
    
    df['geoid_6digit'] = df['tract'].astype(str).str.zfill(6)
    
    print("📊 Sample Census Data:")
    print(df.to_string(index=False))
    print(f"\n🔍 Data shape: {df.shape}")
    print(f"🔍 Columns: {list(df.columns)}")
    print(f"🔍 Sample 11-digit GEOIDs: {df['geoid_11digit'].tolist()}")
    print(f"🔍 Sample 6-digit tract codes: {df['geoid_6digit'].tolist()}")
    
    return df

def get_geojson_sample():
    """Get a sample of the GeoJSON structure."""
    try:
        # Download TIGER/Line data
        url = "https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_11_tract.zip"
        
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        response = requests.get(url, timeout=60, verify=False)
        response.raise_for_status()
        
        # Create temporary directory
        work_dir = tempfile.mkdtemp(prefix='tiger2024_debug_')
        
        # Save ZIP file
        zip_path = os.path.join(work_dir, 'tract.zip')
        with open(zip_path, 'wb') as f:
            f.write(response.content)
        
        # Extract shapefile
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            
            # Find the shapefile (.shp)
            shp_file = None
            for file in file_list:
                if file.endswith('.shp'):
                    shp_file = file
                    break
            
            if not shp_file:
                print("❌ No .shp file found")
                return None
            
            # Extract all shapefile components
            for file in file_list:
                if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                    zip_ref.extract(file, work_dir)
            
            shp_path = os.path.join(work_dir, shp_file)
            
            # Convert to GeoJSON using geopandas
            import geopandas as gpd
            gdf = gpd.read_file(work_dir)
            geojson_data = json.loads(gdf.to_json())
            
            # Clean up
            shutil.rmtree(work_dir)
            
            return geojson_data
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def analyze_mapping(df, geojson_data):
    """Analyze the mapping between data and GeoJSON."""
    print("\n" + "="*80)
    print("🔍 ANALYZING DATA MAPPING")
    print("="*80)
    
    if not geojson_data or 'features' not in geojson_data:
        print("❌ No GeoJSON features found")
        return
    
    print(f"✅ GeoJSON has {len(geojson_data['features'])} features")
    
    # Check first few features
    for i, feature in enumerate(geojson_data['features'][:5]):
        if 'properties' in feature:
            props = feature['properties']
            print(f"\n📍 Feature {i+1}:")
            print(f"   Properties: {list(props.keys())}")
            
            if 'GEOID' in props:
                print(f"   GEOID: {props['GEOID']} (length: {len(str(props['GEOID']))})")
            if 'STATEFP' in props:
                print(f"   STATEFP: {props['STATEFP']}")
            if 'COUNTYFP' in props:
                print(f"   COUNTYFP: {props['COUNTYFP']}")
            if 'TRACTCE' in props:
                print(f"   TRACTCE: {props['TRACTCE']}")
            if 'NAME' in props:
                print(f"   NAME: {props['NAME']}")
    
    # Check data GEOIDs
    print(f"\n📊 Data GEOIDs:")
    print(f"   11-digit format: {df['geoid_11digit'].tolist()}")
    print(f"   6-digit format: {df['geoid_6digit'].tolist()}")
    
    # Try to find matches
    print(f"\n🔍 Looking for matches...")
    geojson_geoids = []
    for feature in geojson_data['features']:
        if 'properties' in feature and 'GEOID' in feature['properties']:
            geojson_geoids.append(str(feature['properties']['GEOID']))
    
    # Check if any data GEOIDs match GeoJSON GEOIDs
    data_11digit = df['geoid_11digit'].tolist()
    data_6digit = df['geoid_6digit'].tolist()
    
    matches_11digit = [gid for gid in data_11digit if gid in geojson_geoids]
    matches_6digit = [gid for gid in data_6digit if any(gid in gjid for gjid in geojson_geoids)]
    
    print(f"   Matches with 11-digit: {len(matches_11digit)}/{len(data_11digit)}")
    print(f"   Matches with 6-digit: {len(matches_6digit)}/{len(data_6digit)}")
    
    if matches_11digit:
        print(f"   ✅ 11-digit matches: {matches_11digit[:3]}")
    if matches_6digit:
        print(f"   ✅ 6-digit matches: {matches_6digit[:3]}")
    
    # Show sample GeoJSON GEOIDs
    print(f"\n🔍 Sample GeoJSON GEOIDs (first 10):")
    for i, gid in enumerate(geojson_geoids[:10]):
        print(f"   {i+1}: {gid}")

def main():
    """Main debug function."""
    print("🐛 DEBUGGING DATA MAPPING FOR WASHINGTON DC TRACTS")
    print("="*80)
    
    # Get sample data
    df = get_sample_data()
    
    # Get GeoJSON sample
    geojson_data = get_geojson_sample()
    
    if geojson_data:
        # Analyze mapping
        analyze_mapping(df, geojson_data)
    else:
        print("❌ Failed to get GeoJSON data")

if __name__ == "__main__":
    main()

