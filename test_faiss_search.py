#!/usr/bin/env python3
"""
Test FAISS search functionality without hitting API limits.
"""

import sys
import os
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from search import SearchFactory

load_dotenv()

def test_faiss_search():
    """Test FAISS search functionality."""
    print("🔍 Testing FAISS Search Functionality")
    print("=" * 50)
    
    try:
        search = SearchFactory.get_default_provider()
        stats = search.get_stats()
        
        print(f"✅ FAISS stats: {stats}")
        
        # Test loading a specific namespace
        namespace = "2023-acs-acs5"
        
        # Test search with dummy embedding
        dummy_embedding = [0.1] * 1536  # Dummy embedding vector
        
        print(f"\n🔍 Testing search in namespace: {namespace}")
        
        try:
            results = search.search(
                query_vector=dummy_embedding,
                top_k=5,
                namespace=namespace
            )
            
            if results:
                print(f"✅ Found {len(results)} results:")
                for i, result in enumerate(results):
                    print(f"   {i+1}. {result.get('code', 'N/A')}: {result.get('label', 'N/A')}")
            else:
                print("⚠️  No results found")
                
        except Exception as e:
            print(f"❌ Search failed: {e}")
        
        # Test with a different namespace
        namespace2 = "2023-acs-acs1"
        print(f"\n🔍 Testing search in namespace: {namespace2}")
        
        try:
            results2 = search.search(
                query_vector=dummy_embedding,
                top_k=3,
                namespace=namespace2
            )
            
            if results2:
                print(f"✅ Found {len(results2)} results:")
                for i, result in enumerate(results2):
                    print(f"   {i+1}. {result.get('code', 'N/A')}: {result.get('label', 'N/A')}")
            else:
                print("⚠️  No results found")
                
        except Exception as e:
            print(f"❌ Search failed: {e}")
        
    except Exception as e:
        print(f"❌ FAISS test failed: {e}")

def test_index_loading():
    """Test loading individual indexes."""
    print("\n📊 Testing Index Loading")
    print("=" * 50)
    
    import faiss
    import json
    
    namespaces = ["2023-acs-acs1", "2023-acs-acs5", "2021-acs-acs1", "2021-acs-acs5"]
    
    for namespace in namespaces:
        try:
            index_path = f"faiss_indexes/{namespace}.index"
            meta_path = f"faiss_metadata/{namespace}.json"
            
            if os.path.exists(index_path) and os.path.exists(meta_path):
                # Load index
                index = faiss.read_index(index_path)
                
                # Load metadata
                with open(meta_path, "r") as f:
                    metadata = json.load(f)
                
                print(f"✅ {namespace}: {index.ntotal} vectors, {len(metadata)} metadata entries")
            else:
                print(f"❌ {namespace}: Files not found")
                
        except Exception as e:
            print(f"❌ {namespace}: {e}")

def main():
    """Run all FAISS tests."""
    print("🚀 Testing FAISS Search System")
    print("=" * 60)
    
    test_index_loading()
    test_faiss_search()
    
    print("\n✅ All FAISS tests completed!")

if __name__ == "__main__":
    main() 