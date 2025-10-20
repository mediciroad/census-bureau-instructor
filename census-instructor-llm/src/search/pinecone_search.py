"""
Pinecone search provider implementation.
Provides cloud-based vector similarity search using Pinecone.
"""

from typing import List, Dict, Any, Optional

try:
    from pinecone import Pinecone
except ImportError:
    raise ImportError("pinecone-client package is required for Pinecone support. Install with: pip install pinecone-client")

from .base import SearchProvider
from utils.config import config


class PineconeSearch(SearchProvider):
    """Pinecone-based vector similarity search."""
    
    def __init__(self, api_key: Optional[str] = None, index_name: Optional[str] = None):
        """
        Initialize Pinecone search provider.
        
        Args:
            api_key: Pinecone API key
            index_name: Pinecone index name
        """
        self.api_key = api_key or config.PINECONE_API_KEY
        self.index_name = index_name or config.PINECONE_INDEX_NAME
        
        if not self.api_key:
            raise ValueError("Pinecone API key is required")
        
        # Initialize Pinecone client
        self.pc = Pinecone(api_key=self.api_key)
        self.index = self.pc.Index(self.index_name)
    
    def search(
        self, 
        query_vector: List[float], 
        top_k: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None,
        namespace: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search using Pinecone.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_dict: Optional metadata filters
            namespace: Namespace for the search
            **kwargs: Additional parameters
            
        Returns:
            List of search results with metadata
        """
        try:
            # Prepare query parameters
            query_params = {
                "vector": query_vector,
                "top_k": top_k,
                "include_metadata": True
            }
            
            # Add namespace if provided
            if namespace:
                query_params["namespace"] = namespace
            
            # Add filters if provided
            if filter_dict:
                query_params["filter"] = filter_dict
            
            # Add additional parameters
            query_params.update(kwargs)
            
            # Perform search
            response = self.index.query(**query_params)
            
            # Process results
            results = []
            for match in response.get("matches", []):
                result = {
                    "id": match.get("id"),
                    "distance": match.get("score", 0.0),
                    **match.get("metadata", {})
                }
                results.append(result)
            
            return results
            
        except Exception as e:
            raise Exception(f"Pinecone search error: {str(e)}")
    
    def upsert(
        self, 
        vectors: List[Dict[str, Any]], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Upsert vectors into Pinecone index.
        
        Args:
            vectors: List of vector dictionaries
            namespace: Namespace for the vectors
            **kwargs: Additional parameters
        """
        try:
            # Prepare vectors for Pinecone format
            pinecone_vectors = []
            for vector_info in vectors:
                pinecone_vector = {
                    "id": vector_info["id"],
                    "values": vector_info["values"],
                    "metadata": vector_info.get("metadata", {})
                }
                pinecone_vectors.append(pinecone_vector)
            
            # Prepare upsert parameters
            upsert_params = {
                "vectors": pinecone_vectors
            }
            
            # Add namespace if provided
            if namespace:
                upsert_params["namespace"] = namespace
            
            # Add additional parameters
            upsert_params.update(kwargs)
            
            # Perform upsert
            self.index.upsert(**upsert_params)
            
        except Exception as e:
            raise Exception(f"Pinecone upsert error: {str(e)}")
    
    def delete(
        self, 
        ids: List[str], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Delete vectors from Pinecone index.
        
        Args:
            ids: List of vector IDs to delete
            namespace: Namespace for the vectors
            **kwargs: Additional parameters
        """
        try:
            # Prepare delete parameters
            delete_params = {
                "ids": ids
            }
            
            # Add namespace if provided
            if namespace:
                delete_params["namespace"] = namespace
            
            # Add additional parameters
            delete_params.update(kwargs)
            
            # Perform delete
            self.index.delete(**delete_params)
            
        except Exception as e:
            raise Exception(f"Pinecone delete error: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get Pinecone index statistics.
        
        Returns:
            Dictionary with index statistics
        """
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vector_count": stats.get("total_vector_count", 0),
                "dimension": stats.get("dimension", 0),
                "index_fullness": stats.get("index_fullness", 0),
                "namespaces": stats.get("namespaces", {}),
                "index_name": self.index_name
            }
        except Exception as e:
            return {
                "error": f"Failed to get Pinecone stats: {str(e)}",
                "index_name": self.index_name
            } 