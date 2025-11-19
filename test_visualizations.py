"""
Comprehensive test script for Census Data Visualization Tool
Tests 50+ queries across all plot types
"""
import sys
import traceback
sys.path.append('census-instructor-llm/src')

from visualization.analyzer import DataAnalyzer
from visualization.generator import VisualizationGenerator
import pandas as pd
import numpy as np

def create_test_data(data_type="geographic"):
    """Create sample data for testing"""
    if data_type == "geographic":
        # Geographic data with state info
        return pd.DataFrame({
            'NAME': ['California', 'Texas', 'Florida', 'New York', 'Pennsylvania'],
            'state': ['CA', 'TX', 'FL', 'NY', 'PA'],
            'population': [39538223, 29145505, 21538187, 20201249, 13002700],
            'median_income': [75235, 64034, 59227, 72108, 63463],
            'unemployment_rate': [4.2, 3.8, 3.5, 4.1, 4.5]
        })
    elif data_type == "county":
        return pd.DataFrame({
            'NAME': ['Los Angeles County', 'Cook County', 'Harris County', 'Maricopa County'],
            'state': ['CA', 'IL', 'TX', 'AZ'],
            'county': ['Los Angeles', 'Cook', 'Harris', 'Maricopa'],
            'population': [10039107, 5150233, 4731145, 4485414],
            'median_income': [70192, 63327, 59016, 62055]
        })
    elif data_type == "district":
        return pd.DataFrame({
            'NAME': ['District 1', 'District 2', 'District 3', 'District 4'],
            'state': ['WA', 'WA', 'WA', 'WA'],
            'district': ['1', '2', '3', '4'],
            'median_income': [65000, 72000, 58000, 69000],
            'population': [750000, 780000, 720000, 760000]
        })
    else:  # numeric/categorical
        return pd.DataFrame({
            'category': ['Group A', 'Group B', 'Group C', 'Group D', 'Group E'],
            'value1': [45, 67, 23, 89, 34],
            'value2': [12, 45, 67, 23, 56],
            'percentage': [12.5, 18.3, 9.7, 22.1, 15.4]
        })

