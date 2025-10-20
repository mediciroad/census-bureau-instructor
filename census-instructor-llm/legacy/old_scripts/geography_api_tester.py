# index_lookup_tester.py
import json
import os

DATA_DIR = "data"


def get_paths_from_namespace(namespace: str):
    parts = namespace.split("-")
    return os.path.join(DATA_DIR, parts[0], parts[1], parts[2])


def load_geography(namespace: str):
    path = os.path.join(get_paths_from_namespace(namespace), "examples.json")
    with open(path, "r") as f:
        return json.load(f)


def lookup_geography_by_index(index: int, namespace: str = "2023-acs-acs1"):
    geo_data = load_geography(namespace)
    fips_list = geo_data.get("fips", [])
    if index < 0 or index >= len(fips_list):
        raise IndexError(f"Index {index} out of range for fips entries")

    entry = fips_list[index]
    geo_level = entry["name"]
    for_value = entry.get("exampleValue", "*")
    for_clause = f"{geo_level}:{for_value}"

    in_parts = []
    if "in" in entry:
        for parent in entry["in"]:
            pname = parent.get("name")
            pval = parent.get("exampleValue")
            if pval:
                in_parts.append(f"{pname}:{pval}")

    in_clause = ",".join(in_parts) if in_parts else None

    example_url = f"https://api.census.gov/data/2023/acs/acs1?get=NAME,B01001_001E&for={for_clause}"
    if in_clause:
        example_url += f"&in={in_clause}"

    return {
        "index": index,
        "geo_level": geo_level,
        "for": for_clause,
        "in": in_clause,
        "example_url": example_url
    }


if __name__ == "__main__":
    namespace = "2023-acs-acs1"
    for i in range(19):
        try:
            result = lookup_geography_by_index(i, namespace)
            print(f"[{i}] 🌍 {result['geo_level']}")
            print(f"    🔧 for={result['for']}")
            if result["in"]:
                print(f"    🔧 in={result['in']}")
            print(f"    🌐 Example URL: {result['example_url']}")
        except Exception as e:
            print(f"[{i}] ❌ Error: {e}")