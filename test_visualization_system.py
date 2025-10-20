#!/usr/bin/env python3
"""
Test script for the visualization system.
"""

import sys
import os
sys.path.append('src')

import pandas as pd
import numpy as np
from visualization.analyzer import DataAnalyzer
from visualization.generator import VisualizationGenerator
from visualization.geographic import GeographicVisualizer
from visualization.models import GeographicVisualizationConfig

def test_visualization_system():
    """Test the complete visualization system."""
    
    print("🧪 Testing Census Data Visualization System")
    print("=" * 50)
    
    # Create sample Census data
    sample_data = {
        'NAME': [
            'California', 'Texas', 'Florida', 'New York', 'Pennsylvania',
            'Illinois', 'Ohio', 'Georgia', 'North Carolina', 'Michigan'
        ],
        'state': ['06', '48', '12', '36', '42', '17', '39', '13', '37', '26'],
        'B01003_001E': [39538223, 29145505, 22610726, 20201249, 13002700, 
                        12812508, 11799448, 10711908, 10439388, 10037261],  # Population
        'B19013_001E': [78672, 64034, 57703, 70982, 63463,
                        68428, 58642, 61980, 56642, 59234],  # Median Income
        'B23025_005E': [1567891, 1089234, 756234, 712345, 445678,
                        534567, 467890, 423456, 389012, 367891]  # Unemployed
    }
    
    df = pd.DataFrame(sample_data)
    query = "Show unemployment rates by state"
    geography_type = "state"
    
    # Test 1: Data Analysis
    print("\n📊 Test 1: Data Analysis")
    print("-" * 30)
    
    analyzer = DataAnalyzer()
    characteristics = analyzer.analyze_data(df, query, geography_type)
    
    print(f"✅ Data characteristics:")
    print(f"   - Rows: {characteristics.row_count}")
    print(f"   - Columns: {characteristics.column_count}")
    print(f"   - Numeric columns: {characteristics.numeric_columns}")
    print(f"   - Geographic columns: {characteristics.geographic_columns}")
    print(f"   - Has geographic data: {characteristics.has_geographic_data}")
    print(f"   - Primary metric: {characteristics.primary_metric}")
    
    # Test 2: Visualization Recommendations
    print("\n🤖 Test 2: LLM Recommendations")
    print("-" * 30)
    
    recommendations = analyzer.recommend_visualizations(characteristics, query)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"✅ Recommendation {i}:")
        print(f"   - Chart type: {rec.chart_type}")
        print(f"   - Confidence: {rec.confidence:.1%}")
        print(f"   - Is geographic: {rec.is_geographic}")
        print(f"   - Reasoning: {rec.reasoning[:100]}...")
    
    # Test 3: Visualization Generation
    print("\n📈 Test 3: Chart Generation")
    print("-" * 30)
    
    generator = VisualizationGenerator()
    figures = generator.generate_visualizations(df, recommendations, geography_type, "06")
    
    print(f"✅ Generated {len(figures)} visualizations")
    for i, fig in enumerate(figures, 1):
        print(f"   - Chart {i}: {type(fig).__name__} with {len(fig.data)} traces")
    
    # Test 4: Geographic Visualization
    print("\n🗺️  Test 4: Geographic Visualization")
    print("-" * 30)
    
    geographic_viz = GeographicVisualizer()
    
    # Test validation
    validation = geographic_viz.validate_geographic_data(df, geography_type)
    print(f"✅ Geographic validation:")
    print(f"   - Is valid: {validation['is_valid']}")
    print(f"   - Location column: {validation['location_column']}")
    print(f"   - Issues: {validation['issues']}")
    
    # Test geographic config
    if validation['is_valid']:
        geo_config = GeographicVisualizationConfig(
            map_type='choropleth',
            geographic_level=geography_type,
            location_column=validation['location_column'],
            value_column='B01003_001E',
            title='Population by State'
        )
        
        geo_fig = geographic_viz.create_geographic_visualization(df, geo_config)
        if geo_fig:
            print(f"✅ Generated geographic visualization: {type(geo_fig).__name__}")
        else:
            print("⚠️  Failed to generate geographic visualization")
    
    # Test 5: TIGER/Line Integration
    print("\n🐅 Test 5: TIGER/Line Integration")
    print("-" * 30)
    
    from visualization.tiger_loader import TigerLineLoader
    tiger = TigerLineLoader()
    
    # Test supported geographies
    supported_geos = tiger.get_supported_geographies()
    print(f"✅ Supported geographies: {len(supported_geos)}")
    print(f"   - Examples: {supported_geos[:5]}")
    
    # Test URL generation
    geo_url = tiger.get_geojson_url('state')
    if geo_url:
        print(f"✅ Generated GeoJSON URL for states")
        print(f"   - URL: {geo_url[:100]}...")
    
    print("\n🎉 Visualization System Test Complete!")
    print("=" * 50)

if __name__ == "__main__":
    test_visualization_system()