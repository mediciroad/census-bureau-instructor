"""
OpenAI LLM client implementation.
Provides compatibility with existing OpenAI code.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel

try:
    from openai import OpenAI
    import instructor
except ImportError:
    raise ImportError("openai and instructor packages are required for OpenAI support. Install with: pip install openai instructor")

from .base import LLMProvider


class OpenAIClient(LLMProvider):
    """OpenAI LLM client with instructor support."""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        super().__init__(api_key, model)
        self.client = OpenAI(api_key=api_key)
        self.instructor_client = instructor.patch(OpenAI(api_key=api_key))
    
    def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate a chat completion using OpenAI.
        
        Args:
            messages: List of message dictionaries
            model: Model to use (defaults to instance model)
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional parameters
            
        Returns:
            Generated text response
        """
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def embeddings(
        self, 
        text: str, 
        model: Optional[str] = None,
        **kwargs
    ) -> List[float]:
        """
        Generate embeddings using OpenAI.
        
        Args:
            text: Text to embed
            model: Embedding model (defaults to text-embedding-3-small)
            **kwargs: Additional parameters
            
        Returns:
            List of embedding values
        """
        try:
            response = self.client.embeddings.create(
                input=[text],
                model=model or "text-embedding-3-small",
                **kwargs
            )
            return response.data[0].embedding
            
        except Exception as e:
            raise Exception(f"OpenAI embedding error: {str(e)}")
    
    def structured_completion(
        self, 
        messages: List[Dict[str, str]], 
        response_model: type[BaseModel],
        model: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> BaseModel:
        """
        Generate structured completion using OpenAI with instructor.
        
        Args:
            messages: List of message dictionaries
            response_model: Pydantic model class
            model: Model to use
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Instance of the response_model
        """
        try:
            return self.instructor_client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                response_model=response_model,
                temperature=temperature,
                **kwargs
            )
            
        except Exception as e:
            raise Exception(f"OpenAI structured completion error: {str(e)}") 