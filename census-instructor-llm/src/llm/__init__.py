"""
LLM provider abstractions and implementations.
Supports OpenAI and Gemini providers with unified interface.
"""

from .base import LLMProvider
from .factory import LLMFactory
from .gemini_client import GeminiClient

# Optional: OpenAI support (only if packages are installed)
try:
    from .openai_client import OpenAIClient
    __all__ = ["LLMProvider", "LLMFactory", "OpenAIClient", "GeminiClient"]
except ImportError:
    # OpenAI/instructor not installed - only Gemini is available
    __all__ = ["LLMProvider", "LLMFactory", "GeminiClient"] 