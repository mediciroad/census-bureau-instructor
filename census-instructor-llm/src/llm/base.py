"""
Abstract base class for LLM providers.
Defines the interface that all LLM implementations must follow.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, api_key: str, model: str = "gemini-pro"):
        self.api_key = api_key
        self.model = model
    
    @abstractmethod
    def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate a chat completion.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use (overrides default)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Generated text response
        """
        pass
    
    @abstractmethod
    def embeddings(
        self, 
        text: str, 
        model: Optional[str] = None,
        **kwargs
    ) -> List[float]:
        """
        Generate embeddings for text.
        
        Args:
            text: Text to embed
            model: Embedding model to use
            **kwargs: Additional provider-specific parameters
            
        Returns:
            List of embedding values
        """
        pass
    
    @abstractmethod
    def structured_completion(
        self, 
        messages: List[Dict[str, str]], 
        response_model: type[BaseModel],
        model: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> BaseModel:
        """
        Generate a structured completion that conforms to a Pydantic model.
        
        Args:
            messages: List of message dictionaries
            response_model: Pydantic model class for structured output
            model: Model to use
            temperature: Sampling temperature (lower for structured output)
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Instance of the response_model
        """
        pass
    
    def format_messages(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Format messages for the specific provider.
        Override in subclasses if needed.
        
        Args:
            messages: List of message dictionaries
            
        Returns:
            Formatted messages for the provider
        """
        return messages 