# Test queries organized by visualization type
test_queries = {
    "choropleth": [
        ("Show total population (B01001_001E) by state", "geographic", None),
        ("Display median household income (B19013_001E) across all states", "geographic", None),
        ("Compare unemployment rates (B23025_005E) by state", "geographic", None),
        ("Visualize median household income (B19013_001E) levels by county in Texas", "county", None),
        ("Show population density (B01001_001E) across counties in California", "county", None),
        ("Compare median income levels (B19013_001E) across state legislative districts in Washington", "district", None),
        ("Display poverty rates (B17001_002E) by congressional district in Florida", "district", None),
        ("Show median household income (B19013_001E) and poverty percentage (B17001_002E) by state", "geographic", None),
        ("Visualize bachelor's degree attainment (B15003_022E) levels across states", "geographic", None),
        ("Compare median gross rent (B25064_001E) by county in New York", "county", None),
    ],
    "bar": [
        ("Show top 5 states by total population (B01001_001E) as a bar chart", "geographic", "bar"),
        ("Compare median household income (B19013_001E) between northeastern states", "geographic", "bar"),
        ("Display unemployment rates (B23025_005E) as bars for western states", "geographic", "bar"),
        ("Show homeownership rates (B25003_002E) by state as grouped bars", "geographic", "bar"),
        ("Compare poverty rates (B17001_002E) and median income (B19013_001E) across states", "geographic", "bar"),
        ("Display county populations (B01001_001E) as bars for counties in Illinois", "county", "bar"),
        ("Show congressional district median income (B19013_001E) levels in California as a bar chart", "district", "bar"),
        ("Compare multiple age groups (B01001_003E to B01001_025E) side by side for states", "geographic", "bar"),
        ("Display states ranked by educational attainment (B15003_022E) in bar format", "geographic", "bar"),
        ("Show percentage of population with health insurance (B27001) as bars by state", "geographic", "bar"),
    ],
    "scatter": [
        ("Create scatter plot of median income (B19013_001E) vs total population (B01001_001E) by state", "geographic", "scatter"),
        ("Show correlation between unemployment rate (B23025_005E) and median income (B19013_001E) across states", "geographic", "scatter"),
        ("Display relationship between poverty rate (B17001_002E) and educational attainment (B15003_022E) by state", "geographic", "scatter"),
        ("Scatter plot of bachelor's degree holders (B15003_022E) vs median earnings (B20017_001E) by state", "geographic", "scatter"),
        ("Compare median gross rent (B25064_001E) and median household income (B19013_001E) as scatter across states", "geographic", "scatter"),
        ("Show median age (B01002_001E) vs median income (B19013_001E) relationship for counties in California", "county", "scatter"),
        ("Display correlation between homeownership rate (B25003_002E) and median income (B19013_001E) by county", "county", "scatter"),
        ("Create scatter of total population (B01001_001E) vs median income (B19013_001E) for congressional districts in Texas", "district", "scatter"),
        ("Show health insurance coverage (B27001) vs poverty rate (B17001_002E) comparison by state", "geographic", "scatter"),
        ("Scatter plot comparing foreign-born population (B05012_003E) and median income (B19013_001E) by state", "geographic", "scatter"),
    ],
    "line": [
        ("Show age distribution trend (B01001_003E through B01001_025E) as a line chart for California", "geographic", "line"),
        ("Display income bracket progression (B19001) as line chart for New York state", "geographic", "line"),
        ("Create line graph of household size distribution (B11016) for Texas", "geographic", "line"),
        ("Show educational attainment levels (B15003) progression as a line chart by state", "geographic", "line"),
        ("Display commute time distribution (B08303) trends across age groups for states", "geographic", "line"),
    ],
    "pie": [
        ("Show race distribution (B02001) as pie chart for California", "geographic", "pie"),
        ("Display household type breakdown (B11001) as pie for New York", "geographic", "pie"),
        ("Create pie chart of employment categories (C24030) for Texas", "geographic", "pie"),
        ("Show housing tenure composition (B25003) as pie for Florida", "geographic", "pie"),
        ("Display educational attainment proportions (B15003) in pie format for Washington state", "geographic", "pie"),
    ],
    "heatmap": [
        ("Create heatmap showing correlation between median household income (B19013_001E), poverty rate (B17001_002E), and educational attainment (B15003_022E) across states", "geographic", "heatmap"),
        ("Show heatmap of population density (B01001_001E) and median age (B01002_001E) intensity across counties in California", "county", "heatmap"),
        ("Display heatmap matrix of employment sectors (C24030) across congressional districts in Texas", "district", "heatmap"),
        ("Visualize heatmap patterns of housing characteristics (B25001_001E, B25002_002E, B25003_002E) across metropolitan areas in Florida", "geographic", "heatmap"),
        ("Show correlation heatmap between median income (B19013_001E), unemployment rate (B23025_005E), and housing costs (B25064_001E) by state", "geographic", "heatmap"),
    ],
    "ai_decide": [
        ("Analyze total population (B01001_001E) and population by age groups (B01001) across all states", "geographic", None),
        ("Show median household income (B19013_001E) and per capita income (B19301_001E) statistics for counties in New York", "county", None),
        ("Display demographic information including race (B02001), Hispanic origin (B03003), and household composition (B11001) for congressional districts in California", "district", None),
        ("Visualize economic indicators: median income (B19013_001E), poverty rate (B17001_002E), and employment status (B23025) across census tracts in Seattle", "district", None),
        ("Compare regional metrics of educational attainment (B15003), median earnings (B20017_001E), and health insurance coverage (B27001) by state", "geographic", None),
    ]
}

