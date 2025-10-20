# faiss_batch_embed.py
import os
import json
import requests
import numpy as np
import faiss
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Constants
DATA_DIR = "data"
INDEX_FILE = "faiss_census.index"
META_FILE = "faiss_metadata.json"
EMBED_DIM = 1024
BATCH_SIZE = 100

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Embedding function (batch mode)
def batch_embed(texts: list, model="text-embedding-3-small") -> list:
    response = client.embeddings.create(input=texts, model=model, dimensions=EMBED_DIM)
    return [np.array(e.embedding, dtype="float32") for e in response.data]

# Ensure variables metadata is downloaded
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

# Load or initialize FAISS index and metadata
def load_or_init():
    if os.path.exists(INDEX_FILE):
        index = faiss.read_index(INDEX_FILE)
    else:
        index = faiss.IndexIDMap(faiss.IndexFlatIP(EMBED_DIM))

    if os.path.exists(META_FILE):
        with open(META_FILE, "r") as f:
            metadata = json.load(f)
    else:
        metadata = {}

    return index, metadata

def save_all(index, metadata):
    faiss.write_index(index, INDEX_FILE)
    with open(META_FILE, "w") as f:
        json.dump(metadata, f)

# Batch embed and upsert

def embed_and_index(variables: dict, namespace: str):
    index, metadata_store = load_or_init()
    texts, ids, meta = [], [], {}

    for code, data in variables.items():
        uid = f"{namespace}-{code}"
        if uid in metadata_store or code == "NAME":
            continue

        text = f"{data.get('label', '')} | {data.get('concept', '')}"
        texts.append(text)
        vec_id = int(abs(hash(uid)) % (10 ** 12))
        ids.append(vec_id)
        meta[str(vec_id)] = {
            "uid": uid,
            "code": code,
            "concept": data.get("concept", ""),
            "label": data.get("label", ""),
            "predicate_type": data.get("predicateType", ""),
            "group": code.split("_")[0] if "_" in code else "none"
        }

        if len(texts) >= BATCH_SIZE:
            try:
                vectors = batch_embed(texts)
                index.add_with_ids(np.vstack(vectors), np.array(ids))
                metadata_store.update(meta)
                print(f"✅ Added batch of {len(texts)} vectors.")
            except Exception as e:
                print(f"❌ Batch error: {e}")
            texts, ids, meta = [], [], {}

    if texts:
        vectors = batch_embed(texts)
        index.add_with_ids(np.vstack(vectors), np.array(ids))
        metadata_store.update(meta)
        print(f"✅ Final batch of {len(texts)} vectors added.")

    save_all(index, metadata_store)

if __name__ == "__main__":
    vars = ensure_variables_loaded("2023", "acs", "acs1")
    embed_and_index(vars, "2023-acs-acs1")
    print("✅ Batch FAISS index complete.")