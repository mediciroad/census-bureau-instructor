#!/usr/bin/env python3
"""
Test script for the modular Census Data Query Assistant.
Demonstrates the new architecture with Gemini LLM support.
"""

import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from llm import LLMFactory
from search import SearchFactory
from models import DatasetInfo, GeographyInfo, QueryAnalysis, CensusAPIQuery, StandardGeography
from utils.config import config

load_dotenv()

def test_llm_providers():
    """Test Gemini LLM provider."""
    print("🧪 Testing LLM Providers")
    print("=" * 50)
    
    # Test Gemini (default)
    try:
        llm = LLMFactory.create_provider("gemini")
        print(f"✅ Gemini client created successfully")
        
        # Test chat completion
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is 2+2?"}
        ]
        
        response = llm.chat_completion(messages)
        print(f"✅ Gemini chat completion: {response[:100]}...")
        
        # Test structured completion
        response = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Always respond with valid JSON."},
                {"role": "user", "content": "I want 2023 ACS data for California"}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Gemini structured completion: {response}")
        
    except Exception as e:
        print(f"❌ Gemini test failed: {e}")

def test_search_providers():
    """Test FAISS search provider."""
    print("\n🔍 Testing Search Providers")
    print("=" * 50)
    
    # Test FAISS
    try:
        search = SearchFactory.create_provider("faiss")
        print(f"✅ FAISS search provider created successfully")
        
        stats = search.get_stats()
        print(f"✅ FAISS stats: {stats}")
        
    except Exception as e:
        print(f"❌ FAISS test failed: {e}")

def test_census_query_generation():
    """Test generating a Census API query using the modular architecture."""
    print("\n📊 Testing Census Query Generation")
    print("=" * 50)
    
    try:
        # Create LLM provider
        llm = LLMFactory.get_default_provider()
        
        # Test query: "Give me poverty data by race for California counties in 2023"
        query = "Give me poverty data by race for California counties in 2023"
        
        # Step 1: Identify dataset
        dataset_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Dataset Info: {dataset_info}")
        
        # Step 2: Identify geography
        geography_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract FIPS codes for states and counties. California FIPS is '06'. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=GeographyInfo
        )
        print(f"✅ Geography Info: {geography_info}")
        
        # Step 3: Analyze query intent
        query_analysis = llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Analyze if the user wants specific variables or category breakdown. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=QueryAnalysis
        )
        print(f"✅ Query Analysis: {query_analysis}")
        
        # Step 4: Create final Census API query
        census_query = CensusAPIQuery(
            vintage=2023,
            dataset=["acs", "acs1", "profile"],
            get_variables=["NAME", "B17001_001E", "B17001_002E"],  # Example poverty variables
            geography=StandardGeography(
                for_clause={"county": "*"},
                in_clause={"state": "06"}
            )
        )
        
        print(f"✅ Census API Query: {census_query}")
        print(f"✅ Generated URL: {census_query.build_url()}")
        
    except Exception as e:
        print(f"❌ Census query generation failed: {e}")

def test_configuration():
    """Test configuration management."""
    print("\n⚙️  Testing Configuration")
    print("=" * 50)
    
    print(f"LLM Provider: {config.LLM_PROVIDER}")
    print(f"Search Provider: {config.SEARCH_PROVIDER}")
    print(f"Default LLM Model: {config.DEFAULT_LLM_MODEL}")
    print(f"Default Embedding Model: {config.DEFAULT_EMBEDDING_MODEL}")
    print(f"Data Directory: {config.DATA_DIR}")
    
    # Test provider creation
    try:
        llm = LLMFactory.get_default_provider()
        print(f"✅ Default LLM provider created: {type(llm).__name__}")
        
        search = SearchFactory.get_default_provider()
        print(f"✅ Default search provider created: {type(search).__name__}")
        
    except Exception as e:
        print(f"❌ Provider creation failed: {e}")

def main():
    """Run all tests."""
    print("🚀 Testing Modular Census Data Query Assistant")
    print("=" * 60)
    
    test_configuration()
    test_llm_providers()
    test_search_providers()
    test_census_query_generation()
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    main() 