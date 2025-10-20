"""
Abstract base class for search providers.
Defines the interface for vector similarity search implementations.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class SearchProvider(ABC):
    """Abstract base class for search providers."""
    
    def __init__(self, **kwargs):
        """Initialize search provider with configuration."""
        pass
    
    @abstractmethod
    def search(
        self, 
        query_vector: List[float], 
        top_k: int = 10,
        filter_dict: Optional[Dict[str, Any]] = None,
        namespace: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_dict: Optional metadata filters
            namespace: Optional namespace for results
            **kwargs: Additional provider-specific parameters
            
        Returns:
            List of search results with metadata
        """
        pass
    
    @abstractmethod
    def upsert(
        self, 
        vectors: List[Dict[str, Any]], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Upsert vectors into the search index.
        
        Args:
            vectors: List of vector dictionaries with 'id', 'values', and 'metadata'
            namespace: Optional namespace
            **kwargs: Additional provider-specific parameters
        """
        pass
    
    @abstractmethod
    def delete(
        self, 
        ids: List[str], 
        namespace: Optional[str] = None,
        **kwargs
    ) -> None:
        """
        Delete vectors from the search index.
        
        Args:
            ids: List of vector IDs to delete
            namespace: Optional namespace
            **kwargs: Additional provider-specific parameters
        """
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        """
        Get search index statistics.
        
        Returns:
            Dictionary with index statistics
        """
        pass 