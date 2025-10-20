from pydantic import BaseModel, Field
from typing import Optional
from openai import OpenAI
import instructor
from dotenv import load_dotenv
import os
from typing import Dict, Optional

load_dotenv()

OPENAI_API_KEY= os.getenv('OPENAI_API_KEY')

class InPrincipalCityOrPart(BaseModel):
    metropolitan_statistical_area_micropolitan_statistical_area: str = Field(..., description="FIPS for metro/micro area")
    state_or_part: str = Field(..., description="FIPS for state")

class PrincipalCityOrPart(BaseModel):
    value: str = Field(..., description="FIPS code for the principal city")
    in_: InPrincipalCityOrPart = Field(..., alias="in", description="Nested geography hierarchy")

class Parameters(BaseModel):
    get: Optional[list[str]] = None
    tabulate: Optional[list[str]] = None
    for_: Dict[str, PrincipalCityOrPart] = Field(..., alias="for")

class PrincipalCityQuery(BaseModel):
    name: str
    description: str
    parameters: Parameters
# Patch the LLM
client = instructor.patch(OpenAI(api_key=OPENAI_API_KEY))

# Run a test query
response = client.chat.completions.create(
    model="gpt-4.1",
    messages=[
        {
        "role": "system",
        "content": (
            "You are a structured API assistant for the U.S. Census. "
            "Your job is to return only valid JSON that conforms to the `PrincipalCityQuery` Pydantic model. "
            "When constructing a `for` clause for `principal city (or part)`, you must include BOTH:"
            "- `metropolitan_statistical_area/micropolitan_statistical_area`"
            "- `state (or part)`"
            "These two fields are required in the `in` clause. Do not return partial `in` objects. If the metro FIPS is unknown, do not generate a response."
            "Only fill in `parameters.for` with a dictionary like:\n"
            "{ 'principal city (or part)': { 'value': '*', 'in': { 'metropolitan_statistical_area_micropolitan_statistical_area': '35620', 'state_or_part': '36' } } }\n"
            "Do NOT include `get` or `tabulate` unless explicitly asked.\n"
            "Always include the `parameters.for` field, even if you use wildcards.\n"
            "Only use keys that exist in the schema. Do not guess.\n"
        )
        },
        {
            "role": "user",
            "content": "Tell me about principal cities in Los Angeles metro areas."
        }
    ],
    response_model=PrincipalCityQuery
)

print(response.model_dump_json(indent=2))
