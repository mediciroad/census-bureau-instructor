"""
Geographic Validation System
Centralized validation for geographic availability by state and intelligent fallback management.
"""

from typing import Dict, List, Optional, Tuple, Set
from enum import Enum

class GeographyType(Enum):
    """Enumeration of Census geography types."""
    STATE = "state"
    COUNTY = "county"
    CONGRESSIONAL_DISTRICT = "congressional district"
    STATE_LEGISLATIVE_UPPER = "state legislative district (upper chamber)"
    STATE_LEGISLATIVE_LOWER = "state legislative district (lower chamber)"
    CENSUS_TRACT = "tract"
    BLOCK_GROUP = "block group"
    PLACE = "place"
    ZIP_CODE = "zip code tabulation area"
    METROPOLITAN_AREA = "metropolitan statistical area/micropolitan statistical area"
    COMBINED_STATISTICAL_AREA = "combined statistical area"
    METROPOLITAN_DIVISION = "metropolitan division"
    SCHOOL_DISTRICT_UNIFIED = "school district (unified)"
    SCHOOL_DISTRICT_ELEMENTARY = "school district (elementary)"
    SCHOOL_DISTRICT_SECONDARY = "school district (secondary)"

class GeographicValidator:
    """Validates geographic availability by state and provides intelligent fallbacks."""
    
    def __init__(self):
        """Initialize the geographic validator."""
        self.state_geography_availability = self._load_state_geography_availability()
        self.geography_fallbacks = self._load_geography_fallbacks()
    
    def _load_state_geography_availability(self) -> Dict[str, Set[str]]:
        """Load state-specific geographic availability."""
        return {
            # Alabama
            "01": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Alaska
            "02": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Arizona
            "04": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Arkansas
            "05": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # California
            "06": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Colorado
            "08": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Connecticut
            "09": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Delaware
            "10": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Washington DC - Special case: federal district, but has wards (equivalent to state legislative districts)
            "11": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,  # DC has 8 wards
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
                # Note: DC has wards that function as state legislative districts
            },
            
            # Florida
            "12": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Georgia
            "13": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Hawaii
            "15": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Idaho
            "16": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Illinois
            "17": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Indiana
            "18": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Iowa
            "19": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Kansas
            "20": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Kentucky
            "21": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Louisiana
            "22": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Maine
            "23": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Maryland
            "24": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Massachusetts
            "25": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Michigan
            "26": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Minnesota
            "27": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Mississippi
            "28": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Missouri
            "29": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Montana
            "30": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Nebraska
            "31": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Nevada
            "32": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # New Hampshire
            "33": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # New Jersey
            "34": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # New Mexico
            "35": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # New York
            "36": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # North Carolina
            "37": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # North Dakota
            "38": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Ohio
            "39": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Oklahoma
            "40": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Oregon
            "41": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Pennsylvania
            "42": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Rhode Island
            "44": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # South Carolina
            "45": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # South Dakota
            "46": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Tennessee
            "47": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Texas
            "48": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Utah
            "49": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Vermont
            "50": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Virginia
            "51": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Washington
            "53": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # West Virginia
            "54": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Wisconsin
            "55": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            },
            
            # Wyoming
            "56": {
                GeographyType.STATE, GeographyType.COUNTY, GeographyType.CONGRESSIONAL_DISTRICT,
                GeographyType.STATE_LEGISLATIVE_UPPER, GeographyType.STATE_LEGISLATIVE_LOWER,
                GeographyType.CENSUS_TRACT, GeographyType.BLOCK_GROUP, GeographyType.PLACE,
                GeographyType.ZIP_CODE, GeographyType.METROPOLITAN_AREA,
                GeographyType.SCHOOL_DISTRICT_UNIFIED, GeographyType.SCHOOL_DISTRICT_ELEMENTARY,
                GeographyType.SCHOOL_DISTRICT_SECONDARY
            }
        }
    
    def _load_geography_fallbacks(self) -> Dict[str, List[str]]:
        """Load intelligent fallback hierarchies for geographic types."""
        return {
            GeographyType.STATE_LEGISLATIVE_UPPER.value: [
                GeographyType.STATE_LEGISLATIVE_LOWER.value,
                GeographyType.CONGRESSIONAL_DISTRICT.value,
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.STATE_LEGISLATIVE_LOWER.value: [
                GeographyType.STATE_LEGISLATIVE_UPPER.value,
                GeographyType.CONGRESSIONAL_DISTRICT.value,
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.CONGRESSIONAL_DISTRICT.value: [
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.CENSUS_TRACT.value: [
                GeographyType.BLOCK_GROUP.value,
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.BLOCK_GROUP.value: [
                GeographyType.CENSUS_TRACT.value,
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.METROPOLITAN_AREA.value: [
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.PLACE.value: [
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ],
            GeographyType.ZIP_CODE.value: [
                GeographyType.CENSUS_TRACT.value,
                GeographyType.COUNTY.value,
                GeographyType.STATE.value
            ]
        }
    
    def is_geography_available(self, geography_type: str, state_fips: str) -> bool:
        """Check if a geography type is available for a specific state."""
        if state_fips not in self.state_geography_availability:
            return False
        
        available_geographies = self.state_geography_availability[state_fips]
        
        # Convert string to enum if needed
        if isinstance(geography_type, str):
            try:
                geography_enum = GeographyType(geography_type)
                return geography_enum in available_geographies
            except ValueError:
                # If it's not a recognized enum, check if it's in the available set
                return geography_type in {geo.value for geo in available_geographies}
        
        return geography_type in available_geographies
    
    def get_available_geographies(self, state_fips: str) -> Set[str]:
        """Get all available geography types for a specific state."""
        if state_fips not in self.state_geography_availability:
            return set()
        
        available = self.state_geography_availability[state_fips]
        return {geo.value for geo in available}
    
    def get_intelligent_fallback(self, requested_geography: str, state_fips: str) -> Tuple[str, str]:
        """
        Get intelligent fallback for requested geography.
        
        Returns:
            Tuple of (fallback_geography, reason)
        """
        if self.is_geography_available(requested_geography, state_fips):
            return requested_geography, "Available"
        
        # Check if we have fallbacks defined
        if requested_geography in self.geography_fallbacks:
            fallback_hierarchy = self.geography_fallbacks[requested_geography]
            
            for fallback in fallback_hierarchy:
                if self.is_geography_available(fallback, state_fips):
                    reason = self._get_fallback_reason(requested_geography, fallback, state_fips)
                    return fallback, reason
            
            # If no fallbacks work, return state level
            if self.is_geography_available(GeographyType.STATE.value, state_fips):
                return GeographyType.STATE.value, f"No suitable fallbacks available for {requested_geography} in state {state_fips}"
        
        # Ultimate fallback to state
        return GeographyType.STATE.value, f"Geography {requested_geography} not available for state {state_fips}"
    
    def _get_fallback_reason(self, requested: str, fallback: str, state_fips: str) -> str:
        """Get human-readable reason for fallback."""
        return f"Requested geography '{requested}' not available for state {state_fips}. Using {fallback} as fallback."
    
    def validate_geography_request(self, geography_type: str, state_fips: str) -> Dict[str, any]:
        """
        Validate a geography request and provide recommendations.
        
        Returns:
            Dictionary with validation results and recommendations
        """
        is_available = self.is_geography_available(geography_type, state_fips)
        
        if is_available:
            return {
                "valid": True,
                "geography_type": geography_type,
                "state_fips": state_fips,
                "message": f"Geography '{geography_type}' is available for state {state_fips}",
                "fallback": None,
                "fallback_reason": None
            }
        
        # Get intelligent fallback
        fallback_geography, fallback_reason = self.get_intelligent_fallback(geography_type, state_fips)
        
        return {
            "valid": False,
            "geography_type": geography_type,
            "state_fips": state_fips,
            "message": f"Geography '{geography_type}' is not available for state {state_fips}",
            "fallback": fallback_geography,
            "fallback_reason": fallback_reason,
            "available_alternatives": list(self.get_available_geographies(state_fips))
        }

# Global instance for easy access
geographic_validator = GeographicValidator()
