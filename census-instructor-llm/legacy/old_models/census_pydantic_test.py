# Census Query Pydantic
from typing import List, Optional, Union, Dict
from pydantic import BaseModel, Field
import instructor
from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
print(OPENAI_API_KEY)

# Define geographic level models
# Define geographic level models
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

# Patch LLM and test
if __name__ == "__main__":
    client = instructor.patch(OpenAI(api_key=OPENAI_API_KEY))

    test_queries = [
        "Tell me about principal cities in Los Angeles metro areas."
        "List county subdivisions in Travis County, Texas.",
        "Total population in the United States.",
        "Show unemployment data across U.S. regions.",
        "Median income in Cook County, Illinois.",
        "What are the school districts in California?",
        "Tell me about principal cities in New York metro areas."
    ]

    for q in test_queries:
        print(f"\n🧪 Query: {q}")
        try:
            resp = client.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {
                    "role": "system",
                    "content": (
                        """
                        You are a highly precise endpoint construction agent for the U.S. Census API. 
                        You extract structured parameters to construct API calls using the CensusDataQuery schema. 
                        Focus on filling out the `parameters.for` field with accurate FIPS-based geographic hierarchy data.

                        Instructions:
                        1. Only populate `parameters.get` and `parameters.tabulate` if the user explicitly asks for variables or tabulations.
                        2. If the user asks *only* for geography, leave `get` and `tabulate` as `null`.
                        3. Use wildcards (`*`) for geographic levels unless a specific geography (e.g., Georgia, Cook County) is mentioned.
                        4. For nested geographies (e.g., county subdivision), use the `in` field to reflect their geographic hierarchy.
                        For example: `county subdivision` must include `state` and `county` under its `in` clause.
                        5. All geographic levels must match the format defined in the Pydantic schema.
                        6. Use state and county FIPS codes. If the state is 'Maryland', use '24'. For 'Prince George’s County', use '033'.
                        7. If a geographic level supports `in`, populate it unless the query is general.
                        8. Avoid returning `parameters.for` as a string. It must be a dictionary mapping to Pydantic objects.

                        Examples of correct `parameters.for` values:

                        "Get total population in the United States."
                        → "for": { "us": { "value": "1" } }

                        "Show unemployment data across U.S. regions."
                        → "for": { "region": { "value": "*" } }

                        "Education statistics by census division."
                        → "for": { "division": { "value": "*" } }

                        "Median income by state."
                        → "for": { "state": { "value": "*" } }

                        "Poverty in counties of Georgia."
                        → "for": { "county": { "value": "*" }, "in": { "state": "13" } }

                        "List county subdivisions in Travis County, Texas."
                        → "for": { "county subdivision": { "value": "*", "in": { "state": "48", "county": "453" } } }

                        "Get data for Atlanta, Georgia."
                        → "for": { "place": { "value": "*", "in": { "state": "13" } } }

                        "Income levels by Alaska Native corporations in Alaska."
                        → "for": { "alaska native regional corporation": { "value": "*", "in": { "state": "02" } } }

                        "Stats for American Indian areas."
                        → "for": { "american indian area/alaska native area/hawaiian home land": { "value": "*" } }

                        "Demographics of all metro/micro areas."
                        → "for": { "metropolitan statistical area/micropolitan statistical area": { "value": "*" } }

                        Special Note:
                        For `principal city (or part)` geography, always include BOTH:
                        - `metropolitan_statistical_area/micropolitan_statistical_area`
                        - `state (or part)`

                        Example:
                        "Tell me about principal cities in New York metro areas."
                        → 
                        "for": {
                        "principal city (or part)": {
                            "value": "*",
                            "in": {
                            "metropolitan_statistical_area_micropolitan_statistical_area": "35620",
                            "state_or_part": "36"
                            }
                        }
                        }

                        "Median rent in divisions of the Los Angeles metro area."
                        → "for": { "metropolitan division": { "value": "*", "in": { "metropolitan statistical area/micropolitan statistical area": "31080" } } }

                        "Combined statistical areas in Pennsylvania."
                        → "for": { "combined statistical area": { "value": "*" } }

                        "Housing units in urban areas."
                        → "for": { "urban area": { "value": "*" } }

                        "Healthcare coverage in Florida's districts."
                        → "for": { "congressional district": { "value": "*", "in": { "state": "12" } } }

                        "PUMA-level income data in North Carolina."
                        → "for": { "public use microdata area": { "value": "*", "in": { "state": "37" } } }

                        "Elementary school district stats in California."
                        → "for": { "school district (elementary)": { "value": "*", "in": { "state": "06" } } }

                        "Secondary school district populations in Arizona."
                        → "for": { "school district (secondary)": { "value": "*", "in": { "state": "04" } } }

                        "Unified school district breakdown in Texas."
                        → "for": { "school district (unified)": { "value": "*", "in": { "state": "48" } } }

                        If a level is not recognized, omit it. Always favor valid, minimal structures that conform to the schema.
                        """)
                    },
                    {
                        "role": "user",
                        "content": q
                    }
                ],
                response_model=CensusDataQuery
            )
            print(resp.model_dump_json(indent=2))
        except Exception as e:
            print(f"❌ Error processing query: {e}")


