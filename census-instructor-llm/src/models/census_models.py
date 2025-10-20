"""
Census API query models for structured data requests.
"""

from pydantic import BaseModel, Field, model_validator
from typing import List, Optional, Union, Dict


class StandardGeography(BaseModel):
    """Specifies geography using standard 'for' and 'in' clauses."""
    for_clause: Dict[str, str] = Field(..., description="Primary geography level and codes. e.g., {'county': '*'}")
    in_clause: Optional[Dict[str, str]] = Field(default=None, description="Optional larger geography to nest within. e.g., {'state': '06'}")

class UcgidGeography(BaseModel):
    """Specifies geography using a Uniform Census Geography Identifier (ucgid)."""
    ucgid: str = Field(..., description="A single or comma-separated list of fully qualified GEOIDs.")
    is_pseudo: bool = Field(default=False, description="Set to True for a collection of geographies.")

class Predicate(BaseModel):
    """A filter for a single non-geographic variable."""
    variable: str = Field(..., description="The variable name to filter on, e.g., 'HISP'.")
    value: Union[str, int, float] = Field(..., description="The value to filter by, e.g., '2'.")

class CensusAPIQuery(BaseModel):
    """Represents a complete, structured request to the U.S. Census Bureau's Data API."""
    vintage: int = Field(..., description="The year of the data survey or estimate.")
    dataset: List[str] = Field(..., description="The list of strings forming the dataset API path.")
    get_variables: List[str] = Field(..., description="List of variable names to retrieve. Always include 'NAME'.")
    geography: Union[StandardGeography, UcgidGeography] = Field(..., description="The geographic specification for the query.")
    filters: Optional[List[Predicate]] = Field(default=None, description="Optional list of predicates to filter data.")
    
    @model_validator(mode='after')
    def _validate_query_rules(self) -> 'CensusAPIQuery':
        if len(self.get_variables) > 50:
            raise ValueError("Cannot request more than 50 variables in a single query.")
        if 'NAME' not in self.get_variables:
            self.get_variables.insert(0, 'NAME') # Ensure NAME is always included
        return self

    def build_url(self) -> str:
        """Build the final Census API URL from the query parameters."""
        import urllib.parse
        
        # Base URL
        base_url = f"https://api.census.gov/data/{self.vintage}/{'/'.join(self.dataset)}"
        
        # Build query parameters
        params = []
        
        # Add get variables
        params.append(f"get={','.join(self.get_variables)}")
        
        # Add geography
        if isinstance(self.geography, StandardGeography):
            # URL encode geography names that contain spaces
            for_clause = ','.join([f"{urllib.parse.quote(k)}:{v}" for k, v in self.geography.for_clause.items()])
            params.append(f"for={for_clause}")
            
            if self.geography.in_clause:
                in_clause = ','.join([f"{urllib.parse.quote(k)}:{v}" for k, v in self.geography.in_clause.items()])
                params.append(f"in={in_clause}")
                print(f"🔍 Debug in_clause: {self.geography.in_clause} → {in_clause}")
        else:
            params.append(f"ucgid={self.geography.ucgid}")
        
        # Add filters
        if self.filters:
            for predicate in self.filters:
                params.append(f"{predicate.variable}={predicate.value}")
        
        # Combine URL
        return f"{base_url}?{'&'.join(params)}" 