def test_visualization(query, data_type, user_preference, test_num, total_tests):
    """Test a single visualization query"""
    print(f"\n{'='*80}")
    print(f"Test {test_num}/{total_tests}: {query}")
    print(f"Data Type: {data_type}, User Preference: {user_preference or 'AI Decide'}")
    print(f"{'='*80}")
    
    try:
        # Create test data
        df = create_test_data(data_type)
        print(f"✓ Created test data with {len(df)} rows, {len(df.columns)} columns")
        print(f"  Columns: {', '.join(df.columns)}")
        
        # Initialize analyzer
        analyzer = DataAnalyzer()
        print(f"✓ Initialized DataAnalyzer")
        
        # Analyze data - determine geography type based on data
        geography_type = 'state' if 'state' in df.columns else ('county' if 'county' in df.columns else ('district' if 'district' in df.columns else 'unknown'))
        
        # Analyze data
        characteristics = analyzer.analyze_data(df, query, geography_type)
        print(f"✓ Completed data analysis")
        print(f"  Geography type: {geography_type}")
        print(f"  Primary metric: {characteristics.primary_metric}")
        print(f"  Has geographic data: {characteristics.has_geographic_data}")
        print(f"  Numeric columns: {len(characteristics.numeric_columns)}")
        
        # Initialize generator
        generator = VisualizationGenerator()
        print(f"✓ Initialized VisualizationGenerator")
        
        # Get recommendations
        recommendations = analyzer.recommend_visualizations(
            characteristics=characteristics,
            original_query=query,
            user_preference=user_preference
        )
        print(f"✓ Generated {len(recommendations)} recommendations")
        
        for i, rec in enumerate(recommendations, 1):
            print(f"  {i}. {rec.chart_type} (confidence: {rec.confidence:.1%})")
            print(f"     Reasoning: {rec.reasoning[:80]}...")
        
        # Generate visualizations
        state_fips = None  # No state FIPS for tests
        figures = generator.generate_visualizations(
            df, 
            recommendations[:2],
            geography_type=geography_type,
            state_fips=state_fips,
            user_color_scheme="viridis"
        )
        print(f"✓ Created {len(figures)} visualizations")
        
        for i, (fig, rec) in enumerate(zip(figures, recommendations[:2]), 1):
            print(f"  {i}. {rec.chart_type}: {rec.title}")
            print(f"     Figure has {len(fig.data)} traces")
        
        print(f"\n✅ TEST PASSED")
        return True, None
        
    except Exception as e:
        error_msg = str(e)
        tb = traceback.format_exc()
        print(f"\n❌ TEST FAILED")
        print(f"Error: {error_msg}")
        print(f"\nFull traceback:")
        print(tb)
        return False, error_msg

def main():
    """Run all tests"""
    print("="*80)
    print("CENSUS DATA VISUALIZATION - COMPREHENSIVE TEST SUITE")
    print("="*80)
    
    results = {
        "passed": [],
        "failed": []
    }
    
    test_num = 0
    total_tests = sum(len(queries) for queries in test_queries.values())
    
    for viz_type, queries in test_queries.items():
        print(f"\n\n{'#'*80}")
        print(f"# TESTING {viz_type.upper()} VISUALIZATIONS")
        print(f"{'#'*80}")
        
        for query, data_type, user_pref in queries:
            test_num += 1
            success, error = test_visualization(query, data_type, user_pref, test_num, total_tests)
            
            if success:
                results["passed"].append({
                    "query": query,
                    "viz_type": viz_type,
                    "data_type": data_type
                })
            else:
                results["failed"].append({
                    "query": query,
                    "viz_type": viz_type,
                    "data_type": data_type,
                    "error": error
                })
    
    # Print summary
    print("\n\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {len(results['passed'])} ({len(results['passed'])/total_tests*100:.1f}%)")
    print(f"Failed: {len(results['failed'])} ({len(results['failed'])/total_tests*100:.1f}%)")
    
    if results['failed']:
        print("\n\nFAILED TESTS:")
        print("-"*80)
        for i, failure in enumerate(results['failed'], 1):
            print(f"{i}. [{failure['viz_type']}] {failure['query']}")
            print(f"   Error: {failure['error'][:100]}...")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    main()
