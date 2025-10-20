"""
Configuration management for the Census Data Query Assistant.
Supports multiple LLM providers and search backends.
"""

import os
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    """Application configuration with support for multiple providers."""
    
    # LLM Provider Configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini")
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    
    # Search Provider Configuration
    SEARCH_PROVIDER: str = os.getenv("SEARCH_PROVIDER", "faiss")
    
    # Model Configuration
    DEFAULT_LLM_MODEL: str = os.getenv("DEFAULT_LLM_MODEL", "gemini-2.5-flash")
    DEFAULT_EMBEDDING_MODEL: str = os.getenv("DEFAULT_EMBEDDING_MODEL", "text-embedding-3-small")
    EMBEDDING_DIMENSION: int = int(os.getenv("EMBEDDING_DIMENSION", "1536"))
    
    # Data Paths
    DATA_DIR: str = os.getenv("DATA_DIR", "census-instructor-llm/data")
    FAISS_INDEX_DIR: str = os.getenv("FAISS_INDEX_DIR", "census-instructor-llm/faiss-indexes")
    FAISS_META_DIR: str = os.getenv("FAISS_META_DIR", "census-instructor-llm/faiss_metadata")
    
    # FIPS Data Paths
    FIPS_DIR: str = os.getenv("FIPS_DIR", "census-instructor-llm/fips")
    STATE_FIPS_FILE: str = os.getenv("STATE_FIPS_FILE", "census-instructor-llm/fips/national_state2020.txt")
    COUNTY_FIPS_FILE: str = os.getenv("COUNTY_FIPS_FILE", "census-instructor-llm/fips/national_county2020.txt")
    
    def validate(self) -> None:
        """Validate required configuration."""
        if self.LLM_PROVIDER == "gemini" and not self.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required when using Gemini provider")

# Global configuration instance
config = Config()
config.validate() 