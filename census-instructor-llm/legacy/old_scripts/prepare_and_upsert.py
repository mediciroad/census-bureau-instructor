# prepare_and_upsert.py
import json
import os
import uuid
from openai import OpenAI
from pinecone import Pinecone
from typing import List, Dict
from dotenv import load_dotenv

# --- Real Client Initialization ---
load_dotenv()
try:
    PINECONE_API_KEY = os.environ.get["PINECONE_API_KEY"]
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
except KeyError:
    print("Please set your PINECONE_API_KEY and OPENAI_API_KEY in a .env file.")
    exit(1)

openai_client = OpenAI(api_key=OPENAI_API_KEY)
pc = Pinecone(api_key=PINECONE_API_KEY)

# --- Configuration ---
PINECONE_INDEX_NAME = "census-variables"
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1536

def get_embeddings(texts: List[str]) -> List[List[float]]:
    """Generates embeddings for a list of texts using OpenAI."""
    res = openai_client.embeddings.create(input=texts, model=EMBEDDING_MODEL)
    return [record.embedding for record in res.data]

def process_and_upsert_variables(file_path: str, dataset_name: str, vintage: int):
    """
    Loads a variables.json file, generates real embeddings, and upserts to Pinecone.
    """
    print(f"Connecting to Pinecone index '{PINECONE_INDEX_NAME}'...")
    if PINECONE_INDEX_NAME not in pc.list_indexes().names():
        print(f"Index '{PINECONE_INDEX_NAME}' does not exist. Please create it first in the Pinecone console.")
        return

    index = pc.Index(PINECONE_INDEX_NAME)
    print("Connection successful. Processing file...")

    with open(file_path, 'r') as f:
        data = json.load(f)

    batch_size = 100  # Process and upsert in batches
    vectors_to_upsert: List[Dict] = []
    
    for var_code, var_details in data.get('variables', {}).items():
        if var_details.get("predicateOnly"):
            continue

        label = var_details.get("label", "")
        concept = var_details.get("concept", "")
        
        # Create a rich, searchable sentence from the hierarchical label and concept.
        # This is crucial for good semantic search results.
        searchable_text = f"Variable describing: {label.replace('!!', ', ')}. Concept: {concept}"

        metadata = {
            "dataset": dataset_name,
            "vintage": vintage,
            "variable_code": var_code,
            "original_label": label,
            "concept": concept,
            "group": var_details.get("group", "N/A"),
            "text_for_embedding": searchable_text
        }

        vectors_to_upsert.append({
            "id": str(uuid.uuid4()),
            "metadata": metadata
        })

    print(f"Found {len(vectors_to_upsert)} variables to process.")
    for i in range(0, len(vectors_to_upsert), batch_size):
        batch = vectors_to_upsert[i:i + batch_size]
        texts_to_embed = [item["metadata"]["text_for_embedding"] for item in batch]
        
        print(f"  Generating embeddings for batch {i//batch_size + 1}...")
        embeddings = get_embeddings(texts_to_embed)
        
        for j, item in enumerate(batch):
            item["values"] = embeddings[j]
            
        print(f"  Upserting batch {i//batch_size + 1} to Pinecone...")
        index.upsert(vectors=batch)
        print("  Batch upserted successfully.")
        
    print("\nAll variables have been successfully processed and upserted to Pinecone.")

if __name__ == "__main__":
    # You would run this script once for each dataset you want to support.
    variables_file = "variables_example.json" 
    
    process_and_upsert_variables(
        file_path=variables_file, 
        dataset_name="acs/acs1/profile", # The API path for this dataset
        vintage=2023
    )