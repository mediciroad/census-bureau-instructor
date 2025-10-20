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
        
        elif provider == "pinecone":
            try:
                from .pinecone_search import PineconeSearch
                return PineconeSearch(**kwargs)
            except ImportError:
                raise ImportError(
                    "Pinecone support requires the 'pinecone' package. "
                    "Install it with: pip install pinecone>=7.0.0\n"
                    "Or switch to FAISS by setting SEARCH_PROVIDER=faiss in your .env file"
                )
        
        else:
            raise ValueError(
                f"Unsupported search provider: {provider}. "
                f"Supported providers: 'faiss', 'pinecone' (if installed)"
            )
    
    @staticmethod
    def get_default_provider() -> SearchProvider:
        """
        Get the default search provider based on configuration.
        
        Returns:
            Default search provider instance
        """
        return SearchFactory.create_provider() 