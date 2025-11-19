#!/usr/bin/env python3
"""
Generalized Census API query processor that handles any geography type and dynamically finds variables.
"""

import sys
import os
import re
import requests
from typing import List, Dict, Any, Optional, Tuple

from llm.factory import LLMFactory
from geography.resolver import GeographyResolver
from search.factory import SearchFactory
from models.query_models import DatasetInfo, GeographyInfo, QueryAnalysis
from models.census_models import CensusAPIQuery, StandardGeography
from utils.geography_reference import GeographyReference
from utils.geographic_validator import geographic_validator
from utils.config import config


class GeneralizedCensusProcessor:
    """
    Generalized processor that can handle any Census query and generate appropriate API calls.
    """
    
    def __init__(self):
        """Initialize the processor with all components."""
        self.llm = LLMFactory.create_provider()
        self.geography_resolver = GeographyResolver(fips_dir=config.FIPS_DIR)
        self.search = SearchFactory.create_provider()
        self.geography_reference = GeographyReference()
        
        # Comprehensive Census API geography types (based on 2023 ACS 5-year)
        self.geography_types = {
            # Core administrative geographies
            'united states': 'us',
            'us': 'us',
            'nation': 'us',
            'national': 'us',
            'region': 'region',
            'division': 'division',
            'state': 'state',
            'county': 'county',
            
            # Legislative districts
            'congressional district': 'congressional district',
            'state legislative district (upper chamber)': 'state legislative district (upper chamber)',
            'state legislative district (lower chamber)': 'state legislative district (lower chamber)',
            'senate district': 'state legislative district (upper chamber)',
            'house district': 'state legislative district (lower chamber)',
            'assembly district': 'state legislative district (lower chamber)',
            
            # Census geographic units
            'census tract': 'tract',  # Note: API uses 'tract', not 'census tract'
            'tract': 'tract',
            'block group': 'block group',
            'county subdivision': 'county subdivision',
            'subminor civil division': 'subminor civil division',
            
            # Places and urban areas
            'place': 'place',
            'city': 'place',
            'town': 'place',
            'village': 'place',
            'consolidated city': 'consolidated city',
            'urban area': 'urban area',
            
            # Metropolitan and statistical areas
            'metropolitan statistical area': 'metropolitan statistical area/micropolitan statistical area',
            'micropolitan statistical area': 'metropolitan statistical area/micropolitan statistical area',
            'metropolitan area': 'metropolitan statistical area/micropolitan statistical area',
            'metro area': 'metropolitan statistical area/micropolitan statistical area',
            'msa': 'metropolitan statistical area/micropolitan statistical area',
            'cbsa': 'metropolitan statistical area/micropolitan statistical area',
            'combined statistical area': 'combined statistical area',
            'csa': 'combined statistical area',
            'metropolitan division': 'metropolitan division',
            
            # School districts
            'school district': 'school district (unified)',
            'elementary school district': 'school district (elementary)',
            'secondary school district': 'school district (secondary)',
            'unified school district': 'school district (unified)',
            
            # Specialized geographies
            'zip code': 'zip code tabulation area',
            'zip code tabulation area': 'zip code tabulation area',
            'zcta': 'zip code tabulation area',
            'public use microdata area': 'public use microdata area',
            'puma': 'public use microdata area',
            
            # Tribal areas
            'tribal area': 'american indian area/alaska native area/hawaiian home land',
            'reservation': 'american indian area/alaska native area (reservation or statistical entity only)',
            'tribal census tract': 'tribal census tract',
            'tribal block group': 'tribal block group',
            'alaska native regional corporation': 'alaska native regional corporation',
            'hawaiian home land': 'american indian area (off-reservation trust land only)/hawaiian home land',
            
            # Common aliases and colloquial terms
            'district': 'congressional district',  # Most common meaning
            'ward': 'state legislative district (upper chamber)',  # DC wards
            'neighborhood': 'place',  # Closest approximation
            'suburb': 'place',
            'township': 'county subdivision',
            'borough': 'place',
            'parish': 'county',  # Louisiana parishes
        }
        
        # Common variable categories for better search
        self.variable_categories = {
            'population': ['population', 'total population', 'people'],
            'unemployment': ['unemployment', 'unemployed', 'labor force'],
            'income': ['income', 'median income', 'household income', 'earnings'],
            'housing': ['housing', 'housing units', 'homeownership', 'tenure'],
            'education': ['education', 'school', 'degree', 'college'],
            'poverty': ['poverty', 'poor', 'below poverty'],
            'race': ['race', 'ethnicity', 'hispanic'],
            'age': ['age', 'elderly', 'senior', 'young'],
            'employment': ['employment', 'employed', 'workforce'],
            'transportation': ['transportation', 'commute', 'vehicle'],
            'health': ['health', 'insurance', 'disability'],
        }
    
    def extract_geography_type(self, query: str) -> Optional[str]:
        """
        Extract geography type from natural language query.
        
        Args:
            query: Natural language query
            
        Returns:
            Census API geography type or None
        """
        query_lower = query.lower()
        
        # Check for exact matches first (longer patterns first to avoid partial matches)
        sorted_patterns = sorted(self.geography_types.items(), key=lambda x: len(x[0]), reverse=True)
        for pattern, geography_type in sorted_patterns:
            if pattern in query_lower:
                return geography_type
        
        # Check for variations and aliases (including common typos)
        if any(term in query_lower for term in ['state legislative district', 'state legislative discrict', 'legislative district', 'legislative discrict', 'legislative']):
            if 'upper' in query_lower:
                return 'state legislative district (upper chamber)'
            elif 'lower' in query_lower:
                return 'state legislative district (lower chamber)'
            else:
                return 'state legislative district (upper chamber)'  # Default to upper
        elif 'legislative' in query_lower and 'upper' in query_lower:
            return 'state legislative district (upper chamber)'
        elif 'legislative' in query_lower and 'lower' in query_lower:
            return 'state legislative district (lower chamber)'
        elif 'congressional' in query_lower or 'congress' in query_lower:
            return 'congressional district'
        elif 'metropolitan' in query_lower or 'msa' in query_lower:
            return 'metropolitan statistical area'
        elif 'census tract' in query_lower or 'tract' in query_lower:
            return 'census tract'
        elif 'county' in query_lower:
            return 'county'
        elif 'state' in query_lower and 'legislative' not in query_lower:
            return 'state'
        
        # Default to county if no specific geography found
        return 'county'
    
    def detect_group_variable(self, query: str) -> Optional[str]:
        """
        Detect if the query contains a Census group variable (e.g., B12006).
        
        Args:
            query: Natural language query
            
        Returns:
            Group code if found, None otherwise
        """
        # Pattern for group variables: B followed by 5 digits (no _XXX suffix)
        group_pattern = r'\b(B[0-9]{5}|C[0-9]{5})\b'
        match = re.search(group_pattern, query.upper())
        if match:
            return match.group(1)
        return None
    
    def fetch_group_variables(self, group_code: str, year: int = 2023, dataset: str = 'acs/acs5') -> List[str]:
        """
        Fetch all variables in a Census group from the API.
        
        Args:
            group_code: Group code (e.g., B12006)
            year: Census year
            dataset: Dataset path
            
        Returns:
            List of variable codes in the group
        """
        try:
            url = f"https://api.census.gov/data/{year}/{dataset}/groups/{group_code}.json"
            print(f"📊 Fetching group variables from: {url}")
            response = requests.get(url)
            
            if response.status_code == 200:
                data = response.json()
                variables = data.get('variables', {})
                
                # Filter to get only estimate variables (ending in E), exclude margin of error (M) and annotation (EA, MA)
                variable_codes = [
                    code for code in variables.keys() 
                    if code.endswith('E') and not code.endswith('EA')
                ]
                
                print(f"✅ Found {len(variable_codes)} variables in group {group_code}")
                print(f"   Sample variables: {variable_codes[:5]}")
                
                return sorted(variable_codes)
            else:
                print(f"⚠️  Group API returned status {response.status_code}")
                return []
        except Exception as e:
            print(f"⚠️  Error fetching group variables: {e}")
            return []
    
    def find_variables_for_query(self, query: str, query_analysis: QueryAnalysis) -> List[str]:
        """
        Dynamically find variables based on query content and FAISS search.
        Now includes group variable detection.
        
        Args:
            query: Natural language query
            query_analysis: Analysis of query intent
            
        Returns:
            List of variable codes
        """
        query_lower = query.lower()
        
        # FIRST: Check if query contains a group variable (e.g., B12006)
        group_code = self.detect_group_variable(query)
        if group_code:
            print(f"🎯 Detected group variable: {group_code}")
            group_variables = self.fetch_group_variables(group_code)
            if group_variables:
                print(f"📊 Using {len(group_variables)} variables from group {group_code}")
                return group_variables[:20]  # Limit to first 20 variables to avoid overwhelming the API
        
        # SECOND: Check if query contains specific variable codes (e.g., B12006_001E)
        specific_var_pattern = r'\b([BC][0-9]{5}_[0-9]{3}E)\b'
        specific_matches = re.findall(specific_var_pattern, query.upper())
        if specific_matches:
            print(f"🎯 Detected specific variables: {specific_matches}")
            return specific_matches
        
        # Determine search terms based on query content
        search_terms = []
        found_categories = []
        
        # Check for multiple categories in the query
        for category, terms in self.variable_categories.items():
            if any(term in query_lower for term in terms):
                search_terms.extend(terms)
                found_categories.append(category)
        
        # If no specific categories found, use the search focus from analysis
        if not search_terms:
            search_terms = [query_analysis.search_focus]
        
        # Try to find variables through FAISS search
        found_variables = []
        
        # Search for each category separately to ensure we get variables from all categories
        for category in found_categories:
            category_terms = self.variable_categories[category]
            category_variables = []
            
            for term in category_terms[:2]:  # Limit to 2 terms per category
                try:
                    # Search in multiple namespaces
                    for namespace in ['2023-acs-acs5', '2023-acs-acs1']:
                        try:
                            results = self.search.search(term, top_k=3, namespace=namespace)
                            for result in results:
                                if result['variable'] not in category_variables and result['variable'] not in found_variables:
                                    category_variables.append(result['variable'])
                            if category_variables:
                                break  # Found variables for this category
                        except Exception as e:
                            continue  # Try next namespace
                except Exception as e:
                    print(f"⚠️  Search failed for '{term}': {e}")
                    continue
            
            # Add category variables to found variables
            found_variables.extend(category_variables[:2])  # Limit to 2 variables per category
        
        # If no variables found through category search, try general search
        if not found_variables:
            for term in search_terms[:3]:  # Limit to 3 search terms
                try:
                    # Search in multiple namespaces
                    for namespace in ['2023-acs-acs5', '2023-acs-acs1']:
                        try:
                            results = self.search.search(term, top_k=5, namespace=namespace)
                            for result in results:
                                if result['variable'] not in found_variables:
                                    found_variables.append(result['variable'])
                            if found_variables:
                                break  # Found variables in this namespace
                        except Exception as e:
                            continue  # Try next namespace
                except Exception as e:
                    print(f"⚠️  Search failed for '{term}': {e}")
                    continue
        
        # If no variables found, use common defaults based on query content
        if not found_variables:
            if 'unemployment' in query_lower:
                found_variables = ['B23025_001E', 'B23025_005E']  # Total population, unemployed
            elif 'income' in query_lower and 'education' in query_lower:
                found_variables = ['B19013_001E', 'B15003_014E']  # Median household income, Bachelor's degree
            elif 'income' in query_lower:
                found_variables = ['B19013_001E']  # Median household income
            elif 'education' in query_lower:
                found_variables = ['B15003_014E']  # Bachelor's degree
            elif 'population' in query_lower:
                found_variables = ['B01003_001E']  # Total population
            elif 'housing' in query_lower:
                found_variables = ['B25003_001E', 'B25003_002E']  # Total housing units, owner occupied
            else:
                found_variables = ['B01003_001E']  # Default to total population
        
        return found_variables[:5]  # Limit to 5 variables
    
    def get_available_geographies(self, dataset_path: List[str]) -> List[str]:
        """
        Get available geography types for a dataset.
        
        Args:
            dataset_path: Dataset path (e.g., ['acs', 'acs5'])
            
        Returns:
            List of available geography types
        """
        try:
            dataset = '/'.join(dataset_path)
            geo_url = f"https://api.census.gov/data/2023/{dataset}/geography.json"
            response = requests.get(geo_url)
            if response.status_code == 200:
                geo_info = response.json()
                return [g['name'].lower() for g in geo_info.get('fips', [])]
            return []
        except Exception as e:
            print(f"⚠️  Error fetching available geographies: {e}")
            return []
    
    def map_geography_with_llm(self, query: str, available_geos: List[str]) -> Optional[str]:
        """
        Use LLM to map natural language geography terms to Census API geography names.
        
        Args:
            query: Natural language query
            available_geos: List of available geography types from Census API
            
        Returns:
            Best matching geography type or None
        """
        try:
            system_prompt = f"""You are a Census geography expert. Your job is to map natural language geography terms to official Census API geography names.

Available Census geographies:
{chr(10).join([f"• {geo}" for geo in available_geos])}

Rules:
1. "census tract" maps to "tract"
2. "congressional district" stays as "congressional district"
3. "state legislative district (upper chamber)" stays exact
4. "state legislative district (lower chamber)" stays exact
5. "metropolitan statistical area" can be "metropolitan statistical area/micropolitan statistical area"
6. "county" stays as "county"
7. "state" stays as "state"
8. "block group" stays as "block group"

Return ONLY the exact geography name from the available list, or "NONE" if no match."""
            
            user_prompt = f"Query: '{query}'\n\nWhat is the best matching Census geography type?"
            
            # Simple text completion for geography mapping
            prompt = f"{system_prompt}\n\n{user_prompt}"
            response = self.llm.generate_response(prompt)
            mapped_geo = response.strip().strip('"\'')
            
            if mapped_geo == "NONE" or mapped_geo not in available_geos:
                return None
                
            print(f"🤖 LLM mapped geography: {mapped_geo}")
            return mapped_geo
            
        except Exception as e:
            print(f"⚠️  LLM geography mapping failed: {e}")
            return None

    def find_valid_geography_type(self, query: str, state_fips: str, dataset_path: List[str]) -> Tuple[str, List[str]]:
        """
        Find a valid geography type for the query with geographic validation and intelligent fallback logic.
        
        Args:
            query: Natural language query
            state_fips: State FIPS code
            dataset_path: Dataset path
            
        Returns:
            Tuple of (valid_geography_type, fallback_attempts)
        """
        # Get available geographies for the dataset
        available_geos = self.get_available_geographies(dataset_path)
        print(f"✅ Available geographies: {available_geos[:10]}...")  # Show first 10
        
        # First try LLM-enhanced geography mapping
        llm_mapped_geo = self.map_geography_with_llm(query, available_geos)
        
        # Extract requested geography from query using traditional method
        requested_geo = self.extract_geography_type(query)
        print(f"🎯 Requested geography (traditional): {requested_geo}")
        
        # Use geographic validator to check availability and get intelligent fallbacks
        if requested_geo and state_fips:
            validation_result = geographic_validator.validate_geography_request(requested_geo, state_fips)
            
            if not validation_result["valid"]:
                print(f"⚠️  {validation_result['message']}")
                if validation_result["fallback"]:
                    print(f"🔄 Using fallback: {validation_result['fallback']}")
                    print(f"📝 Reason: {validation_result['fallback_reason']}")
                    requested_geo = validation_result["fallback"]
                else:
                    print(f"⚠️  No suitable fallback available")
        
        # Create a comprehensive fallback hierarchy
        fallback_hierarchy = []
        
        # Start with LLM suggestion if available
        if llm_mapped_geo:
            fallback_hierarchy.append(llm_mapped_geo)
        
        # Add validated/fallback geography
        if requested_geo and requested_geo not in fallback_hierarchy:
            fallback_hierarchy.append(requested_geo)
        
        # Comprehensive manual mappings for all geography types
        geography_mappings = {
            # Core administrative
            "united states": "us",
            "us": "us", 
            "nation": "us",
            "region": "region",
            "division": "division",
            "state": "state",
            "county": "county",
            
            # Legislative districts
            "congressional district": "congressional district",
            "state legislative district (upper chamber)": "state legislative district (upper chamber)",
            "state legislative district (lower chamber)": "state legislative district (lower chamber)",
            "senate district": "state legislative district (upper chamber)",
            "house district": "state legislative district (lower chamber)",
            
            # Census units
            "census tract": "tract",
            "tract": "tract",
            "block group": "block group",
            "county subdivision": "county subdivision",
            "subminor civil division": "subminor civil division",
            
            # Places and urban
            "place": "place",
            "city": "place",
            "town": "place",
            "consolidated city": "consolidated city",
            "urban area": "urban area",
            
            # Metropolitan areas
            "metropolitan statistical area": "metropolitan statistical area/micropolitan statistical area",
            "metropolitan area": "metropolitan statistical area/micropolitan statistical area",
            "metro area": "metropolitan statistical area/micropolitan statistical area",
            "msa": "metropolitan statistical area/micropolitan statistical area",
            "cbsa": "metropolitan statistical area/micropolitan statistical area",
            "combined statistical area": "combined statistical area",
            "csa": "combined statistical area",
            "metropolitan division": "metropolitan division",
            
            # School districts
            "school district": "school district (unified)",
            "elementary school district": "school district (elementary)",
            "secondary school district": "school district (secondary)",
            "unified school district": "school district (unified)",
            
            # Specialized
            "zip code": "zip code tabulation area",
            "zip code tabulation area": "zip code tabulation area",
            "zcta": "zip code tabulation area",
            "public use microdata area": "public use microdata area",
            "puma": "public use microdata area",
            
            # Tribal areas
            "tribal area": "american indian area/alaska native area/hawaiian home land",
            "reservation": "american indian area/alaska native area (reservation or statistical entity only)",
            "tribal census tract": "tribal census tract",
            "tribal block group": "tribal block group"
        }
        
        # Add mapped versions
        for original_geo in fallback_hierarchy.copy():
            if original_geo in geography_mappings:
                mapped = geography_mappings[original_geo]
                if mapped not in fallback_hierarchy:
                    fallback_hierarchy.append(mapped)
        
        # Add intelligent fallbacks based on the primary request
        primary_geo = fallback_hierarchy[0] if fallback_hierarchy else "county"
        
        # Sophisticated fallback logic based on query content
        if "state legislative district" in query.lower():
            for geo in ["state legislative district (upper chamber)", "state legislative district (lower chamber)", "congressional district", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "congressional" in query.lower() or "house district" in query.lower() or "senate district" in query.lower():
            for geo in ["congressional district", "state legislative district (upper chamber)", "state legislative district (lower chamber)", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "tract" in query.lower():
            for geo in ["tract", "block group", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "block group" in query.lower():
            for geo in ["block group", "tract", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "metropolitan" in query.lower() or "msa" in query.lower() or "metro" in query.lower():
            for geo in ["metropolitan statistical area/micropolitan statistical area", "combined statistical area", "metropolitan division", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "school district" in query.lower():
            for geo in ["school district (unified)", "school district (elementary)", "school district (secondary)", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "zip" in query.lower() or "zcta" in query.lower():
            for geo in ["zip code tabulation area", "tract", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "puma" in query.lower() or "microdata" in query.lower():
            for geo in ["public use microdata area", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "urban" in query.lower():
            for geo in ["urban area", "place", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "city" in query.lower() or "town" in query.lower() or "place" in query.lower():
            for geo in ["place", "county subdivision", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        elif "tribal" in query.lower() or "reservation" in query.lower():
            for geo in ["american indian area/alaska native area/hawaiian home land", "tribal census tract", "tribal block group", "county"]:
                if geo not in fallback_hierarchy:
                    fallback_hierarchy.append(geo)
        
        # Always add common fallbacks if not present
        common_fallbacks = ["county", "state", "us"]
        for fallback in common_fallbacks:
            if fallback not in fallback_hierarchy:
                fallback_hierarchy.append(fallback)
        
        print(f"📋 Geography fallback hierarchy: {fallback_hierarchy}")
        
        # First try the requested geography without validation if it's a common one
        common_geographies = ["congressional district", "state legislative district (upper chamber)", 
                             "state legislative district (lower chamber)", "county", "state", "tract"]
        
        if requested_geo in common_geographies:
            print(f"✅ Using common geography without validation: {requested_geo}")
            return requested_geo, [requested_geo]
        
        # Try each geography in the fallback hierarchy (limit to first 3 for speed)
        attempts = []
        for geo in fallback_hierarchy[:3]:  # Only try first 3 geographies for speed
            attempts.append(geo)
            
            # Check if geography is available in the dataset
            if geo not in available_geos:
                print(f"⚠️  Geography '{geo}' not available in dataset")
                continue
            
            # Special handling for state-level geography when querying all states
            if geo == "state" and len(state_fips) > 1:
                # Don't test individual states, just validate that state geography exists
                if "state" in available_geos:
                    print(f"✅ Found valid geography: {geo}")
                    return geo, attempts
            
            # Test if this geography is available for the state(s)
            try:
                import urllib.parse
                dataset = '/'.join(dataset_path)
                
                # URL encode the geography name to handle spaces
                encoded_geo = urllib.parse.quote(geo)
                
                # For single state queries, test with that state
                if len(state_fips) == 1:
                    # Special handling for geographies that don't support state filtering
                    if geo in ["metropolitan statistical area/micropolitan statistical area", "combined statistical area", "metropolitan division"]:
                        test_url = f"https://api.census.gov/data/2023/{dataset}?get=NAME&for={encoded_geo}:*"
                    else:
                        test_url = f"https://api.census.gov/data/2023/{dataset}?get=NAME&for={encoded_geo}:*&in=state:{state_fips[0]}"
                else:
                    # For multi-state queries, test with first state or use generic test
                    if geo == "state":
                        test_url = f"https://api.census.gov/data/2023/{dataset}?get=NAME&for={encoded_geo}:*"
                    elif geo in ["metropolitan statistical area/micropolitan statistical area", "combined statistical area", "metropolitan division"]:
                        test_url = f"https://api.census.gov/data/2023/{dataset}?get=NAME&for={encoded_geo}:*"
                    else:
                        test_url = f"https://api.census.gov/data/2023/{dataset}?get=NAME&for={encoded_geo}:*&in=state:{state_fips[0]}"
                
                response = requests.get(test_url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if len(data) > 1:  # Has data (more than just header)
                        print(f"✅ Found valid geography: {geo}")
                        return geo, attempts
                    else:
                        print(f"⚠️  Geography '{geo}' available but no data for state {state_fips}")
                elif response.status_code == 204:
                    # 204 No Content sometimes means valid but empty result, try anyway
                    print(f"⚠️  Geography '{geo}' returned 204 (No Content) for state {state_fips}, but might still work")
                    continue
                else:
                    print(f"⚠️  Geography '{geo}' not available for state {state_fips} (HTTP {response.status_code})")
                    
            except Exception as e:
                print(f"⚠️  Error testing geography '{geo}': {e}")
                continue
        
        # If all else fails, return county
        print(f"⚠️  All geographies failed, using county as fallback")
        return "county", attempts
    
    def process_query(self, query: str) -> Tuple[CensusAPIQuery, str]:
        """
        Process a natural language query and generate a Census API query.
        
        Args:
            query: Natural language query
            
        Returns:
            Tuple of (CensusAPIQuery, generated_url)
        """
        print(f"🔍 Processing query: {query}")
        
        # Step 1: Extract dataset information
        print("📊 Step 1: Extracting dataset information...")
        dataset_info = self.llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract dataset information from user queries. Use 2023 for recent data. Use ACS datasets (acs/acs5 or acs/acs1) for most demographic data. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=DatasetInfo
        )
        print(f"✅ Dataset: {dataset_info}")
        
        # Step 2: Extract geography information
        print("🗺️  Step 2: Resolving geography...")
        geography_info = self.llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Extract FIPS codes for states and counties. Washington DC FIPS is '11'. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=GeographyInfo
        )
        print(f"✅ Geography: {geography_info}")
        
        # Step 3: Analyze query intent
        print("🎯 Step 3: Analyzing query intent...")
        query_analysis = self.llm.structured_completion(
            messages=[
                {"role": "system", "content": "You are a Census data expert. Analyze if the user wants specific variables or category breakdown. Always respond with valid JSON."},
                {"role": "user", "content": query}
            ],
            response_model=QueryAnalysis
        )
        print(f"✅ Query analysis: {query_analysis}")
        
        # Step 4: Extract geography type
        print("📍 Step 4: Extracting geography type...")
        geography_type = self.extract_geography_type(query)
        print(f"✅ Geography type: {geography_type}")
        
        # Step 5: Find variables dynamically
        print("🔍 Step 5: Finding variables...")
        variables = self.find_variables_for_query(query, query_analysis)
        print(f"✅ Found variables: {variables}")
        
        # Step 6: Get state FIPS (use the list properly, not first character)
        state_fips = geography_info.state_fips if geography_info.state_fips else ["06"]  # Default to California
        print(f"🔍 Debug - Geography info state_fips: {geography_info.state_fips}")
        print(f"🔍 Debug - Final state_fips list: {state_fips}")
        
        # Step 7: Find valid geography type with fallback
        print("📍 Step 6: Finding valid geography type...")
        # Convert state_fips list to string for the function call
        state_fips_str = state_fips[0] if state_fips else "06"
        valid_geography_type, fallback_attempts = self.find_valid_geography_type(query, state_fips_str, dataset_info.dataset_path)
        
        if valid_geography_type != geography_type:
            print(f"🔄 Geography fallback: {geography_type} → {valid_geography_type}")
            print(f"📋 Attempted geographies: {fallback_attempts}")
        else:
            print(f"✅ Using requested geography: {valid_geography_type}")
        
        geography_type = valid_geography_type
        
        # Step 8: Generate Census API query
        print("🔗 Step 7: Generating Census API query...")
        
        # Handle special geography types
        if geography_type == "zip code tabulation area":
            # Handle ZIP code ranges
            zip_range = self._extract_zip_range_from_query(query)
            if zip_range:
                print(f"🗺️  Using ZIP code range: {zip_range}")
                geography = StandardGeography(
                    for_clause={geography_type: zip_range},
                    in_clause=None
                )
            else:
                # Default to all ZIP codes
                geography = StandardGeography(
                    for_clause={geography_type: "*"},
                    in_clause=None
                )
        elif geography_type == "state":
            # For state-level queries, don't use in_clause
            geography = StandardGeography(
                for_clause={geography_type: "*"},
                in_clause=None
            )
        elif geography_type in ["metropolitan statistical area/micropolitan statistical area", "combined statistical area", "metropolitan division"]:
            # For metropolitan areas, we need both metro area data AND county data for proper mapping
            state_abbr = self._get_state_abbreviation(state_fips[0]) if state_fips else None
            if state_abbr:
                print(f"🗺️  Filtering metropolitan areas for state: {state_abbr}")
                metro_areas = self._get_metropolitan_areas_for_state(state_abbr)
                if metro_areas:
                    print(f"🗺️  Found {len(metro_areas)} metropolitan areas for {state_abbr}")
                    
                    # For metropolitan areas, we need to get county-level data to properly map boundaries
                    # The metropolitan area data will be used for coloring, but we need county boundaries
                    geography = StandardGeography(
                        for_clause={"county": "*"},  # Get all counties in the state
                        in_clause={"state": state_fips[0]}  # Filter by state
                    )
                    
                    # Store the metropolitan area codes for later use in visualization
                    print(f"🔍 Will use county boundaries with metro area coloring for {len(metro_areas)} metro areas")
                else:
                    print(f"⚠️  No metropolitan areas found for {state_abbr}, using all areas")
                    geography = StandardGeography(
                        for_clause={geography_type: "*"},
                        in_clause=None
                    )
            else:
                print(f"🗺️  Using metropolitan area without state filter")
                geography = StandardGeography(
                    for_clause={geography_type: "*"},
                    in_clause=None
                )
        else:
            # For sub-state geographies, use state as in_clause
            if len(state_fips) == 1:
                print(f"🗺️  Using single state FIPS: {state_fips[0]}")
                geography = StandardGeography(
                    for_clause={geography_type: "*"},
                    in_clause={"state": state_fips[0]}
                )
            else:
                # For multiple states, we need to handle this differently
                # For now, use first state or make multiple calls
                print(f"🗺️  Using first state FIPS from multiple: {state_fips[0]}")
                geography = StandardGeography(
                    for_clause={geography_type: "*"},
                    in_clause={"state": state_fips[0]}
                )
        
        
        api_query = CensusAPIQuery(
            vintage=dataset_info.vintage,
            dataset=dataset_info.dataset_path,
            get_variables=["NAME"] + variables,
            geography=geography
        )
        
        generated_url = api_query.build_url()
        print(f"✅ Generated URL: {generated_url}")
        
        return api_query, generated_url
    
    def _extract_zip_range_from_query(self, query: str) -> Optional[str]:
        """Extract ZIP code range from query."""
        # Check for common city names first
        common_ranges = self.geography_reference.get_common_zip_ranges()
        for city, zip_range in common_ranges.items():
            if city.lower() in query.lower():
                return zip_range
        
        # Look for ZIP code patterns like "20001-20799" or "90210"
        import re
        zip_pattern = r'(\d{5})(?:-(\d{5}))?'
        matches = re.findall(zip_pattern, query)
        
        if matches:
            start_zip = matches[0][0]
            end_zip = matches[0][1] if matches[0][1] else start_zip
            return f"{start_zip}-{end_zip}"
        
        return None
    
    def _get_state_abbreviation(self, state_fips: str) -> Optional[str]:
        """Convert state FIPS code to state abbreviation."""
        state_fips_to_abbr = {
            "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT", "10": "DE",
            "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL", "18": "IN", "19": "IA",
            "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD", "25": "MA", "26": "MI", "27": "MN",
            "28": "MS", "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH", "34": "NJ", "35": "NM",
            "36": "NY", "37": "NC", "38": "ND", "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI",
            "45": "SC", "46": "SD", "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA",
            "54": "WV", "55": "WI", "56": "WY"
        }
        return state_fips_to_abbr.get(state_fips)
    
    def _get_metropolitan_areas_for_state(self, state_abbr: str) -> List[str]:
        """Get metropolitan area codes for a specific state from the reference file."""
        try:
            # Get all metropolitan and micropolitan areas for the state
            metro_areas = self.geography_reference.get_all_metro_areas_by_state(state_abbr)
            # Extract the codes from the metropolitan areas
            codes = []
            for area in metro_areas:
                if "code" in area:
                    codes.append(area["code"])
            print(f"🗺️  Found {len(codes)} metro areas for {state_abbr}: {codes[:5]}...")  # Show first 5 codes
            return codes
        except Exception as e:
            print(f"⚠️  Error getting metropolitan areas for {state_abbr}: {e}")
            return []
    
    def test_api_call(self, url: str) -> Dict[str, Any]:
        """
        Test the generated API call and return results.
        
        Args:
            url: Generated Census API URL
            
        Returns:
            Dictionary with test results
        """
        try:
            # Add timeout for faster failure
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                
                # Limit data size for performance (max 1000 records for visualization)
                if len(data) > 1001:  # 1000 + header
                    print(f"⚠️  Large dataset ({len(data)-1} records), limiting to first 1000 for performance")
                    data = [data[0]] + data[1:1001]  # Keep header + first 1000 rows
                
                return {
                    "success": True,
                    "data": data,
                    "record_count": len(data) - 1,  # Subtract header row
                    "sample_data": data[1] if len(data) > 1 else None,
                    "url": url
                }
            else:
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}",
                    "response": response.text[:200],
                    "url": url
                }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timeout (>30s)",
                "url": url
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "url": url
            }


def test_generalized_processor():
    """Test the generalized processor with various queries."""
    processor = GeneralizedCensusProcessor()
    
    test_queries = [
        "Give me unemployment data for state legislative districts in California",
        "Show me population by race for congressional districts in Texas",
        "What's the median income for counties in New York",
        "Give me housing data for census tracts in Washington DC",
        "Show me education data for metropolitan areas in Florida"
    ]
    
    print("🚀 Testing Generalized Census Processor")
    print("=" * 60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Test {i}: {query}")
        print("-" * 60)
        
        try:
            api_query, url = processor.process_query(query)
            result = processor.test_api_call(url)
            
            if result["success"]:
                print(f"✅ SUCCESS: {result['record_count']} records found")
                if result["sample_data"]:
                    print(f"✅ Sample: {result['sample_data']}")
            else:
                print(f"❌ FAILED: {result['error']}")
                
        except Exception as e:
            print(f"❌ ERROR: {e}")


if __name__ == "__main__":
    test_generalized_processor() 