# geography_api_builder.py
import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv
from difflib import get_close_matches

load_dotenv()

DATA_DIR = "data"
DEFAULT_GEO_LEVEL = "state"
DEFAULT_STATE_CODE = "11"  # DC
STATE_FIPS_FILE = "fips/national_state2020.txt"
COUNTY_FIPS_FILE = "fips/national_county2020.txt"

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def get_paths_from_namespace(namespace: str):
    parts = namespace.split("-")
    return os.path.join(DATA_DIR, parts[0], parts[1], parts[2])

def load_geography(namespace: str):
    geo_path = os.path.join(get_paths_from_namespace(namespace), "examples.json")
    if not os.path.exists(geo_path):
        raise FileNotFoundError(f"Missing examples.json for namespace {namespace}")
    with open(geo_path, "r") as f:
        return json.load(f)

def load_state_fips():
    states = {}
    with open(STATE_FIPS_FILE, "r") as f:
        for line in f.readlines()[1:]:
            parts = line.strip().split("\t")
            if len(parts) >= 2:
                name, code = parts[:2]
                states[name.lower()] = code.zfill(2)
    return states

def load_county_fips():
    counties = {}
    with open(COUNTY_FIPS_FILE, "r") as f:
        for line in f.readlines()[1:]:
            parts = line.strip().split("\t")
            if len(parts) < 4:
                continue
            state_name, county_name, state_fips, county_fips = parts[:4]
            key = f"{county_name.lower()} {state_name.lower()}"
            counties[key] = (state_fips.zfill(2), county_fips.zfill(3))
    return counties

def find_geo_level_from_query(query: str, geo_data: dict):
    options = [entry["name"] for entry in geo_data.get("fips", [])]
    prompt = f"""
You are a helpful assistant identifying the best Census geography level from a query.
Given the following geography levels:
{json.dumps(options, indent=2)}
Determine which level is most appropriate for the user's request: "{query}"
Respond only with the geography name from the list. If unsure, return "state".
"""
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You output only valid geography names from the list."},
            {"role": "user", "content": prompt}
        ]
    )
    output = response.choices[0].message.content.strip()
    return output if output in options else DEFAULT_GEO_LEVEL

def resolve_state_code(query: str, state_lookup: dict):
    lower_query = query.lower()
    for name in state_lookup:
        if name in lower_query:
            return state_lookup[name]

    shortlist = get_close_matches(lower_query, list(state_lookup.keys()), n=10, cutoff=0.4)
    prompt = f"""
You are a helpful assistant. Based on the user's query:
"{query}"
Choose the most likely state name from the following shortlist:
{json.dumps(shortlist)}
Respond with the exact state name from the list.
If nothing matches, return 'unknown'.
"""
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Output only a matching state name from the list or 'unknown'."},
            {"role": "user", "content": prompt}
        ]
    )
    match = response.choices[0].message.content.strip().lower()
    return state_lookup.get(match, None)

def resolve_county_and_state(query: str, county_lookup: dict):
    county_keys = list(county_lookup.keys())
    shortlist = get_close_matches(query.lower(), county_keys, n=100, cutoff=0.1)
    prompt = f"""
You are a helpful assistant. Based on the user's query:
"{query}"
Choose the most likely (county name, state name) combination from the following shortlist:
{json.dumps(shortlist)}
Respond with the exact county-state key from the list.
If nothing matches, return 'unknown'.
"""
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Output only a matching county-state key or 'unknown'."},
            {"role": "user", "content": prompt}
        ]
    )
    match = response.choices[0].message.content.strip().lower()
    return county_lookup.get(match, (DEFAULT_STATE_CODE, None))

def build_geo_params(geo_level: str, query: str, geo_data: dict):
    state_lookup = load_state_fips()
    county_lookup = load_county_fips()
    entry = next((e for e in geo_data["fips"] if e["name"] == geo_level), None)
    if not entry:
        raise ValueError(f"Geography level '{geo_level}' not found")

    params = {}

    for parent in entry.get("in", []):
        pname = parent["name"]
        if pname == "state":
            fips = resolve_state_code(query, state_lookup)
            params[pname] = fips if fips else "*"
        elif pname == "county":
            state_fips, county_fips = resolve_county_and_state(query, county_lookup)
            params["state"] = state_fips if state_fips else "*"
            params["county"] = county_fips if county_fips else "*"
        else:
            params[pname] = "*"

    if geo_level == "state":
        state_fips = resolve_state_code(query, state_lookup)
        for_value = state_fips if state_fips else "*"
    elif geo_level == "county":
        state_fips, county_fips = resolve_county_and_state(query, county_lookup)
        params["state"] = state_fips if state_fips else "*"
        for_value = county_fips if county_fips else "*"
    else:
        for_value = "*"

    for_clause = f"{geo_level}:{for_value}"
    in_clause = ",".join(f"{k}:{v}" for k, v in params.items() if k != geo_level)

    return for_clause, in_clause if in_clause else None

if __name__ == "__main__":
    namespace = "2023-acs-acs1"
    geo_data = load_geography(namespace)

    test_queries = [
        "Total population in the United States",
        "Income distribution by state",
        "Household size across regions",
        "Education levels in census divisions",
        "Poverty rate in Georgia counties",
        "School enrollment in Atlanta, Georgia",
        "Employment in Alaska Native regional corporations in Alaska",
        "Child poverty in unified school districts in Texas",
        "Health insurance coverage in congressional districts in Florida",
        "Median income in county subdivisions of Cook County, Illinois",
        "Commuting patterns in metropolitan divisions in California",
        "Population density in principal cities in New York",
        "Demographics in urban areas across the country",
        "Housing characteristics in micropolitan statistical areas",
        "Poverty status in combined statistical areas in Pennsylvania",
        "Income distribution in PUMAs in North Carolina",
        "Housing units in American Indian areas in Arizona"
    ]

    for query in test_queries:
        print(f"\n🧪 Query: {query}")
        geo_level = find_geo_level_from_query(query, geo_data)
        for_param, in_param = build_geo_params(geo_level, query, geo_data)
        print(f"🌍 Geo level: {geo_level}")
        print(f"🔧 for={for_param}")
        if in_param:
            print(f"🔧 in={in_param}")
