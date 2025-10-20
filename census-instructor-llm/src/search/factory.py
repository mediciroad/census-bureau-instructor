"""
Search provider factory for easy switching between providers.
"""

from typing import Optional
from .base import SearchProvider
from .faiss_search import FAISSSearch
from utils.config import config


class SearchFactory:
    """Factory for creating search provider instances."""
    
    @staticmethod
    def create_provider(
        provider: Optional[str] = None,
        **kwargs
    ) -> SearchProvider:
        """
        Create a search provider instance.
        
        Args:
            provider: Provider name ('faiss' or 'pinecone')
            **kwargs: Provider-specific configuration
            
        Returns:
            Search provider instance
        """
        provider = provider or config.SEARCH_PROVIDER
        
        if provider == "faiss":
            return FAISSSearch(**kwargs)
        
        else:
            raise ValueError(f"Unsupported search provider: {provider}. Only 'faiss' is supported.")
    
    @staticmethod
    def get_default_provider() -> SearchProvider:
        """
        Get the default search provider based on configuration.
        
        Returns:
            Default search provider instance
        """
        return SearchFactory.create_provider() 