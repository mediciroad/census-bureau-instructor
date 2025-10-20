#!/usr/bin/env python3
"""
Test complex geography queries with state legislative districts.
"""

import sys
import os
sys.path.append('src')

from llm.factory import LLMFactory
from geography.resolver import GeographyResolver
from search.factory import SearchFactory
from models.query_models import DatasetInfo, GeographyInfo, QueryAnalysis
from models.census_models import CensusAPIQuery, StandardGeography

def test_complex_geography():
    """Test complex geography queries."""
    print("🚀 Testing Complex Geography Queries")
    print("=" * 50)
    
    # Initialize components
    llm = LLMFactory.create_provider()
    geography_resolver = GeographyResolver()
    search = SearchFactory.create_provider()
    
    # Test queries
    test_queries = [
        "Give me the unemployment rate for state legislative district (upper chamber) for Washington DC in 2023",
        "Show me population data for congressional districts in California in 2023",
        "What's the median income for state legislative district (lower chamber) in Texas in 2023",
        "Give me housing data for metropolitan statistical areas in New York in 2023"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}: {query}")
        print("-" * 50)
        
        # Step 1: Extract dataset
        print("🔍 Step 1: Extracting dataset information...")
        dataset_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Dataset: {dataset_info}")
        
        # Step 2: Extract geography
        print("🗺️  Step 2: Resolving geography...")
        geography_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract FIPS codes for states and counties. Washington DC FIPS is '11'. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=GeographyInfo
        )
        print(f"✅ Geography: {geography_info}")
        
        # Step 3: Analyze query intent
        print("🎯 Step 3: Analyzing query intent...")
        query_analysis = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Analyze if the user wants specific variables or category breakdown. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=QueryAnalysis
        )
        print(f"✅ Query analysis: {query_analysis}")
        
        # Step 4: Search for variables
        print("🔍 Step 4: Searching for variables...")
        # For unemployment rate, use specific variables
        if "unemployment" in query.lower():
            print("✅ Using unemployment-specific variables")
            variables = ["B23025_001E", "B23025_005E"]  # Total population, unemployed
        elif "income" in query.lower():
            print("✅ Using income-specific variables")
            variables = ["B19013_001E"]  # Median household income
        elif "population" in query.lower():
            print("✅ Using population-specific variables")
            variables = ["B01003_001E"]  # Total population
        elif "housing" in query.lower():
            print("✅ Using housing-specific variables")
            variables = ["B25003_001E", "B25003_002E"]  # Total housing units, owner occupied
        elif query_analysis.search_type == "category_retrieval":
            print(f"✅ Category retrieval: {query_analysis.search_focus}")
            variables = ["B01003_001E"]  # Default to total population
        else:
            # Use a specific namespace for FAISS search
            try:
                search_results = search.search("population", top_k=5, namespace="2023-acs-acs5")
                print(f"✅ Found {len(search_results)} variable matches")
                for i, result in enumerate(search_results, 1):
                    print(f"   {i}. {result['variable']}: {result['label']}")
                variables = [result['variable'] for result in search_results[:3]]
            except Exception as e:
                print(f"⚠️  Search failed, using default variables: {e}")
                variables = ["B01003_001E"]  # Default to total population
        
        # Step 5: Generate Census API query
        print("🔗 Step 5: Generating Census API query...")
        
        # Determine geography type from query
        geography_type = "county"
        if "state legislative district (upper chamber)" in query.lower():
            geography_type = "state legislative district (upper chamber)"
        elif "state legislative district (lower chamber)" in query.lower():
            geography_type = "state legislative district (lower chamber)"
        elif "congressional district" in query.lower():
            geography_type = "congressional district"
        elif "metropolitan statistical area" in query.lower() or "msa" in query.lower():
            geography_type = "metropolitan statistical area"
        
        # Get state FIPS from geography_info
        state_fips = geography_info.state_fips[0] if geography_info.state_fips else "06"  # Default to California
        
        # Create geography specification
        geography = StandardGeography(
            for_clause={geography_type: "*"},
            in_clause={"state": state_fips}
        )
        
        # Create API query
        api_query = CensusAPIQuery(
            vintage=dataset_info.vintage,
            dataset=dataset_info.dataset_path,
            get_variables=["NAME"] + variables,
            geography=geography
        )
        
        print(f"✅ API Query: {api_query}")
        print(f"✅ Generated URL: {api_query.build_url()}")
        
        # Test the URL
        print("\n🧪 Testing the generated URL...")
        import requests
        try:
            response = requests.get(api_query.build_url())
            if response.status_code == 200:
                data = response.json()
                print(f"✅ API call successful! Found {len(data)} records")
                if len(data) > 1:  # Skip header row
                    print(f"✅ Sample data: {data[1]}")
            else:
                print(f"❌ API call failed: {response.status_code}")
                print(f"Response: {response.text[:200]}")
        except Exception as e:
            print(f"❌ Error testing URL: {e}")

if __name__ == "__main__":
    test_complex_geography() 