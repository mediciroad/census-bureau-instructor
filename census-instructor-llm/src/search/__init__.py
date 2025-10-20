"""
Search provider abstractions and implementations.
Supports FAISS and Pinecone for vector similarity search.
"""

from .base import SearchProvider
from .factory import SearchFactory
from .faiss_search import FAISSSearch

# Optional: Pinecone support (only if package is installed)
try:
    from .pinecone_search import PineconeSearch
    __all__ = ["SearchProvider", "SearchFactory", "FAISSSearch", "PineconeSearch"]
except ImportError:
    # Pinecone not installed - only FAISS is available
    __all__ = ["SearchProvider", "SearchFactory", "FAISSSearch"] 