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
        ("Show population by state", "geographic", None),
        ("Display median income across states", "geographic", None),
        ("Compare unemployment rates by state", "geographic", None),
        ("Visualize income levels by county", "county", None),
        ("Show population density across counties in California", "county", None),
        ("Compare income levels across state legislative districts in Washington", "district", None),
        ("Display poverty rates by congressional district", "district", None),
        ("Show median household income by state", "geographic", None),
        ("Visualize education levels across states", "geographic", None),
        ("Compare housing costs by county", "county", None),
    ],
    "bar": [
        ("Show top 5 states by population as a bar chart", "geographic", "bar"),
        ("Compare income levels between states", "geographic", "bar"),
        ("Display unemployment rates as bars", "geographic", "bar"),
        ("Show categorical data by group", "categorical", "bar"),
        ("Compare values across categories", "categorical", "bar"),
        ("Display county populations as bars", "county", "bar"),
        ("Show district income levels in a bar chart", "district", "bar"),
        ("Compare multiple metrics side by side", "geographic", "bar"),
        ("Display rankings in bar format", "categorical", "bar"),
        ("Show percentage distribution as bars", "categorical", "bar"),
    ],
    "scatter": [
        ("Create scatter plot of income vs population", "geographic", "scatter"),
        ("Show correlation between unemployment and income", "geographic", "scatter"),
        ("Display relationship between two variables", "geographic", "scatter"),
        ("Scatter plot of education vs income levels", "geographic", "scatter"),
        ("Compare two numeric metrics as scatter", "geographic", "scatter"),
        ("Show value1 vs value2 relationship", "categorical", "scatter"),
        ("Display correlation between metrics", "county", "scatter"),
        ("Create scatter of population vs income", "district", "scatter"),
        ("Show two-variable comparison", "geographic", "scatter"),
        ("Scatter plot comparing dimensions", "categorical", "scatter"),
    ],
    "line": [
        ("Show trend over time", "categorical", "line"),
        ("Display progression as line chart", "categorical", "line"),
        ("Create line graph of sequential data", "categorical", "line"),
        ("Show temporal changes", "categorical", "line"),
        ("Display trends across categories", "categorical", "line"),
    ],
    "pie": [
        ("Show distribution as pie chart", "categorical", "pie"),
        ("Display percentage breakdown", "categorical", "pie"),
        ("Create pie chart of categories", "categorical", "pie"),
        ("Show composition as pie", "categorical", "pie"),
        ("Display proportions in pie format", "categorical", "pie"),
    ],
    "heatmap": [
        ("Create heatmap of correlations", "geographic", "heatmap"),
        ("Show intensity across dimensions", "categorical", "heatmap"),
        ("Display matrix as heatmap", "geographic", "heatmap"),
        ("Visualize patterns in heatmap", "categorical", "heatmap"),
        ("Show relationship matrix", "geographic", "heatmap"),
    ],
    "ai_decide": [
        ("Analyze population data", "geographic", None),
        ("Show income statistics", "county", None),
        ("Display demographic information", "geographic", None),
        ("Visualize economic indicators", "district", None),
        ("Compare regional metrics", "geographic", None),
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
