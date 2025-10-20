"""
LLM provider factory for easy switching between providers.
"""

from typing import Optional
from .base import LLMProvider
from .gemini_client import GeminiClient
from utils.config import config


class LLMFactory:
    """Factory for creating LLM provider instances."""
    
    @staticmethod
    def create_provider(
        provider: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None
    ) -> LLMProvider:
        """
        Create an LLM provider instance.
        
        Args:
            provider: Provider name ('openai' or 'gemini')
            api_key: API key for the provider
            model: Model name
            
        Returns:
            LLM provider instance
        """
        provider = provider or config.LLM_PROVIDER
        
        if provider == "gemini":
            api_key = api_key or config.GEMINI_API_KEY
            model = model or "gemini-2.5-flash"
            return GeminiClient(api_key=api_key, model=model)
        
        elif provider == "openai":
            try:
                from .openai_client import OpenAIClient
                api_key = api_key or config.OPENAI_API_KEY
                model = model or "gpt-4o-mini"
                return OpenAIClient(api_key=api_key, model=model)
            except ImportError:
                raise ImportError(
                    "OpenAI support requires 'openai' and 'instructor' packages. "
                    "Install them with: pip install openai instructor\n"
                    "Or switch to Gemini by setting LLM_PROVIDER=gemini in your .env file"
                )
        
        else:
            raise ValueError(
                f"Unsupported LLM provider: {provider}. "
                f"Supported providers: 'gemini', 'openai' (if installed)"
            )
    
    @staticmethod
    def get_default_provider() -> LLMProvider:
        """
        Get the default LLM provider based on configuration.
        
        Returns:
            Default LLM provider instance
        """
        return LLMFactory.create_provider() 