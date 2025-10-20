from typing import List, Optional, Union
from pydantic import BaseModel, Field
import instructor 
from openai import OpenAI


llm_model = "gpt-3.5-turbo-16k"

from typing import List, Optional
from pydantic import BaseModel, Field

class InCounty(BaseModel):
    state: str = Field(..., description="Example value for the state within the county level")

class County(BaseModel):
    value: str = Field(..., description="Example value for the county geographic level")
    in_: Optional[InCounty] = Field(None, alias='in', description="Nested geographic levels within the county")

class InCountySubdivision(BaseModel):
    state: str = Field(..., description="Example value for the state within the county subdivision level")
    county: str = Field(..., description="Example value for the county within the county subdivision level")

class CountySubdivision(BaseModel):
    value: str = Field(..., description="Example value for the county subdivision geographic level")
    in_: Optional[InCountySubdivision] = Field(None, alias='in', description="Nested geographic levels within the county subdivision")

class InSubminorCivilDivision(BaseModel):
    state: str = Field(..., description="Example value for the state within the subminor civil division level")
    county: str = Field(..., description="Example value for the county within the subminor civil division level")
    county_subdivision: str = Field(..., description="Example value for the county subdivision within the subminor civil division level")

class SubminorCivilDivision(BaseModel):
    value: str = Field(..., description="Example value for the subminor civil division geographic level")
    in_: Optional[InSubminorCivilDivision] = Field(None, alias='in', description="Nested geographic levels within the subminor civil division")

class ForState(BaseModel):
    value: str = Field(..., description="Example value for the state geographic level")
    in_: Optional[dict[str, Union[County, CountySubdivision, SubminorCivilDivision]]] = Field(None, alias='in', description="Nested geographic levels within the state")

from typing import Optional, Union, Dict
from pydantic import BaseModel, Field

# Your existing class definitions...

class Parameters(BaseModel):
    get: List[str] = Field(..., description="Array of data fields to retrieve")
    tabulate: List[str] = Field(..., description="Array of fields to tabulate")
    for_: Dict[str, Union[str, ForState]] = Field(..., alias='for', description="Geographic levels and their values")

class CensusDataQuery(BaseModel):
    name: str
    description: str
    parameters: Parameters
# Sample usage
try:
    query_instance = CensusDataQuery(
        name="Census Query Example",
        description="Query to retrieve census data",
        parameters=Parameters(
            get=["Population", "Age"],
            tabulate=[],
            for_={"state": "06"}  # Example of a simple state level without nested levels
        )
    )
    json_output = query_instance.model_dump_json()
    print(json_output)

except ValidationError as e:
    print("Validation failed:", e)


# Generate JSON from the instance
json_output = query_instance.json()
print(json_output)

# Example JSON data
# data = {
#     "get": ["NAME", "B01001_001E"],
#     "tabulate": [],
#     "us": {
#         "exampleValue": "1",
#         "geoLevelDisplay": "010",
#         "referenceDate": "2021-01-01"
#     },
#     "region": {
#         "exampleValue": "3",
#         "geoLevelDisplay": "020",
#         "referenceDate": "2021-01-01"
#     },
#     "division": {
#         "exampleValue": "5",
#         "geoLevelDisplay": "030",
#         "referenceDate": "2021-01-01"
#     },
#     "state": {
#         "exampleValue": "06",
#         "geoLevelDisplay": "040",
#         "referenceDate": "2021-01-01"
#     },
#     "county": {
#         "exampleValue": "037",
#         "geoLevelDisplay": "050",
#         "referenceDate": "2021-01-01",
#         "in": [
#             {
#                 "name": "state",
#                 "exampleValue": "06",
#                 "isOptionalWithWCFor": True,
#                 "wildcard": True
#             }
#         ]
#     },
#     "county_subdivision": {
#         "exampleValue": "91835",
#         "geoLevelDisplay": "060",
#         "referenceDate": "2021-01-01",
#         "in": [
#             {
#                 "name": "state",
#                 "exampleValue": "48"
#             },
#             {
#                 "name": "county",
#                 "exampleValue": "201",
#                 "isOptionalWithWCFor": True,
#                 "wildcard": True
#             }
#         ]
#     },
#     "subminor_civil_division": {
#         "exampleValue": "76644",
#         "geoLevelDisplay": "067",
#         "referenceDate": "2021-01-01",
#         "in": [
#             {
#                 "name": "state",
#                 "exampleValue": "72"
#             },
#             {
#                 "name": "county",
#                 "exampleValue": "127"
#             },
#             {
#                 "name": "county subdivision",
#                 "exampleValue": "57247"
#             }
#         ]
#     }
# }

# try:
#     query = CensusDataQuery(**data)
#     print("Validation successful")
#     print(query)
# except ValidationError as e:
#     print("Validation failed:", e)

client = instructor.patch(OpenAI(api_key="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"))

resp = client.chat.completions.create(
    model=llm_model,
    messages = [
        {
            "role": "system",
            "content": "I am an endpoint construction agent designed to assist with creating API requests for census data. I can help you select the correct parameters based on your query. The parameters are formed from census data table variables (for 'get') and geographic identifiers (for 'for' and 'in').",
        },
        {
            "role": "user",
            "content": "Give me the population number by race of individuals by county in Prince George's County, Maryland.",
        }
    ],
    response_model=CensusDataQuery
)

print(resp)