#!/usr/bin/env python3
"""
Test choropleth mapping for Washington DC census tracts.
This file tests the data mapping between Census API results and TIGER/Line GeoJSON.
"""

import requests
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, Any, Optional
import tempfile
import zipfile
import os
import shutil
import urllib3

def download_and_process_tiger2024_tract(state_fips: str) -> Optional[Dict[str, Any]]:
    """Download and process TIGER2024 tract ZIP file."""
    try:
        # Generate URL
        state_fips_padded = str(state_fips).zfill(2)
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_{state_fips_padded}_tract.zip"
        
        print(f"📥 Downloading TIGER2024 tract file from: {url}")
        
        # Suppress SSL warnings for Census Bureau
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # Download the file
        response = requests.get(url, timeout=60, verify=False)
        response.raise_for_status()
        
        # Create temporary directory
        work_dir = tempfile.mkdtemp(prefix='tiger2024_test_')
        print(f"📁 Using work directory: {work_dir}")
        
        # Save ZIP file
        zip_path = os.path.join(work_dir, 'tract.zip')
        with open(zip_path, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ Downloaded {len(response.content)} bytes")
        
        # Extract shapefile
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            print(f"🔍 ZIP contents: {file_list}")
            
            # Find the shapefile (.shp)
            shp_file = None
            for file in file_list:
                if file.endswith('.shp'):
                    shp_file = file
                    break
            
            if not shp_file:
                print(f"❌ No .shp file found in ZIP")
                return None
            
            print(f"✅ Found shapefile: {shp_file}")
            
            # Extract all shapefile components
            for file in file_list:
                if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                    zip_ref.extract(file, work_dir)
            
            shp_path = os.path.join(work_dir, shp_file)
            
            # Convert to GeoJSON using geopandas
            try:
                import geopandas as gpd
                print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                
                # Read shapefile
                gdf = gpd.read_file(work_dir)
                print(f"✅ Loaded {len(gdf)} tract features")
                
                # Convert to GeoJSON
                geojson_data = json.loads(gdf.to_json())
                
                # Clean up
                shutil.rmtree(work_dir)
                print(f"🧹 Cleaned up work directory")
                
                return geojson_data
                
            except ImportError:
                print(f"⚠️  geopandas not available")
                return None
            except Exception as e:
                print(f"⚠️  Error processing shapefile: {e}")
                return None
                
    except Exception as e:
        print(f"⚠️  Error downloading/processing: {e}")
        return None

def get_census_data() -> pd.DataFrame:
    """Get sample Census data for Washington DC tracts."""
    # Sample data structure based on your description
    data = {
        'NAME': [
            'Census Tract 1.01; District of Columbia; District of Columbia',
            'Census Tract 1.02; District of Columbia; District of Columbia',
            'Census Tract 2.01; District of Columbia; District of Columbia',
            'Census Tract 2.02; District of Columbia; District of Columbia',
            'Census Tract 3; District of Columbia; District of Columbia',
            'Census Tract 4; District of Columbia; District of Columbia',
            'Census Tract 5.01; District of Columbia; District of Columbia',
            'Census Tract 5.02; District of Columbia; District of Columbia',
            'Census Tract 6; District of Columbia; District of Columbia',
            'Census Tract 7.02; District of Columbia; District of Columbia'
        ],
        'B25003_001E': [803, 1830, 0, 1832, 2430, 698, 2220, 1739, 2160, 2182],  # Total housing units
        'B25003_002E': [436, 1212, 0, 1340, 1442, 381, 270, 962, 1485, 644],      # Owner-occupied units
        'state': ['11', '11', '11', '11', '11', '11', '11', '11', '11', '11'],
        'county': ['001', '001', '001', '001', '001', '001', '001', '001', '001', '001'],
        'tract': ['000101', '000102', '000201', '000202', '000300', '000400', '000501', '000502', '000600', '000702']
    }
    
    df = pd.DataFrame(data)
    
    # Create proper GEOID for matching with GeoJSON
    df['geoid'] = (df['state'].astype(str).str.zfill(2) + 
                   df['county'].astype(str).str.zfill(3) + 
                   df['tract'].astype(str).str.zfill(6))
    
    print(f"✅ Created sample data with {len(df)} tracts")
    print(f"🔍 Sample GEOIDs: {df['geoid'].head(3).tolist()}")
    
    return df

def create_choropleth_map(df: pd.DataFrame, geojson_data: Dict[str, Any]) -> go.Figure:
    """Create a choropleth map using the correct data mapping."""
    try:
        print(f"🗺️  Creating choropleth map...")
        print(f"🔍 Data shape: {df.shape}")
        print(f"🔍 GeoJSON features: {len(geojson_data['features'])}")
        
        # Check GeoJSON structure
        if geojson_data['features']:
            sample_feature = geojson_data['features'][0]
            if 'properties' in sample_feature:
                props = sample_feature['properties']
                print(f"🔍 Sample GeoJSON properties: {list(props.keys())}")
                if 'GEOID' in props:
                    print(f"🔍 Sample GeoJSON GEOID: {props['GEOID']}")
        
        # Create choropleth map using modern Plotly function
        fig = px.choropleth_map(
            df,
            geojson=geojson_data,
            locations='geoid',  # Use the created GEOID column
            featureidkey='properties.GEOID',  # Match with GeoJSON properties
            color='B25003_002E',  # Owner-occupied units
            title='Washington DC Census Tracts - Owner-Occupied Housing Units',
            color_continuous_scale='viridis',
            map_style='carto-positron',
            zoom=10,
            center={'lat': 38.9072, 'lon': -77.0369},  # Washington DC center
            opacity=0.7,
            width=800,
            height=600
        )
        
        # Update layout
        fig.update_layout(
            title_x=0.5,
            margin={'r': 0, 't': 50, 'l': 0, 'b': 0}
        )
        
        print(f"✅ Choropleth map created successfully")
        return fig
        
    except Exception as e:
        print(f"❌ Error creating choropleth map: {e}")
        return None

def main():
    """Main function to test choropleth mapping."""
    print("🧪 Testing Choropleth Mapping for Washington DC Census Tracts")
    print("=" * 70)
    
    # Get Census data
    df = get_census_data()
    
    # Download and process TIGER/Line data
    geojson_data = download_and_process_tiger2024_tract('11')  # Washington DC
    
    if not geojson_data:
        print("❌ Failed to get GeoJSON data")
        return
    
    # Create choropleth map
    fig = create_choropleth_map(df, geojson_data)
    
    if fig:
        # Save the map as HTML
        output_file = 'washington_dc_tract_choropleth.html'
        fig.write_html(output_file)
        print(f"✅ Map saved as: {output_file}")
        
        # Show the map
        fig.show()
    else:
        print("❌ Failed to create choropleth map")

if __name__ == "__main__":
    main()
