import json
from pydantic import BaseModel, Field
from typing import Optional, Dict, List

with open("data/2023/acs/acs1/examples.json") as f:
    geo_data = json.load(f)

geo_models = {}
model_code = []

def format_identifier(name: str) -> str:
    return name.strip().lower().replace(" ", "_").replace("(", "").replace(")", "").replace("-", "").replace("/", "_")

# Generate nested classes first
for entry in geo_data["fips"]:
    geo_name = entry["name"]
    model_name = format_identifier(geo_name).title().replace("_", "")

    fields = [
        f'    value: str = Field(..., description="Example value for the {geo_name} geographic level")'
    ]

    if "in" in entry:
        parents = entry["in"]
        in_fields = []
        for p in parents:
            p_name = format_identifier(p["name"])
            in_fields.append(f'{p_name}: str = Field(..., description="FIPS for {p["name"]}")')
        nested_class = f"""
class In{model_name}(BaseModel):
{chr(10).join(["    " + f for f in in_fields])}
"""
        model_code.append(nested_class)
        fields.append(f'    in_: Optional[In{model_name}] = Field(None, alias="in", description="Nested geographic levels within {geo_name}")')

    class_def = f"""
class {model_name}(BaseModel):
{chr(10).join(fields)}
"""
    model_code.append(class_def)
    geo_models[geo_name] = model_name

# Now generate the top-level query schema
parameter_fields = '\n'.join([
    '    get: List[str] = Field(..., description="Array of census data variables to retrieve")',
    '    tabulate: List[str] = Field(..., description="Array of fields to tabulate")',
    '    for_: Dict[str, Union[str, ' + ', '.join(list(set(geo_models.values()))) + ']] = Field(..., alias="for", description="Geographic levels and FIPS codes")'
])

final_model = f"""
class Parameters(BaseModel):
{parameter_fields}

class CensusDataQuery(BaseModel):
    name: str
    description: str
    parameters: Parameters
"""

# Combine and print all
full_schema = "\n".join(model_code) + final_model
print(full_schema)
