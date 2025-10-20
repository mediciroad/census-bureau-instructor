# models.py
from pydantic import BaseModel, Field, model_validator
from typing import List, Optional, Union, Dict

# --- Models for final API Query Construction ---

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
        # This function would contain the logic to construct the final URL string.
        # (Implementation omitted for brevity, but it's the same as in previous examples)
        pass

# --- Models for Pipeline Steps ---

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

# --- Models for Geography Steps ---
class Us(BaseModel):
    value: str = Field(..., description="Example value for the us geographic level")

class Region(BaseModel):
    value: str = Field(..., description="Example value for the region geographic level")

class Division(BaseModel):
    value: str = Field(..., description="Example value for the division geographic level")

class State(BaseModel):
    value: str = Field(..., description="Example value for the state geographic level")

class InCounty(BaseModel):
    state: str = Field(..., description="FIPS for state")

class County(BaseModel):
    value: str = Field(..., description="Example value for the county geographic level")
    in_: Optional[InCounty] = Field(None, alias="in", description="Nested geographic levels within county")

class InCountySubdivision(BaseModel):
    state: str = Field(..., description="FIPS for state")
    county: str = Field(..., description="FIPS for county")

class CountySubdivision(BaseModel):
    value: str = Field(..., description="Example value for the county subdivision geographic level")
    in_: Optional[InCountySubdivision] = Field(None, alias="in", description="Nested geographic levels within county subdivision")

class InPlace(BaseModel):
    state: str = Field(..., description="FIPS for state")

class Place(BaseModel):
    value: str = Field(..., description="Example value for the place geographic level")
    in_: Optional[InPlace] = Field(None, alias="in", description="Nested geographic levels within place")

class InAlaskaNativeRegionalCorporation(BaseModel):
    state: str = Field(..., description="FIPS for state")

class AlaskaNativeRegionalCorporation(BaseModel):
    value: str = Field(..., description="Example value for the alaska native regional corporation geographic level")
    in_: Optional[InAlaskaNativeRegionalCorporation] = Field(None, alias="in", description="Nested geographic levels within alaska native regional corporation")

class AmericanIndianAreaAlaskaNativeAreaHawaiianHomeLand(BaseModel):
    value: str = Field(..., description="Example value for the american indian area/alaska native area/hawaiian home land geographic level")

class MetropolitanStatisticalAreaMicropolitanStatisticalArea(BaseModel):
    value: str = Field(..., description="Example value for the metropolitan statistical area/micropolitan statistical area geographic level")

class InPrincipalCityOrPart(BaseModel):
    metropolitan_statistical_area_micropolitan_statistical_area: str = Field(..., description="FIPS for metro/micro area")
    state_or_part: str = Field(..., description="FIPS for state")

class PrincipalCityOrPart(BaseModel):
    value: str = Field(..., description="FIPS code for the principal city")
    in_: InPrincipalCityOrPart = Field(..., alias="in", description="Nested geography hierarchy")

class InMetropolitanDivision(BaseModel):
    metropolitan_statistical_area_micropolitan_statistical_area: str = Field(..., description="FIPS for metropolitan statistical area/micropolitan statistical area")

class MetropolitanDivision(BaseModel):
    value: str = Field(..., description="Example value for the metropolitan division geographic level")
    in_: Optional[InMetropolitanDivision] = Field(None, alias="in", description="Nested geographic levels within metropolitan division")

class CombinedStatisticalArea(BaseModel):
    value: str = Field(..., description="Example value for the combined statistical area geographic level")

class UrbanArea(BaseModel):
    value: str = Field(..., description="Example value for the urban area geographic level")

class InCongressionalDistrict(BaseModel):
    state: str = Field(..., description="FIPS for state")

class CongressionalDistrict(BaseModel):
    value: str = Field(..., description="Example value for the congressional district geographic level")
    in_: Optional[InCongressionalDistrict] = Field(None, alias="in", description="Nested geographic levels within congressional district")

class InPublicUseMicrodataArea(BaseModel):
    state: str = Field(..., description="FIPS for state")

class PublicUseMicrodataArea(BaseModel):
    value: str = Field(..., description="Example value for the public use microdata area geographic level")
    in_: Optional[InPublicUseMicrodataArea] = Field(None, alias="in", description="Nested geographic levels within public use microdata area")

class InSchoolDistrictElementary(BaseModel):
    state: str = Field(..., description="FIPS for state")

class SchoolDistrictElementary(BaseModel):
    value: str = Field(..., description="Example value for the school district (elementary) geographic level")
    in_: Optional[InSchoolDistrictElementary] = Field(None, alias="in", description="Nested geographic levels within school district (elementary)")

class InSchoolDistrictSecondary(BaseModel):
    state: str = Field(..., description="FIPS for state")

class SchoolDistrictSecondary(BaseModel):
    value: str = Field(..., description="Example value for the school district (secondary) geographic level")
    in_: Optional[InSchoolDistrictSecondary] = Field(None, alias="in", description="Nested geographic levels within school district (secondary)")

class InSchoolDistrictUnified(BaseModel):
    state: str = Field(..., description="FIPS for state")

class SchoolDistrictUnified(BaseModel):
    value: str = Field(..., description="Example value for the school district (unified) geographic level")
    in_: Optional[InSchoolDistrictUnified] = Field(None, alias="in", description="Nested geographic levels within school district (unified)")

# Parameters
class Parameters(BaseModel):
    get: Optional[List[str]] = Field(default=None, description="Optional array of census data variables to retrieve")
    tabulate: Optional[List[str]] = Field(default=None, description="Optional array of fields to tabulate")
    for_: Optional[Dict[str, Union[
        Us, Region, Division, State, County, CountySubdivision, Place,
        AlaskaNativeRegionalCorporation, AmericanIndianAreaAlaskaNativeAreaHawaiianHomeLand,
        MetropolitanStatisticalAreaMicropolitanStatisticalArea, PrincipalCityOrPart, MetropolitanDivision,
        CombinedStatisticalArea, UrbanArea, CongressionalDistrict, PublicUseMicrodataArea,
        SchoolDistrictElementary, SchoolDistrictSecondary, SchoolDistrictUnified]]] = Field(default=None, alias="for", description="Geographic levels and FIPS codes")

# Main query schema
class CensusDataQuery(BaseModel):
    name: str
    description: str
    parameters: Parameters