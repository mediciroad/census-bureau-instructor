"""
Query processing models for the Census data pipeline.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class DatasetInfo(BaseModel):
    """Information about the target Census dataset, identified from a user's query."""
    vintage: int = Field(..., description="The year of the data, e.g., 2022.")
    dataset_path: List[str] = Field(..., description="The API path for the dataset, e.g., ['acs', 'acs1', 'profile'].")

class GeographyInfo(BaseModel):
    """Structured FIPS codes for states and counties identified from a query."""
    state_fips: List[str] = Field(..., description="A list of 2-digit FIPS codes for all states mentioned.")
    county_fips: List[str] = Field(default=[], description="A list of 3-digit FIPS codes for counties, if any.")

class QueryAnalysis(BaseModel):
    """Analyzes the user's query to determine the variable search strategy."""
    search_type: str = Field(..., description="Either 'specific_variables' or 'category_retrieval'.", enum=['specific_variables', 'category_retrieval'])
    search_focus: str = Field(..., description="If 'specific_variables', the query for semantic search. If 'category_retrieval', the name of the category (e.g., 'RACE').")
    filter_by_field: str = Field(default="concept", description="The metadata field for filtering, usually 'concept' or 'group'.") 