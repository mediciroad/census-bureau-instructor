#!/usr/bin/env python3
"""
Test the complete API call generation pipeline.
Tests query parsing, geography resolution, dataset identification, and API URL generation.
"""

import sys
import os
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from llm import LLMFactory
from geography import GeographyResolver
from search import SearchFactory
from models import DatasetInfo, GeographyInfo, QueryAnalysis, CensusAPIQuery, StandardGeography

load_dotenv()

def test_complete_pipeline():
    """Test the complete pipeline from natural language to Census API URL."""
    print("🔗 Testing Complete API Call Generation Pipeline")
    print("=" * 60)
    
    # Initialize components
    llm = LLMFactory.get_default_provider()
    geography_resolver = GeographyResolver()
    search = SearchFactory.get_default_provider()
    
    # Test queries
    test_queries = [
        "Give me poverty data for California counties in 2023",
        "Show me population by race for Los Angeles County, CA in 2023",
        "What's the median income in Texas in 2023?",
        "Give me housing data for New York in 2023"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-" * 50)
        
        try:
            # Step 1: Extract dataset information
            print("🔍 Step 1: Extracting dataset information...")
            dataset_info = llm.structured_completion(
                messages=[
                    {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Always respond with valid JSON."},
                    {"role": "user", "content": query}
                ],
                response_model=DatasetInfo
            )
            print(f"✅ Dataset: {dataset_info}")
            
            # Step 2: Resolve geography
            print("🗺️  Step 2: Resolving geography...")
            geography_result = geography_resolver.resolve_query(query)
            print(f"✅ Geography matches: {len(geography_result.matches)}")
            if geography_result.primary_match:
                print(f"✅ Primary match: {geography_result.primary_match.name} ({geography_result.primary_match.type.value})")
                print(f"✅ FIPS codes: State={geography_result.primary_match.state_fips}, County={geography_result.primary_match.county_fips}")
            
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
            
            # Step 4: Search for relevant variables
            print("🔍 Step 4: Searching for variables...")
            if query_analysis.search_type == "specific_variables":
                # Search for specific variables
                query_vector = llm.embeddings(query_analysis.search_focus)
                search_results = search.search(
                    query_vector=query_vector,
                    top_k=5,
                    namespace=f"{dataset_info.vintage}-acs-acs5"
                )
                print(f"✅ Found {len(search_results)} variable matches")
                for i, result in enumerate(search_results[:3]):
                    print(f"   {i+1}. {result.get('code', 'N/A')}: {result.get('label', 'N/A')}")
            else:
                print(f"✅ Category retrieval: {query_analysis.search_focus}")
            
            # Step 5: Generate Census API query
            print("🔗 Step 5: Generating Census API query...")
            
            # Build geography clause
            if geography_result.primary_match:
                if geography_result.primary_match.type.value == "county":
                    geography = StandardGeography(
                        for_clause={"county": geography_result.primary_match.county_fips},
                        in_clause={"state": geography_result.primary_match.state_fips}
                    )
                else:
                    geography = StandardGeography(
                        for_clause={"county": "*"},
                        in_clause={"state": geography_result.primary_match.state_fips}
                    )
            else:
                # Default to national level
                geography = StandardGeography(
                    for_clause={"state": "*"}
                )
            
            # Build variables list
            variables = ["NAME"]
            if query_analysis.search_type == "specific_variables" and search_results:
                variables.extend([result.get('code', '') for result in search_results[:3] if result.get('code')])
            else:
                # Add some default variables based on category
                if "poverty" in query.lower():
                    variables.extend(["B17001_001E", "B17001_002E"])  # Poverty variables
                elif "population" in query.lower():
                    variables.extend(["B01003_001E"])  # Total population
                elif "income" in query.lower():
                    variables.extend(["B19013_001E"])  # Median income
                elif "housing" in query.lower():
                    variables.extend(["B25003_001E", "B25003_002E"])  # Housing variables
            
            # Create API query
            api_query = CensusAPIQuery(
                vintage=dataset_info.vintage,
                dataset=dataset_info.dataset_path,
                get_variables=variables,
                geography=geography
            )
            
            print(f"✅ API Query: {api_query}")
            print(f"✅ Generated URL: {api_query.build_url()}")
            
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
        
        print()

def test_faiss_data_availability():
    """Test what data is available in the FAISS database."""
    print("\n📊 Testing FAISS Data Availability")
    print("=" * 50)
    
    try:
        search = SearchFactory.get_default_provider()
        stats = search.get_stats()
        
        print(f"✅ FAISS stats: {stats}")
        
        # Test search functionality
        llm = LLMFactory.get_default_provider()
        
        # Test a simple search
        test_queries = [
            "poverty",
            "population",
            "income",
            "housing",
            "race"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Searching for: {query}")
            try:
                query_vector = llm.embeddings(query)
                results = search.search(
                    query_vector=query_vector,
                    top_k=3,
                    namespace="2023-acs-acs5"
                )
                
                if results:
                    print(f"✅ Found {len(results)} results:")
                    for i, result in enumerate(results):
                        print(f"   {i+1}. {result.get('code', 'N/A')}: {result.get('label', 'N/A')}")
                else:
                    print("⚠️  No results found")
                    
            except Exception as e:
                print(f"❌ Search failed: {e}")
        
    except Exception as e:
        print(f"❌ FAISS test failed: {e}")

def test_missing_data_handling():
    """Test how the system handles missing data."""
    print("\n❓ Testing Missing Data Handling")
    print("=" * 50)
    
    try:
        llm = LLMFactory.get_default_provider()
        search = SearchFactory.get_default_provider()
        
        # Test with a query that might not have data
        query = "Give me data about unicorns in California"
        
        print(f"📝 Query: {query}")
        
        # Try to extract dataset info
        dataset_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Dataset: {dataset_info}")
        
        # Try to search for variables
        query_vector = llm.embeddings("unicorns")
        results = search.search(
            query_vector=query_vector,
            top_k=3,
            namespace="2023-acs-acs5"
        )
        
        if results:
            print(f"✅ Found {len(results)} results (unexpected)")
        else:
            print("✅ No results found (expected for 'unicorns')")
            print("💡 System should handle missing data gracefully")
        
    except Exception as e:
        print(f"❌ Missing data test failed: {e}")

def main():
    """Run all pipeline tests."""
    print("🚀 Testing Complete Census API Pipeline")
    print("=" * 60)
    
    test_complete_pipeline()
    test_faiss_data_availability()
    test_missing_data_handling()
    
    print("\n✅ All pipeline tests completed!")

if __name__ == "__main__":
    main() 