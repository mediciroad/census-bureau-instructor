#!/usr/bin/env python3
"""
Migration example: Converting from old OpenAI code to new modular architecture.
"""

import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from llm import LLMFactory
from search import SearchFactory
from models import CensusAPIQuery, StandardGeography, DatasetInfo, GeographyInfo, QueryAnalysis

load_dotenv()

def old_openai_approach():
    """Example of the old OpenAI approach (from census_pydantic_city.py)."""
    print("🔴 OLD APPROACH (OpenAI only)")
    print("=" * 50)
    
    # Old code would look like this:
    old_code = '''
    from openai import OpenAI
    import instructor
    from pydantic import BaseModel, Field
    
    # Hard-coded OpenAI client
    client = instructor.patch(OpenAI(api_key=os.getenv('OPENAI_API_KEY')))
    
    # Direct OpenAI call with instructor
    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[...],
        response_model=PrincipalCityQuery
    )
    '''
    
    print("Issues with old approach:")
    print("❌ Hard-coded to OpenAI")
    print("❌ No abstraction layer")
    print("❌ Difficult to test")
    print("❌ Vendor lock-in")
    print("❌ Mixed concerns")
    print()

def new_modular_approach():
    """Example of the new modular approach."""
    print("🟢 NEW APPROACH (Modular with Gemini)")
    print("=" * 50)
    
    try:
        # Create LLM provider (uses Gemini by default)
        llm = LLMFactory.get_default_provider()
        print(f"✅ Using LLM provider: {type(llm).__name__}")
        
        # Create search provider (uses FAISS by default)
        search = SearchFactory.get_default_provider()
        print(f"✅ Using search provider: {type(search).__name__}")
        
        # Example query processing
        query = "Tell me about principal cities in Los Angeles metro areas"
        
        # Step 1: Extract dataset information
        dataset_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "Extract dataset information from Census queries."},
                {"role": "user", "content": query}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Dataset Info: {dataset_info}")
        
        # Step 2: Extract geography information
        geography_info = llm.structured_completion(
            messages=[
                {"role": "system", "content": "Extract FIPS codes for states and counties."},
                {"role": "user", "content": query}
            ],
            response_model=GeographyInfo
        )
        print(f"✅ Geography Info: {geography_info}")
        
        # Step 3: Analyze query intent
        query_analysis = llm.structured_completion(
            messages=[
                {"role": "system", "content": "Analyze query intent for variable search."},
                {"role": "user", "content": query}
            ],
            response_model=QueryAnalysis
        )
        print(f"✅ Query Analysis: {query_analysis}")
        
        # Step 4: Create final Census API query
        census_query = CensusAPIQuery(
            vintage=2023,
            dataset=["acs", "acs1", "profile"],
            get_variables=["NAME", "B01003_001E"],  # Example variables
            geography=StandardGeography(
                for_clause={"principal city (or part)": "*"},
                in_clause={
                    "metropolitan statistical area/micropolitan statistical area": "35620",
                    "state (or part)": "06"
                }
            )
        )
        
        print(f"✅ Census API Query: {census_query}")
        print(f"✅ Generated URL: {census_query.build_url()}")
        
        # Benefits of new approach
        print("\nBenefits of new approach:")
        print("✅ Provider agnostic")
        print("✅ Easy to test")
        print("✅ Modular architecture")
        print("✅ Easy to switch providers")
        print("✅ Clear separation of concerns")
        
    except Exception as e:
        print(f"❌ Error in new approach: {e}")

def demonstrate_provider_switching():
    """Demonstrate how easy it is to switch providers."""
    print("\n🔄 PROVIDER SWITCHING DEMONSTRATION")
    print("=" * 50)
    
    # Switch to OpenAI (if available)
    if os.getenv("OPENAI_API_KEY"):
        try:
            llm_openai = LLMFactory.create_provider("openai")
            print(f"✅ Switched to OpenAI: {type(llm_openai).__name__}")
            
            response = llm_openai.chat_completion([
                {"role": "user", "content": "What is 2+2?"}
            ])
            print(f"✅ OpenAI response: {response[:50]}...")
            
        except Exception as e:
            print(f"❌ OpenAI switch failed: {e}")
    else:
        print("⚠️  OpenAI API key not available")
    
    # Switch to Pinecone (if available)
    if os.getenv("PINECONE_API_KEY"):
        try:
            search_pinecone = SearchFactory.create_provider("pinecone")
            print(f"✅ Switched to Pinecone: {type(search_pinecone).__name__}")
            
            stats = search_pinecone.get_stats()
            print(f"✅ Pinecone stats: {stats}")
            
        except Exception as e:
            print(f"❌ Pinecone switch failed: {e}")
    else:
        print("⚠️  Pinecone API key not available")

def demonstrate_testing():
    """Demonstrate how easy it is to test the modular architecture."""
    print("\n🧪 TESTING DEMONSTRATION")
    print("=" * 50)
    
    # Test LLM provider
    try:
        llm = LLMFactory.create_provider("gemini")
        
        # Mock test
        test_messages = [{"role": "user", "content": "Hello"}]
        response = llm.chat_completion(test_messages)
        
        assert len(response) > 0, "Response should not be empty"
        print("✅ LLM provider test passed")
        
    except Exception as e:
        print(f"❌ LLM provider test failed: {e}")
    
    # Test search provider
    try:
        search = SearchFactory.create_provider("faiss")
        stats = search.get_stats()
        
        assert "index_files" in stats, "Stats should contain index_files"
        print("✅ Search provider test passed")
        
    except Exception as e:
        print(f"❌ Search provider test failed: {e}")

def main():
    """Run the migration demonstration."""
    print("🚀 MIGRATION DEMONSTRATION")
    print("=" * 60)
    
    old_openai_approach()
    new_modular_approach()
    demonstrate_provider_switching()
    demonstrate_testing()
    
    print("\n" + "=" * 60)
    print("✅ Migration demonstration completed!")
    print("\nNext steps:")
    print("1. Set up your .env file with API keys")
    print("2. Run: python test_modular_architecture.py")
    print("3. Start using the new modular architecture")

if __name__ == "__main__":
    main() 