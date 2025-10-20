# faiss_main.py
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

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Embedding function
def embed_fn(text: str, model="text-embedding-3-small") -> list:
    response = client.embeddings.create(input=[text], model=model, dimensions=1024)
    return response.data[0].embedding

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

# Load or initialize FAISS index
def load_faiss_index(dim=1024):
    if os.path.exists(INDEX_FILE):
        return faiss.read_index(INDEX_FILE)
    return faiss.IndexIDMap(faiss.IndexFlatIP(dim))

# Load or initialize metadata store
def load_metadata():
    if os.path.exists(META_FILE):
        with open(META_FILE, "r") as f:
            return json.load(f)
    return {}

def save_metadata(meta):
    with open(META_FILE, "w") as f:
        json.dump(meta, f)

# Embed and add to FAISS
def embed_and_index(variables: dict, namespace: str):
    index = load_faiss_index()
    metadata_store = load_metadata()
    
    ids_to_add = []
    vectors_to_add = []
    new_metadata = {}
    
    for code, meta in variables.items():
        uid = f"{namespace}-{code}"
        if uid in metadata_store or code == "NAME":
            continue
        try:
            text = f"{meta.get('label', '')} | {meta.get('concept', '')}"
            embedding = np.array(embed_fn(text), dtype="float32")
            vec_id = int(abs(hash(uid)) % (10 ** 12))  # convert to numeric ID
            
            vectors_to_add.append(embedding)
            ids_to_add.append(vec_id)
            new_metadata[str(vec_id)] = {
                "uid": uid,
                "code": code,
                "concept": meta.get("concept", ""),
                "label": meta.get("label", ""),
                "predicate_type": meta.get("predicateType", ""),
                "group": code.split("_")[0] if "_" in code else "none"
            }
            
            if len(vectors_to_add) == 100:
                index.add_with_ids(np.vstack(vectors_to_add), np.array(ids_to_add))
                print(f"🟢 Added {len(vectors_to_add)} vectors to FAISS")
                vectors_to_add, ids_to_add = [], []

        except Exception as e:
            print(f"❌ Error on variable {code}: {e}")
            time.sleep(1)

    if vectors_to_add:
        index.add_with_ids(np.vstack(vectors_to_add), np.array(ids_to_add))
        print(f"🟢 Final batch of {len(vectors_to_add)} vectors added")

    faiss.write_index(index, INDEX_FILE)
    metadata_store.update(new_metadata)
    save_metadata(metadata_store)

# Bootstrap FAISS
if __name__ == "__main__":
    vars = ensure_variables_loaded("2023", "acs", "acs1")
    embed_and_index(vars, "2023-acs-acs1")
    print("✅ FAISS index built and saved.")
