#!/usr/bin/env python3
"""
Build FAISS indexes for Census variable search.
Downloads metadata and creates searchable indexes.
"""

import os
import json
import numpy as np
import faiss
import requests
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

# Configuration
INDEX_DIR = "faiss_indexes"
META_DIR = "faiss_metadata"
DATA_DIR = "data"
EMBED_DIM = 1536  # OpenAI text-embedding-3-small dimension

# Namespaces to build
NAMESPACES = [
    "2023-acs-acs1",
    "2023-acs-acs5", 
    "2021-acs-acs1",
    "2021-acs-acs5"
]

def get_paths_from_namespace(namespace: str) -> str:
    """Get the data directory path for a namespace."""
    parts = namespace.split("-")
    return os.path.join(DATA_DIR, parts[0], parts[1], parts[2])

def download_dataset_metadata(namespace: str) -> bool:
    """Download metadata for a dataset from Census API."""
    base_url = f"https://api.census.gov/data/{namespace.replace('-', '/')}"
    dataset_dir = get_paths_from_namespace(namespace)
    os.makedirs(dataset_dir, exist_ok=True)

    resources = ["variables.json", "groups.json", "tags.json", "geography.json"]
    success = True
    
    for resource in resources:
        dest_path = os.path.join(dataset_dir, resource)
        if not os.path.exists(dest_path):
            url = f"{base_url}/{resource}"
            try:
                print(f"📥 Downloading {resource} for {namespace}...")
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                with open(dest_path, "w") as f:
                    f.write(response.text)
                print(f"✅ Downloaded {resource} for {namespace}")
            except Exception as e:
                print(f"❌ Failed to download {resource}: {e}")
                success = False
    
    return success

def create_dummy_embeddings(texts: List[str]) -> np.ndarray:
    """Create dummy embeddings for testing (replace with real embeddings later)."""
    # Create deterministic dummy embeddings based on text
    embeddings = []
    for text in texts:
        # Simple hash-based embedding for testing
        import hashlib
        hash_val = int(hashlib.md5(text.encode()).hexdigest()[:8], 16)
        embedding = np.random.RandomState(hash_val).randn(EMBED_DIM)
        embedding = embedding / np.linalg.norm(embedding)  # Normalize
        embeddings.append(embedding)
    return np.array(embeddings, dtype="float32")

def create_faiss_index(namespace: str) -> bool:
    """Create FAISS index for a namespace."""
    dataset_dir = get_paths_from_namespace(namespace)
    var_path = os.path.join(dataset_dir, "variables.json")
    
    if not os.path.exists(var_path):
        print(f"❌ variables.json not found for {namespace}")
        return False

    print(f"🔍 Building FAISS index for {namespace}...")
    
    with open(var_path, "r") as f:
        variables = json.load(f)["variables"]

    items = []
    meta = {}
    idx = 0
    texts = []

    for var_code, var_info in variables.items():
        label = var_info.get("label", "")
        concept = var_info.get("concept", "")
        
        if label:
            # Create searchable text
            full_text = f"{concept}: {label}"
            texts.append(full_text)
            
            # Store metadata
            meta[str(idx)] = {
                "code": var_code,
                "label": label,
                "concept": concept,
                "group": var_info.get("group", ""),
                "predicateType": var_info.get("predicateType", ""),
                "limit": var_info.get("limit", ""),
                "attributes": var_info.get("attributes", "")
            }
            idx += 1

    if not texts:
        print(f"❌ No variables found for {namespace}")
        return False

    print(f"📊 Processing {len(texts)} variables...")
    
    # Create embeddings (dummy for now)
    vectors = create_dummy_embeddings(texts)
    
    # Create FAISS index
    index = faiss.IndexFlatL2(EMBED_DIM)
    index.add(vectors)

    # Save index and metadata
    os.makedirs(INDEX_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    
    index_path = os.path.join(INDEX_DIR, f"{namespace}.index")
    meta_path = os.path.join(META_DIR, f"{namespace}.json")
    
    faiss.write_index(index, index_path)
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    
    print(f"✅ FAISS index created: {index_path}")
    print(f"✅ Metadata saved: {meta_path}")
    print(f"📊 Index contains {len(texts)} variables")
    
    return True

def test_faiss_index(namespace: str) -> bool:
    """Test a FAISS index by loading it."""
    try:
        index_path = os.path.join(INDEX_DIR, f"{namespace}.index")
        meta_path = os.path.join(META_DIR, f"{namespace}.json")
        
        if not os.path.exists(index_path) or not os.path.exists(meta_path):
            print(f"❌ Index or metadata not found for {namespace}")
            return False
        
        # Load index
        index = faiss.read_index(index_path)
        
        # Load metadata
        with open(meta_path, "r") as f:
            metadata = json.load(f)
        
        print(f"✅ Successfully loaded index for {namespace}")
        print(f"📊 Index size: {index.ntotal} vectors")
        print(f"📊 Metadata entries: {len(metadata)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to load index for {namespace}: {e}")
        return False

def build_all_indexes():
    """Build FAISS indexes for all namespaces."""
    print("🚀 Building FAISS Indexes for Census Variables")
    print("=" * 60)
    
    success_count = 0
    
    for namespace in NAMESPACES:
        print(f"\n📦 Processing namespace: {namespace}")
        print("-" * 40)
        
        # Download metadata
        if download_dataset_metadata(namespace):
            # Create index
            if create_faiss_index(namespace):
                # Test the index
                if test_faiss_index(namespace):
                    success_count += 1
                    print(f"✅ Successfully built and tested index for {namespace}")
                else:
                    print(f"❌ Index test failed for {namespace}")
            else:
                print(f"❌ Failed to create index for {namespace}")
        else:
            print(f"❌ Failed to download metadata for {namespace}")
    
    print(f"\n📊 Summary: {success_count}/{len(NAMESPACES)} indexes built successfully")
    
    if success_count == len(NAMESPACES):
        print("🎉 All indexes built successfully!")
    else:
        print("⚠️  Some indexes failed to build")

def main():
    """Main function."""
    build_all_indexes()

if __name__ == "__main__":
    main() 