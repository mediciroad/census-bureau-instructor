# faiss_query_nl.py
import os
import json
import numpy as np
import faiss
from openai import OpenAI
from dotenv import load_dotenv
from collections import Counter
import requests

load_dotenv()

INDEX_DIR = "faiss_indexes"
META_DIR = "faiss_metadata"
DATA_DIR = "data"
EMBED_DIM = 1024
DEFAULT_NAMESPACE = "2023-acs-acs1"

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def embed_query(text: str, model="text-embedding-3-small") -> np.ndarray:
    response = client.embeddings.create(input=[text], model=model, dimensions=EMBED_DIM)
    return np.array(response.data[0].embedding, dtype="float32").reshape(1, -1)

def embed_text_batch(texts: list[str], model="text-embedding-3-small") -> np.ndarray:
    response = client.embeddings.create(input=texts, model=model, dimensions=EMBED_DIM)
    return np.array([r.embedding for r in response.data], dtype="float32")

def get_paths_from_namespace(namespace: str):
    parts = namespace.split("-")
    return os.path.join(DATA_DIR, parts[0], parts[1], parts[2])

def download_dataset_metadata(namespace: str):
    base_url = f"https://api.census.gov/data/{namespace.replace('-', '/')}"
    dataset_dir = get_paths_from_namespace(namespace)
    os.makedirs(dataset_dir, exist_ok=True)

    resources = ["variables.json", "groups.json", "tags.json", "geography.json"]
    for resource in resources:
        dest_path = os.path.join(dataset_dir, resource)
        if not os.path.exists(dest_path):
            url = f"{base_url}/{resource}"
            try:
                response = requests.get(url)
                response.raise_for_status()
                with open(dest_path, "w") as f:
                    f.write(response.text)
                print(f"✅ Downloaded {resource} for {namespace}")
            except Exception as e:
                print(f"❌ Failed to download {resource}: {e}")

def create_faiss_index(namespace: str):
    dataset_dir = get_paths_from_namespace(namespace)
    var_path = os.path.join(dataset_dir, "variables.json")
    if not os.path.exists(var_path):
        raise FileNotFoundError(f"variables.json not found for {namespace}")

    with open(var_path, "r") as f:
        variables = json.load(f)["variables"]

    items = []
    meta = {}
    idx = 0
    texts = []
    id_map = []

    for var_code, var_info in variables.items():
        label = var_info.get("label", "")
        concept = var_info.get("concept", "")
        if label:
            full_text = f"{concept}: {label}"
            texts.append(full_text)
            meta[str(idx)] = {"code": var_code, "label": label, "concept": concept, "group": var_info.get("group")}
            id_map.append(idx)
            idx += 1

    vectors = embed_text_batch(texts)
    index = faiss.IndexFlatL2(EMBED_DIM)
    index.add(vectors)

    os.makedirs(INDEX_DIR, exist_ok=True)
    os.makedirs(META_DIR, exist_ok=True)
    faiss.write_index(index, os.path.join(INDEX_DIR, f"{namespace}.index"))
    with open(os.path.join(META_DIR, f"{namespace}.json"), "w") as f:
        json.dump(meta, f)
    print(f"✅ FAISS index and metadata created for {namespace}")

def load_faiss_and_meta(namespace: str, allow_create: bool = False):
    index_path = os.path.join(INDEX_DIR, f"{namespace}.index")
    meta_path = os.path.join(META_DIR, f"{namespace}.json")

    if not os.path.exists(index_path) or not os.path.exists(meta_path):
        if allow_create:
            print(f"⚙️ Index or metadata for {namespace} missing. Attempting to download...")
            download_dataset_metadata(namespace)
            create_faiss_index(namespace)
        else:
            print(f"⚠️ FAISS index or metadata not found for {namespace}. Falling back to default: {DEFAULT_NAMESPACE}")
            namespace = DEFAULT_NAMESPACE
            index_path = os.path.join(INDEX_DIR, f"{namespace}.index")
            meta_path = os.path.join(META_DIR, f"{namespace}.json")

    index = faiss.read_index(index_path)
    with open(meta_path, "r") as f:
        metadata = json.load(f)
    return index, metadata

def load_tags(namespace: str):
    tag_path = os.path.join(get_paths_from_namespace(namespace), "tags.json")
    if os.path.exists(tag_path):
        with open(tag_path, "r") as f:
            return json.load(f).get("tags", [])
    return []

def extract_relevant_tags(query: str, tags: list):
    matched_tags = []
    q = query.lower()
    for tag in tags:
        if isinstance(tag, str) and tag.lower() in q:
            matched_tags.append(tag)
    return matched_tags

def infer_best_group(indices, metadata_store, threshold=5):
    group_counts = Counter()
    for idx in indices:
        key = str(idx)
        if key in metadata_store:
            group = metadata_store[key].get("group", "")
            if group:
                group_counts[group] += 1
    if not group_counts:
        return None
    most_common = group_counts.most_common(1)[0]
    return most_common[0] if most_common[1] >= threshold else None

def get_all_variables_for_group(metadata_store, group):
    return [v for v in metadata_store.values() if v.get("group") == group]

def hybrid_search(namespace: str, query: str, top_k: int = 10, smart_filter: bool = True, allow_create: bool = False):
    index, metadata_store = load_faiss_and_meta(namespace, allow_create=allow_create)
    tags = load_tags(namespace)
    tag_matches = extract_relevant_tags(query, tags)
    query_vec = embed_query(query)
    D, I = index.search(query_vec, top_k * 5)

    best_group = None
    if smart_filter:
        best_group = infer_best_group(I[0], metadata_store)
        print(f"📌 Inferred best group: {best_group}")

    results = []
    for dist, idx in zip(D[0], I[0]):
        key = str(idx)
        if key not in metadata_store:
            continue
        record = metadata_store[key]

        if tag_matches:
            concept = record.get("concept", "").lower()
            if not any(tag.lower() in concept for tag in tag_matches):
                continue

        if best_group and record.get("group") != best_group:
            continue

        results.append({"id": key, "distance": dist, **record})
        if len(results) >= top_k:
            break

    if best_group:
        group_vars = get_all_variables_for_group(metadata_store, best_group)
        print(f"📦 Found {len(group_vars)} variables in group {best_group}")

    return results

if __name__ == "__main__":
    namespace = "2023-acs-acs1"
    query = "poverty by race in households"
    results = hybrid_search(namespace, query, allow_create=True)
    for r in results:
        print(f"🔍 {r['code']} - {r['label']} (Group: {r['group']}) [{r['distance']:.3f}]")
