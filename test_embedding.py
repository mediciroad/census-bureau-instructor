#!/usr/bin/env python3
"""
Test the embedding functionality.
"""

import sys
import os
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from llm import LLMFactory

load_dotenv()

def test_embedding():
    """Test the embedding functionality."""
    print("🧠 Testing Embedding Functionality")
    print("=" * 50)
    
    try:
        llm = LLMFactory.get_default_provider()
        
        # Test simple embedding
        text = "poverty data"
        embedding = llm.embeddings(text)
        
        print(f"✅ Embedding generated successfully")
        print(f"✅ Embedding length: {len(embedding)}")
        print(f"✅ First few values: {embedding[:5]}")
        
        # Test another embedding
        text2 = "population by race"
        embedding2 = llm.embeddings(text2)
        
        print(f"✅ Second embedding length: {len(embedding2)}")
        
    except Exception as e:
        print(f"❌ Embedding test failed: {e}")

if __name__ == "__main__":
    test_embedding() 