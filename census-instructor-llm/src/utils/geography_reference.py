"""
Geography Reference Utility
Manages reference data for geographic areas and provides lookup functions.
"""

import json
import pandas as pd
from typing import Dict, List, Optional, Tuple
import os

class GeographyReference:
    """Manages reference data for geographic areas."""
    
    def __init__(self):
        self.micropolitan_areas_file = "micropolitan_areas.txt"
        self.zip_code_areas_file = "zip_code_areas.txt"
        self.geography_hierarchy = {
            "national": [
                "metropolitan statistical area/micropolitan statistical area",
                "combined statistical area", 
                "metropolitan division",
                "urban area",
                "zip code tabulation area",
                "public use microdata area"
            ],
            "state_required": [
                "county",
                "tract", 
                "place",
                "congressional district",
                "state legislative district (upper chamber)",
                "state legislative district (lower chamber)",
                "school district (unified)",
                "school district (elementary)", 
                "school district (secondary)",
                "block group"
            ]
        }
        
        # Common ZIP code ranges for major cities
        self.common_zip_ranges = {
            "Washington DC": "20001-20799",
            "New York City": "10001-10282",
            "Los Angeles": "90001-91614",
            "Chicago": "60601-60699",
            "Miami": "33101-33299",
            "Houston": "77001-77299",
            "Phoenix": "85001-85399",
            "Philadelphia": "19101-19255",
            "San Antonio": "78201-78299",
            "San Diego": "92101-92199"
        }
    
    def load_micropolitan_areas(self) -> List[Dict]:
        """Load micropolitan areas from file."""
        areas = []
        if os.path.exists(self.micropolitan_areas_file):
            with open(self.micropolitan_areas_file, 'r') as f:
                for line in f:
                    if line.strip():
                        # Parse JSON-like format: ["Name","Population","Code"]
                        line = line.strip().rstrip(',')  # Remove trailing comma
                        if line.startswith('[') and line.endswith(']'):
                            # Remove outer brackets and split by ","
                            content = line[1:-1]
                            parts = content.split('","')
                            if len(parts) >= 3:
                                name = parts[0].strip('"')
                                population = parts[1]
                                code = parts[2].strip('"')
                                areas.append({
                                    "name": name,
                                    "population": population,
                                    "code": code
                                })
        return areas
    
    def load_zip_code_areas(self) -> List[Dict]:
        """Load ZIP code areas from file."""
        areas = []
        if os.path.exists(self.zip_code_areas_file):
            with open(self.zip_code_areas_file, 'r') as f:
                for line in f:
                    if line.strip() and not line.startswith('['):
                        # Parse CSV-like format
                        parts = line.strip().strip('[]').split('","')
                        if len(parts) >= 3:
                            name = parts[0].strip('"')
                            population = parts[1]
                            zip_code = parts[2].strip('"')
                            areas.append({
                                "name": name,
                                "population": population,
                                "zip_code": zip_code
                            })
        return areas
    
    def get_micropolitan_areas_by_state(self, state_abbr: str) -> List[Dict]:
        """Get micropolitan areas for a specific state."""
        areas = self.load_micropolitan_areas()
        return [area for area in areas if f", {state_abbr} " in area["name"]]
    
    def get_metropolitan_areas_by_state(self, state_abbr: str) -> List[Dict]:
        """Get metropolitan areas for a specific state."""
        areas = self.load_micropolitan_areas()
        # Filter for metropolitan areas (not micropolitan) in the specified state
        return [area for area in areas if f", {state_abbr} " in area["name"] and "Metro Area" in area["name"]]
    
    def get_all_metro_areas_by_state(self, state_abbr: str) -> List[Dict]:
        """Get all metropolitan and micropolitan areas for a specific state."""
        areas = self.load_micropolitan_areas()
        return [area for area in areas if f", {state_abbr} " in area["name"]]
    
    def get_zip_codes_by_range(self, start_zip: str, end_zip: str) -> List[Dict]:
        """Get ZIP codes within a range."""
        areas = self.load_zip_code_areas()
        start_num = int(start_zip)
        end_num = int(end_zip)
        return [area for area in areas if start_num <= int(area["zip_code"]) <= end_num]
    
    def get_common_zip_ranges(self) -> Dict[str, str]:
        """Get common ZIP code ranges for major cities."""
        return self.common_zip_ranges
    
    def is_national_geography(self, geography_type: str) -> bool:
        """Check if geography type requires state filtering."""
        return geography_type in self.geography_hierarchy["national"]
    
    def is_state_required_geography(self, geography_type: str) -> bool:
        """Check if geography type requires state filtering."""
        return geography_type in self.geography_hierarchy["state_required"]
    
    def get_available_geography_types(self) -> List[str]:
        """Get all available geography types."""
        return self.geography_hierarchy["national"] + self.geography_hierarchy["state_required"]
    
    def get_national_geography_types(self) -> List[str]:
        """Get geography types that don't require state filtering."""
        return self.geography_hierarchy["national"]
    
    def get_state_required_geography_types(self) -> List[str]:
        """Get geography types that require state filtering."""
        return self.geography_hierarchy["state_required"]
    
    def get_zip_range_for_city(self, city_name: str) -> Optional[str]:
        """Get ZIP code range for a specific city."""
        return self.common_zip_ranges.get(city_name)
    
    def format_geography_name(self, geography_type: str) -> str:
        """Format geography type for display."""
        if geography_type == "metropolitan statistical area/micropolitan statistical area":
            return "Metropolitan/Micropolitan Area"
        elif geography_type == "zip code tabulation area":
            return "ZIP Code Area"
        elif geography_type == "state legislative district (upper chamber)":
            return "State Legislative District (Upper)"
        elif geography_type == "state legislative district (lower chamber)":
            return "State Legislative District (Lower)"
        else:
            return geography_type.replace("_", " ").title() 