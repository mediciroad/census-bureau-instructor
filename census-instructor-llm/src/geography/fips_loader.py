"""
FIPS data loader for geography resolution.
Loads state and county FIPS codes from Census Bureau files.
"""

import os
from typing import Dict, List, Optional
from .models import FIPSData


class FIPSLoader:
    """Loads and manages FIPS code data."""
    
    def __init__(self, fips_dir: str = "fips"):
        """
        Initialize the FIPS loader.
        
        Args:
            fips_dir: Directory containing FIPS data files
        """
        self.fips_dir = fips_dir
        self.states: Dict[str, FIPSData] = {}
        self.counties: Dict[str, FIPSData] = {}
        self.state_by_name: Dict[str, FIPSData] = {}
        self.state_by_abbr: Dict[str, FIPSData] = {}
        self.county_by_name: Dict[str, List[FIPSData]] = {}
        
        self._load_states()
        self._load_counties()
    
    def _load_states(self) -> None:
        """Load state FIPS data from national_state2020.txt."""
        state_file = os.path.join(self.fips_dir, "national_state2020.txt")
        
        if not os.path.exists(state_file):
            raise FileNotFoundError(f"State FIPS file not found: {state_file}")
        
        with open(state_file, 'r', encoding='utf-8') as f:
            # Skip header
            next(f)
            
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split('|')
                if len(parts) >= 4:
                    state_abbr = parts[0]
                    state_fips = parts[1]
                    state_name = parts[3]
                    
                    fips_data = FIPSData(
                        state_fips=state_fips,
                        state_name=state_name,
                        state_abbr=state_abbr
                    )
                    
                    self.states[state_fips] = fips_data
                    self.state_by_name[state_name.lower()] = fips_data
                    self.state_by_abbr[state_abbr.lower()] = fips_data
    
    def _load_counties(self) -> None:
        """Load county FIPS data from national_county2020.txt."""
        county_file = os.path.join(self.fips_dir, "national_county2020.txt")
        
        if not os.path.exists(county_file):
            raise FileNotFoundError(f"County FIPS file not found: {county_file}")
        
        with open(county_file, 'r', encoding='utf-8') as f:
            # Skip header
            next(f)
            
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split('|')
                if len(parts) >= 5:
                    state_abbr = parts[0]
                    state_fips = parts[1]
                    county_fips = parts[2]
                    county_name = parts[4]
                    
                    # Get state data
                    state_data = self.states.get(state_fips)
                    if not state_data:
                        continue
                    
                    full_fips = f"{state_fips}{county_fips}"
                    
                    fips_data = FIPSData(
                        state_fips=state_fips,
                        state_name=state_data.state_name,
                        state_abbr=state_abbr,
                        county_fips=county_fips,
                        county_name=county_name,
                        full_fips=full_fips
                    )
                    
                    self.counties[full_fips] = fips_data
                    
                    # Index by county name (with state context)
                    county_key = f"{county_name.lower()}, {state_abbr.lower()}"
                    if county_key not in self.county_by_name:
                        self.county_by_name[county_key] = []
                    self.county_by_name[county_key].append(fips_data)
    
    def get_state_by_fips(self, state_fips: str) -> Optional[FIPSData]:
        """Get state data by FIPS code."""
        return self.states.get(state_fips)
    
    def get_state_by_name(self, state_name: str) -> Optional[FIPSData]:
        """Get state data by name (case-insensitive)."""
        return self.state_by_name.get(state_name.lower())
    
    def get_state_by_abbr(self, state_abbr: str) -> Optional[FIPSData]:
        """Get state data by abbreviation (case-insensitive)."""
        return self.state_by_abbr.get(state_abbr.lower())
    
    def get_county_by_fips(self, full_fips: str) -> Optional[FIPSData]:
        """Get county data by full FIPS code."""
        return self.counties.get(full_fips)
    
    def get_county_by_name(self, county_name: str, state_abbr: str) -> List[FIPSData]:
        """Get county data by name and state."""
        # Try exact match first
        key = f"{county_name.lower()}, {state_abbr.lower()}"
        results = self.county_by_name.get(key, [])
        
        if results:
            return results
        
        # Try with "County" suffix
        county_with_suffix = f"{county_name} County"
        key_with_suffix = f"{county_with_suffix.lower()}, {state_abbr.lower()}"
        results = self.county_by_name.get(key_with_suffix, [])
        
        if results:
            return results
        
        # Try without "County" suffix if it was provided
        if county_name.lower().endswith(" county"):
            county_without_suffix = county_name[:-7]  # Remove " county"
            key_without_suffix = f"{county_without_suffix.lower()}, {state_abbr.lower()}"
            results = self.county_by_name.get(key_without_suffix, [])
            
            if results:
                return results
        
        return []
    
    def search_states(self, query: str) -> List[FIPSData]:
        """Search states by name or abbreviation."""
        query_lower = query.lower()
        results = []
        
        for state in self.states.values():
            if (query_lower in state.state_name.lower() or 
                query_lower in state.state_abbr.lower()):
                results.append(state)
        
        return results
    
    def search_counties(self, query: str, state_abbr: Optional[str] = None) -> List[FIPSData]:
        """Search counties by name with fuzzy matching."""
        query_lower = query.lower()
        results = []
        
        # Remove "County" suffix from query if present
        if query_lower.endswith(" county"):
            query_lower = query_lower[:-7]
        
        for county in self.counties.values():
            county_name_lower = county.county_name.lower()
            
            # Remove "County" suffix for comparison
            county_name_clean = county_name_lower.replace(" county", "")
            
            # Check if query matches county name (with or without "County")
            if (query_lower in county_name_lower or 
                query_lower in county_name_clean or
                county_name_clean in query_lower):
                
                if state_abbr is None or county.state_abbr.lower() == state_abbr.lower():
                    results.append(county)
        
        return results 