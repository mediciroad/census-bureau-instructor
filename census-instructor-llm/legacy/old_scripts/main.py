# main.py
import os
import json
import requests
import hashlib
import numpy as np
from openai import OpenAI
from pinecone import Pinecone
from dotenv import load_dotenv

load_dotenv()

# Constants
DATA_DIR = "data"
INDEX_NAME = "census-variable-index"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
pc = Pinecone(api_key=os.environ.get('PINECONE_API_KEY'))

# Embedding function using OpenAI
def embed_fn(text: str, model="text-embedding-3-large") -> list:
    response = client.embeddings.create(input=[text], 
                                        model=model,
                                        dimensions=1024)
    return response.data[0].embedding

# Ensure variables metadata is downloaded and stored locally
def ensure_variables_loaded(year: str, branch: str, subbranch: str = "") -> dict:
    base_path = os.path.join(DATA_DIR, year, branch, subbranch)
    var_path = os.path.join(base_path, "variables.json")
    if not os.path.exists(var_path):
        url = f"https://api.census.gov/data/{year}/{branch}/{subbranch}/variables.json".rstrip("/")
        r = requests.get(url)
        r.raise_for_status()
        os.makedirs(base_path, exist_ok=True)
        with open(var_path, "w") as f:
            f.write(r.text)
    with open(var_path, "r") as f:
        return json.load(f)["variables"]

# Initialize Pinecone client and return existing index
# Assumes index was already manually created with appropriate configuration
def init_pinecone():
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    return pc.Index(INDEX_NAME)

# Embed and upsert variables to Pinecone
def embed_and_upsert_to_pinecone(variables: dict, namespace: str, pinecone_index):
    batch = []
    for code, meta in variables.items():
        if code == "NAME": continue
        text = f"{meta.get('label', '')} | {meta.get('concept', '')}"
        embedding = embed_fn(text)
        metadata = {
            "code": code,
            "concept": meta.get("concept", ""),
            "label": meta.get("label", ""),
            "predicate_type": meta.get("predicateType", ""),
            "group": code.split("_")[0] if "_" in code else None
        }
        batch.append({
            "id": f"{namespace}-{code}",
            "values": embedding,
            "metadata": metadata
        })

        if len(batch) == 100:
            pinecone_index.upsert(vectors=batch, namespace=namespace)
            batch = []
    if batch:
        pinecone_index.upsert(vectors=batch, namespace=namespace)

# Bootstrap a common dataset
def bootstrap_common_dataset(year="2023", branch="acs", subbranch="acs1"):
    namespace = f"{year}-{branch}-{subbranch}"
    variables = ensure_variables_loaded(year, branch, subbranch)
    # index = init_pinecone()
    index = pc.Index("census-variable-index")

    embed_and_upsert_to_pinecone(variables, namespace, index)
    print(f"✅ Upserted {len(variables)} variables into Pinecone namespace: {namespace}")

if __name__ == "__main__":
    bootstrap_common_dataset()