#!/usr/bin/env python3
"""
Test script for Washington DC state legislative district choropleth creation.
"""

import sys
import os
sys.path.append('src')

import pandas as pd
from src.visualization.generator import ChartGenerator
from src.visualization.tiger_loader import TigerLineLoader

def test_dc_choropleth():
    """Test that Washington DC state legislative district choropleth creation works."""
    print("🧪 Testing Washington DC State Legislative District Choropleth Creation")
    print("=" * 75)
    
    # Create sample data (similar to what the Census API would return)
    data = {
        'NAME': ['Ward 1', 'Ward 2', 'Ward 3', 'Ward 4', 'Ward 5', 'Ward 6', 'Ward 7', 'Ward 8'],
        'B25003_001E': [20000, 18000, 22000, 19000, 21000, 24000, 16000, 17000],  # Total housing units
        'B25003_002E': [14367, 17336, 19479, 15200, 18900, 21600, 12800, 13600],  # Owner-occupied
        'state': ['11', '11', '11', '11', '11', '11', '11', '11'],
        'state legislative district (upper chamber)': ['001', '002', '003', '004', '005', '006', '007', '008']
    }
    
    df = pd.DataFrame(data)
    print(f"✅ Created sample DataFrame with {len(df)} wards")
    print(f"🔍 Sample data:")
    print(df.head(3))
    
    # Test TIGER loader
    tiger_loader = TigerLineLoader()
    
    # Load GeoJSON for DC state legislative districts
    print("\n🗺️  Loading GeoJSON for DC state legislative districts...")
    geojson = tiger_loader.load_geojson("state legislative district (upper chamber)", "11")
    
    if geojson:
        print(f"✅ Successfully loaded GeoJSON with {len(geojson.get('features', []))} features")
        
        # Prepare data for mapping
        print("\n🔧 Preparing data for mapping...")
        prepared_geojson, prepared_df = tiger_loader.prepare_data_for_mapping(
            df, geojson, "state legislative district (upper chamber)", "B25003_002E"
        )
        
        print(f"✅ Data preparation completed")
        print(f"🔍 Prepared DataFrame columns: {list(prepared_df.columns)}")
        print(f"🔍 GEOID column exists: {'geoid' in prepared_df.columns}")
        if 'geoid' in prepared_df.columns:
            print(f"🔍 Sample GEOIDs: {prepared_df['geoid'].head(3).tolist()}")
        
        # Test chart generator
        print("\n🎨 Testing chart generation...")
        generator = ChartGenerator()
        
        # Create chart configuration
        from src.visualization.models import ChartConfiguration
        config = ChartConfiguration(
            title="Housing Tenure by Ward in Washington DC",
            y="B25003_002E",
            color="B25003_002E",
            color_scheme="viridis",
            width=800,
            height=600
        )
        
        # Create choropleth
        fig = generator._create_choropleth_map(
            prepared_df, config, "state legislative district (upper chamber)", "11"
        )
        
        if fig:
            print(f"✅ Successfully created choropleth chart")
            print(f"🔍 Chart type: {type(fig)}")
            print(f"🔍 Chart data: {len(fig.data)} traces")
        else:
            print(f"❌ Failed to create choropleth chart")
    
    else:
        print(f"❌ Failed to load GeoJSON")
    
    print("\n✅ Washington DC State Legislative District Choropleth Test Completed!")

if __name__ == "__main__":
    test_dc_choropleth()

