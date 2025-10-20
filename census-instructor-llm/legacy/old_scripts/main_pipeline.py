# main_pipeline.py
import instructor
import os
from openai import OpenAI
from pinecone import Pinecone
from typing import List
from dotenv import load_dotenv

from models import CensusAPIQuery, DatasetInfo, GeographyInfo, QueryAnalysis, StandardGeography

# --- Client Initialization ---
load_dotenv()
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
openai_client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
instructor_client = instructor.patch(OpenAI(api_key=os.environ["OPENAI_API_KEY"]))

PINECONE_INDEX_NAME = "census-variables"
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSION = 1536

# ==============================================================================
# PIPELINE STEP FUNCTIONS
# ==============================================================================

def step_1_identify_dataset(query: str) -> DatasetInfo:
    """Uses LLM to find the best dataset from a pre-filtered list (simulated RAG)."""
    print("--- Step 1: Identifying Dataset ---")
    rag_context_for_datasets = """
    Based on the user query, here are some potentially relevant datasets:
    1. For detailed demographic profiles: Title: 'ACS 1-Year Data Profiles', Vintage: 2023, Path: ['acs', 'acs1', 'profile']
    2. For population estimates by group: Title: 'Population Estimates', Vintage: 2023, Path: ['pep', 'charagegroups']
    """
    return instructor_client.chat.completions.create(
        model="gpt-4o", response_model=DatasetInfo,
        messages=[
            {"role": "system", "content": "From the user query and context, select the single best dataset and extract its info."},
            {"role": "system", "content": f"CONTEXT: {rag_context_for_datasets}"},
            {"role": "user", "content": query}
        ]
    )

def step_2_identify_geography(query: str) -> GeographyInfo:
    """Uses LLM to extract FIPS codes (simulated RAG)."""
    print("\n--- Step 2: Identifying Geography FIPS Codes ---")
    rag_context_for_geography = "FIPS Codes: California='06', Texas='48', Los Angeles County='037'."
    return instructor_client.chat.completions.create(
        model="gpt-4o", response_model=GeographyInfo,
        messages=[
            {"role": "system", "content": "Extract state and county FIPS codes from the query using the context."},
            {"role": "system", "content": f"CONTEXT: {rag_context_for_geography}"},
            {"role": "user", "content": query}
        ]
    )

def step_3_analyze_variable_intent(query: str) -> QueryAnalysis:
    """Determines if the user wants specific variables or a whole category."""
    print("\n--- Step 3: Analyzing Variable Intent ---")
    return instructor_client.chat.completions.create(
        model="gpt-4o", response_model=QueryAnalysis,
        messages=[
            {"role": "system", "content": "Analyze if the user wants specific variables ('total population') or a category breakdown ('by race')."},
            {"role": "user", "content": query}
        ]
    )

def step_4_find_variables(analysis: QueryAnalysis, dataset_info: DatasetInfo) -> str:
    """Finds variables using either top_k semantic search or broad metadata filtering."""
    print("\n--- Step 4: Finding Relevant Variables in Pinecone ---")
    index = pc.Index(PINECONE_INDEX_NAME)
    base_filter = {"dataset": {"$eq": "/".join(dataset_info.dataset_path)}, "vintage": {"$eq": dataset_info.vintage}}

    if analysis.search_type == 'specific_variables':
        print(f"  Strategy: TOP_K search for '{analysis.search_focus}'")
        res = openai_client.embeddings.create(input=[analysis.search_focus], model=EMBEDDING_MODEL)
        search_results = index.query(vector=res.data[0].embedding, top_k=5, filter=base_filter, include_metadata=True)
    else: # category_retrieval
        print(f"  Strategy: CATEGORY search for '{analysis.search_focus}'")
        category_filter = {analysis.filter_by_field: {"$regex": f".*{analysis.search_focus}.*"}}
        combined_filter = {**base_filter, **category_filter}
        print(f"  Using filter: {combined_filter}")
        # We query with a dummy vector and high top_k to fetch all items matching the metadata filter.
        search_results = index.query(vector=[0.0]*EMBEDDING_DIMENSION, top_k=100, filter=combined_filter, include_metadata=True)
        print(f"  Found {len(search_results['matches'])} variables in the category.")

    context = "Relevant variable candidates:\n"
    for match in search_results.get('matches', []):
        meta = match.get('metadata', {})
        context += f"- Code: {meta.get('variable_code')}, Description: {meta.get('text_for_embedding')}\n"
    return context

def step_5_assemble_final_query(query: str, dataset_info: DatasetInfo, geo_info: GeographyInfo, variable_context: str) -> CensusAPIQuery:
    """Assembles all the pieces into the final, validated API query object."""
    print("\n--- Step 5: Assembling Final API Query ---")
    system_prompt = f"""
    Construct the final `CensusAPIQuery` object using the pre-validated info.
    1. Dataset Info: {dataset_info.model_dump_json()}
    2. Geography Info: {geo_info.model_dump_json()}
    3. Variable Candidates: Use these to select the EXACT variable codes for `get_variables`. Always include 'NAME'.
    CONTEXT: {variable_context}
    """
    return instructor_client.chat.completions.create(
        model="gpt-4o", response_model=CensusAPIQuery,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Original User Query: {query}"}
        ]
    )

# ==============================================================================
# MAIN ORCHESTRATOR
# ==============================================================================
if __name__ == "__main__":
    user_query = "Give me a full breakdown by race for the total population in Texas from the 2023 ACS Data Profiles."
    
    try:
        dataset_info = step_1_identify_dataset(user_query)
        geo_info = step_2_identify_geography(user_query)
        variable_analysis = step_3_analyze_variable_intent(user_query)
        variable_context = step_4_find_variables(variable_analysis, dataset_info)
        final_query_object = step_5_assemble_final_query(user_query, dataset_info, geo_info, variable_context)

        print("\n" + "="*50 + "\n      FINAL, VALIDATED RESULT\n" + "="*50)
        print("\nGenerated Pydantic Object:")
        print(final_query_object.model_dump_json(indent=2))
        
        # The .build_url() method on the Pydantic model would generate the final string
        # print("\nGenerated API URL:")
        # print(final_query_object.build_url())
    
    except Exception as e:
        print(f"\nAn error occurred during the pipeline: {e}")