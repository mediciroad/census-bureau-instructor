"""
Geography models for the Census data pipeline.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class GeographyType(str, Enum):
    """Types of geographic entities."""
    STATE = "state"
    COUNTY = "county"
    PLACE = "place"
    METRO = "metro"
    NATIONAL = "national"


class GeographyMatch(BaseModel):
    """A resolved geographic location with FIPS codes."""
    name: str = Field(..., description="The original location name")
    type: GeographyType = Field(..., description="Type of geographic entity")
    state_fips: Optional[str] = Field(None, description="2-digit state FIPS code")
    county_fips: Optional[str] = Field(None, description="3-digit county FIPS code")
    full_fips: Optional[str] = Field(None, description="Full FIPS code (state + county)")
    confidence: float = Field(..., description="Confidence score (0-1)")
    alternatives: List[Dict[str, Any]] = Field(default=[], description="Alternative matches")


class GeographyResolutionResult(BaseModel):
    """Result of geography resolution for a query."""
    query: str = Field(..., description="Original query")
    matches: List[GeographyMatch] = Field(..., description="Resolved geographic matches")
    primary_match: Optional[GeographyMatch] = Field(None, description="Primary geographic match")
    unresolved_terms: List[str] = Field(default=[], description="Terms that couldn't be resolved")


class FIPSData(BaseModel):
    """FIPS code data structure."""
    state_fips: str = Field(..., description="2-digit state FIPS code")
    state_name: str = Field(..., description="Full state name")
    state_abbr: str = Field(..., description="State abbreviation")
    county_fips: Optional[str] = Field(None, description="3-digit county FIPS code")
    county_name: Optional[str] = Field(None, description="County name")
    full_fips: Optional[str] = Field(None, description="Full FIPS code") 