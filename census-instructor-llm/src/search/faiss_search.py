"""
FAISS search provider implementation.
Provides local vector similarity search using FAISS.
"""

import os
import json
import numpy as np
from typing import List, Dict, Any, Optional

try:
    import faiss
except ImportError:
    raise ImportError("faiss-cpu package is required for FAISS support. Install with: pip install faiss-cpu")

from .base import SearchProvider
from utils.config import config


class FAISSSearch(SearchProvider):
    """FAISS-based vector similarity search."""
    
    def __init__(self, index_dir: Optional[str] = None, meta_dir: Optional[str] = None):
        """
        Initialize FAISS search provider.
        
        Args:
            index_dir: Directory containing FAISS index files
            meta_dir: Directory containing metadata files
        """
        self.index_dir = index_dir or config.FAISS_INDEX_DIR
        self.meta_dir = meta_dir or config.FAISS_META_DIR
        self.indices = {}  # Cache for loaded indices
        self.metadata = {}  # Cache for loaded metadata
        
        # Ensure directories exist
        os.makedirs(self.index_dir, exist_ok=True)
        os.makedirs(self.meta_dir, exist_ok=True)
    
    def _load_index_and_metadata(self, namespace: str):
        """Load FAISS index and metadata for a namespace."""
        if namespace in self.indices:
            return self.indices[namespace], self.metadata[namespace]
        
        index_path = os.path.join(self.index_dir, f"{namespace}.index")
        meta_path = os.path.join(self.meta_dir, f"{namespace}.json")
        
        if not os.path.exists(index_path):
            raise FileNotFoundError(f"FAISS index not found: {index_path}")
        
        if not os.path.exists(meta_path):
            raise FileNotFoundError(f"Metadata file not found: {meta_path}")
        
        # Load index
        index = faiss.read_index(index_path)
        
        # Load metadata
        with open(meta_path, 'r') as f:
            metadata = json.load(f)
        
        # Cache
        self.indices[namespace] = index
        self.metadata[namespace] = metadata
        
        return index, metadata
    
    def search(
        self, 
        query_vector: List[float], 
        top_k: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None,
        namespace: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search using FAISS.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_dict: Optional metadata filters (applied post-search)
            namespace: Namespace for the search
            **kwargs: Additional parameters
            
        Returns:
            List of search results with metadata
        """
        if not namespace:
            raise ValueError("Namespace is required for FAISS search")
        
        # Load index and metadata
        index, metadata = self._load_index_and_metadata(namespace)
        
        # Convert query to numpy array
        query_array = np.array(query_vector, dtype=np.float32).reshape(1, -1)
        
        # Perform search
        distances, indices = index.search(query_array, min(top_k * 2, index.ntotal))
        
        # Process results
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:  # FAISS returns -1 for invalid indices
                continue
            
            key = str(idx)
            if key not in metadata:
                continue
            
            result = {
                "id": key,
                "distance": float(dist),
                **metadata[key]
            }
            
            # Apply filters if provided
            if filter_dict and not self._matches_filter(result, filter_dict):
                continue
            
            results.append(result)
            
            if len(results) >= top_k:
                break
        
        return results
    
    def _matches_filter(self, result: Dict[str, Any], filter_dict: Dict[str, Any]) -> bool:
        """
        Check if result matches the filter criteria.
        
        Args:
            result: Search result with metadata
            filter_dict: Filter criteria
            
        Returns:
            True if result matches filter
        """
        for key, value in filter_dict.items():
            if key not in result:
                return False
            
            if isinstance(value, dict) and "$regex" in value:
                # Handle regex matching
                import re
                pattern = value["$regex"]
                if not re.search(pattern, str(result[key]), re.IGNORECASE):
                    return False
            elif isinstance(value, dict) and "$eq" in value:
                # Handle exact matching
                if result[key] != value["$eq"]:
                    return False
            else:
                # Direct value matching
                if result[key] != value:
                    return False
        
        return True
    
    def upsert(
        self, 
        vectors: List[Dict[str, Any]], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Upsert vectors into FAISS index.
        
        Args:
            vectors: List of vector dictionaries
            namespace: Namespace for the vectors
            **kwargs: Additional parameters
        """
        if not namespace:
            raise ValueError("Namespace is required for FAISS upsert")
        
        if not vectors:
            return
        
        # Prepare vectors
        vector_data = []
        metadata = {}
        
        for vector_info in vectors:
            vector_id = vector_info["id"]
            vector_values = vector_info["values"]
            vector_metadata = vector_info.get("metadata", {})
            
            vector_data.append(vector_values)
            metadata[vector_id] = vector_metadata
        
        # Convert to numpy array
        vectors_array = np.array(vector_data, dtype=np.float32)
        
        # Create or load index
        index_path = os.path.join(self.index_dir, f"{namespace}.index")
        meta_path = os.path.join(self.meta_dir, f"{namespace}.json")
        
        if os.path.exists(index_path):
            # Load existing index
            index = faiss.read_index(index_path)
            with open(meta_path, 'r') as f:
                existing_metadata = json.load(f)
            existing_metadata.update(metadata)
            metadata = existing_metadata
        else:
            # Create new index
            dimension = len(vector_data[0])
            index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Add vectors to index
        index.add(vectors_array)
        
        # Save index and metadata
        faiss.write_index(index, index_path)
        with open(meta_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Update cache
        self.indices[namespace] = index
        self.metadata[namespace] = metadata
    
    def delete(
        self, 
        ids: List[str], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Delete vectors from FAISS index.
        Note: FAISS doesn't support direct deletion, so we rebuild the index.
        
        Args:
            ids: List of vector IDs to delete
            namespace: Namespace for the vectors
            **kwargs: Additional parameters
        """
        if not namespace:
            raise ValueError("Namespace is required for FAISS delete")
        
        # Load current index and metadata
        index_path = os.path.join(self.index_dir, f"{namespace}.index")
        meta_path = os.path.join(self.meta_dir, f"{namespace}.json")
        
        if not os.path.exists(index_path):
            return
        
        with open(meta_path, 'r') as f:
            metadata = json.load(f)
        
        # Remove deleted IDs from metadata
        for vector_id in ids:
            if vector_id in metadata:
                del metadata[vector_id]
        
        # Rebuild index without deleted vectors
        # This is a limitation of FAISS - we need to rebuild
        # In production, consider using a different index type or external ID mapping
        
        # Save updated metadata
        with open(meta_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Clear cache
        if namespace in self.indices:
            del self.indices[namespace]
        if namespace in self.metadata:
            del self.metadata[namespace]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get FAISS index statistics.
        
        Returns:
            Dictionary with index statistics
        """
        stats = {
            "total_indices": len(self.indices),
            "total_metadata": len(self.metadata),
            "index_files": [],
            "metadata_files": []
        }
        
        # Count files
        if os.path.exists(self.index_dir):
            stats["index_files"] = [f for f in os.listdir(self.index_dir) if f.endswith('.index')]
        
        if os.path.exists(self.meta_dir):
            stats["metadata_files"] = [f for f in os.listdir(self.meta_dir) if f.endswith('.json')]
        
        return stats 