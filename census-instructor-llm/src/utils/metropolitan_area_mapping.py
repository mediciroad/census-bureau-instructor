"""
Metropolitan Area County Mapping Utility
Provides mapping between metropolitan areas and their constituent counties for accurate choropleth visualization.
"""

from typing import Dict, List, Set, Optional
import json
import os

class MetropolitanAreaMapper:
    """Maps metropolitan areas to their constituent counties for visualization."""
    
    def __init__(self):
        """Initialize the metropolitan area mapper."""
        self.metro_to_counties = self._load_metro_mappings()
        self.county_to_metro = self._create_reverse_mapping()
    
    def _load_metro_mappings(self) -> Dict[str, List[str]]:
        """Load metropolitan area to county mappings."""
        # Florida Metropolitan Areas with their county FIPS codes
        # Format: Metro Code -> List of County FIPS codes
        florida_metros = {
            # Miami-Fort Lauderdale-West Palm Beach, FL Metropolitan Statistical Area
            "11580": ["12086", "12099", "12125"],  # Miami-Dade, Palm Beach, Broward
            
            # Cape Coral-Fort Myers, FL Metropolitan Statistical Area
            "15980": ["12057", "12105"],  # Charlotte, Lee
            
            # Crestview-Fort Walton Beach-Destin, FL Metropolitan Statistical Area
            "17500": ["12081", "12091"],  # Okaloosa, Walton
            
            # Deltona-Daytona Beach-Ormond Beach, FL Metropolitan Statistical Area
            "19660": ["12035", "12127"],  # Flagler, Volusia
            
            # Gainesville, FL Metropolitan Statistical Area
            "23540": ["12001"],  # Alachua
            
            # Homosassa Springs, FL Metropolitan Statistical Area
            "26140": ["12017"],  # Citrus
            
            # Jacksonville, FL Metropolitan Statistical Area
            "27260": ["12019", "12031", "12089", "12107", "12109"],  # Clay, Duval, Nassau, Putnam, St. Johns
            
            # Lakeland-Winter Haven, FL Metropolitan Statistical Area
            "29460": ["12005", "12105"],  # Polk, Lee (partial)
            
            # Naples-Immokalee-Marco Island, FL Metropolitan Statistical Area
            "34940": ["12021"],  # Collier
            
            # North Port-Sarasota-Bradenton, FL Metropolitan Statistical Area
            "35840": ["12081", "12115"],  # Manatee, Sarasota
            
            # Ocala, FL Metropolitan Statistical Area
            "36100": ["12083"],  # Marion
            
            # Orlando-Kissimmee-Sanford, FL Metropolitan Statistical Area
            "36740": ["12009", "12069", "12095", "12097", "12117"],  # Brevard, Lake, Orange, Osceola, Seminole
            
            # Palm Bay-Melbourne-Titusville, FL Metropolitan Statistical Area
            "37340": ["12009"],  # Brevard
            
            # Panama City, FL Metropolitan Statistical Area
            "37460": ["12005", "12013"],  # Bay, Calhoun
            
            # Pensacola-Ferry Pass-Brent, FL Metropolitan Statistical Area
            "37860": ["12033", "12091"],  # Escambia, Santa Rosa
            
            # Port St. Lucie, FL Metropolitan Statistical Area
            "38940": ["12085", "12111"],  # Martin, St. Lucie
            
            # Punta Gorda, FL Metropolitan Statistical Area
            "39460": ["12015"],  # Charlotte
            
            # Sebastian-Vero Beach, FL Metropolitan Statistical Area
            "42680": ["12061"],  # Indian River
            
            # Sebring, FL Metropolitan Statistical Area
            "42700": ["12055"],  # Highlands
            
            # Tallahassee, FL Metropolitan Statistical Area
            "45220": ["12037", "12073"],  # Gadsden, Leon
            
            # Tampa-St. Petersburg-Clearwater, FL Metropolitan Statistical Area
            "45300": ["12057", "12103", "12119"],  # Hillsborough, Pasco, Pinellas
            
            # The Villages, FL Metropolitan Statistical Area
            "45540": ["12019", "12069"],  # Lake, Sumter
            
            # Vero Beach, FL Metropolitan Statistical Area
            "45620": ["12061"],  # Indian River
            
            # West Palm Beach-Boca Raton-Delray Beach, FL Metropolitan Statistical Area
            "48424": ["12099"],  # Palm Beach
            
            # Winter Haven, FL Metropolitan Statistical Area
            "48680": ["12005"]   # Polk
        }
        
        return florida_metros
    
    def _create_reverse_mapping(self) -> Dict[str, str]:
        """Create reverse mapping from county to metropolitan area."""
        reverse_map = {}
        for metro_code, counties in self.metro_to_counties.items():
            for county in counties:
                reverse_map[county] = metro_code
        return reverse_map
    
    def get_counties_for_metro(self, metro_code: str) -> List[str]:
        """Get list of county FIPS codes for a metropolitan area."""
        return self.metro_to_counties.get(metro_code, [])
    
    def get_metro_for_county(self, county_fips: str) -> Optional[str]:
        """Get metropolitan area code for a county."""
        return self.county_to_metro.get(county_fips)
    
    def get_all_metro_codes(self) -> List[str]:
        """Get all available metropolitan area codes."""
        return list(self.metro_to_counties.keys())
    
    def get_all_county_codes(self) -> List[str]:
        """Get all county codes that belong to metropolitan areas."""
        return list(self.county_to_metro.keys())
    
    def is_metro_county(self, county_fips: str) -> bool:
        """Check if a county belongs to a metropolitan area."""
        return county_fips in self.county_to_metro
    
    def get_metro_summary(self) -> Dict[str, int]:
        """Get summary of metropolitan areas with county counts."""
        return {metro: len(counties) for metro, counties in self.metro_to_counties.items()}
    
    def filter_counties_by_metros(self, county_fips_list: List[str], metro_codes: List[str]) -> List[str]:
        """Filter county list to only include counties in specified metropolitan areas."""
        target_counties = set()
        for metro_code in metro_codes:
            target_counties.update(self.get_counties_for_metro(metro_code))
        
        return [county for county in county_fips_list if county in target_counties]
    
    def get_metro_boundaries_for_state(self, state_fips: str, metro_codes: List[str]) -> Dict[str, List[str]]:
        """Get metropolitan area boundaries for a specific state."""
        if state_fips != "12":  # Currently only Florida is supported
            return {}
        
        boundaries = {}
        for metro_code in metro_codes:
            if metro_code in self.metro_to_counties:
                boundaries[metro_code] = self.metro_to_counties[metro_code]
        
        return boundaries

# Global instance for easy access
metro_mapper = MetropolitanAreaMapper()

