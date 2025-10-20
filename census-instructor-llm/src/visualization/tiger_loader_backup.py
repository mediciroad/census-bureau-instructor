"""
TIGER/Line GeoJSON data loader for geographic visualizations.
"""

import requests
import json
from typing import Dict, Any, Optional, List
import pandas as pd

class TigerLineLoader:
    """Loads TIGER/Line GeoJSON data for Census geographic boundaries."""
    
    def __init__(self):
        """Initialize the TIGER/Line loader."""
        
        # Census TIGER/Line Web Service URLs
        self.tiger_base_url = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb"
        
        # Available geography layers
        self.geography_layers = {
            # States
            'state': {
                'service': 'State_County',
                'layer': '84',  # States layer
                'name_field': 'NAME',
                'id_field': 'STATE'
            },
            
            # Counties
            'county': {
                'service': 'State_County', 
                'layer': '86',  # Counties layer
                'name_field': 'NAME',
                'id_field': 'COUNTY'
            },
            
            # Congressional Districts
            'congressional district': {
                'service': 'Legislative',
                'layer': '14',  # Congressional Districts
                'name_field': 'NAMELSAD',
                'id_field': 'CD118FP'
            },
            
            # State Legislative Districts (Upper Chamber)
            'state legislative district (upper chamber)': {
                'service': 'Legislative',
                'layer': '16',  # State Legislative Districts (Upper)
                'name_field': 'NAMELSAD', 
                'id_field': 'SLDUST'
            },
            
            # State Legislative Districts (Lower Chamber)
            'state legislative district (lower chamber)': {
                'service': 'Legislative',
                'layer': '18',  # State Legislative Districts (Lower)
                'name_field': 'NAMELSAD',
                'id_field': 'SLDLST'
            },
            
            # Census Tracts
            'tract': {
                'service': 'Census_Tracts',
                'layer': '8',  # Census Tracts
                'name_field': 'NAMELSAD',
                'id_field': 'TRACT'
            },
            
            # Block Groups  
            'block group': {
                'service': 'Block_Groups',
                'layer': '10',  # Block Groups
                'name_field': 'NAMELSAD',
                'id_field': 'BLKGRP'
            },
            
            # Places
            'place': {
                'service': 'Places',
                'layer': '12',  # Places
                'name_field': 'NAME',
                'id_field': 'PLACE'
            },
            
            # ZIP Code Tabulation Areas
            'zip code tabulation area': {
                'service': 'ZCTA',
                'layer': '2',  # ZIP Code Tabulation Areas
                'name_field': 'ZCTA5CE',
                'id_field': 'ZCTA5CE'
            },
            
            # School Districts
            'school district (unified)': {
                'service': 'School_Districts',
                'layer': '4',  # Unified School Districts
                'name_field': 'NAME',
                'id_field': 'UNSDLEA'
            },
            
            'school district (elementary)': {
                'service': 'School_Districts', 
                'layer': '0',  # Elementary School Districts
                'name_field': 'NAME',
                'id_field': 'ELSDLEA'
            },
            
            'school district (secondary)': {
                'service': 'School_Districts',
                'layer': '2',  # Secondary School Districts  
                'name_field': 'NAME',
                'id_field': 'SCSDLEA'
            }
        }
        
        # Alternative GeoJSON sources for complex geographies
        self.geojson_sources = {
            'us': 'https://raw.githubusercontent.com/holtzy/D3-graph-gallery/master/DATA/world.geojson',
            'county': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            'metropolitan statistical area/micropolitan statistical area': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json'
        }
    
    def get_geojson_url(self, geography_type: str, state_fips: Optional[str] = None) -> Optional[str]:
        """
        Generate TIGER/Line GeoJSON URL for the specified geography.
        
        Args:
            geography_type: Census geography type
            state_fips: State FIPS code for filtering (optional)
            
        Returns:
            GeoJSON URL or None if not available
        """
        # Check alternative sources first
        if geography_type in self.geojson_sources:
            return self.geojson_sources[geography_type]
        
        # Check TIGER/Line services
        if geography_type not in self.geography_layers:
            return None
        
        layer_info = self.geography_layers[geography_type]
        service = layer_info['service']
        layer = layer_info['layer']
        
        # Build query URL
        base_url = f"{self.tiger_base_url}/{service}/MapServer/{layer}/query"
        
        params = {
            'where': '1=1',  # Get all features
            'outFields': '*',
            'outSR': '4326',  # WGS84 geographic coordinate system
            'f': 'geojson'
        }
        
        # Add state filter if provided
        if state_fips and geography_type != 'state':
            params['where'] = f"STATE='{state_fips}'"
        
        # Build URL with parameters
        param_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        return f"{base_url}?{param_string}"
    
    def load_geojson(self, geography_type: str, state_fips: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Load GeoJSON data for the specified geography.
        
        Args:
            geography_type: Census geography type
            state_fips: State FIPS code for filtering
            
        Returns:
            GeoJSON data as dictionary or None if failed
        """
        url = self.get_geojson_url(geography_type, state_fips)
        if not url:
            print(f"⚠️  No GeoJSON source available for geography: {geography_type}")
            return None
        
        try:
            print(f"📍 Loading GeoJSON for {geography_type}...")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            geojson_data = response.json()
            
            # Validate GeoJSON structure
            if 'features' not in geojson_data:
                print(f"⚠️  Invalid GeoJSON structure for {geography_type}: no 'features' key")
                print(f"🔍 Available keys: {list(geojson_data.keys())}")
                return None
            
            feature_count = len(geojson_data['features'])
            print(f"✅ Loaded {feature_count} geographic features for {geography_type}")
            
            # Debug: Check first feature structure
            if geojson_data['features']:
                first_feature = geojson_data['features'][0]
                if 'properties' in first_feature:
                    props = first_feature['properties']
                    print(f"🔍 Sample properties: {list(props.keys())[:5]}")
                    if 'GEOID' in props:
                        print(f"🎯 Sample GEOID: {props['GEOID']}")
            
            return geojson_data
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Failed to load GeoJSON for {geography_type}: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"⚠️  Invalid JSON response for {geography_type}: {e}")
            return None
    
    def get_location_mapping(self, geojson_data: Dict[str, Any], geography_type: str) -> Dict[str, str]:
        """
        Extract location ID to name mapping from GeoJSON data.
        
        Args:
            geojson_data: GeoJSON data
            geography_type: Geography type for field mapping
            
        Returns:
            Dictionary mapping location IDs to names
        """
        if geography_type not in self.geography_layers:
            return {}
        
        layer_info = self.geography_layers[geography_type]
        name_field = layer_info['name_field']
        id_field = layer_info['id_field']
        
        mapping = {}
        
        try:
            for feature in geojson_data['features']:
                properties = feature.get('properties', {})
                location_id = properties.get(id_field)
                location_name = properties.get(name_field)
                
                if location_id and location_name:
                    mapping[str(location_id)] = str(location_name)
                    
        except Exception as e:
            print(f"⚠️  Error extracting location mapping: {e}")
        
        return mapping
    
    def prepare_data_for_mapping(
        self, 
        df: pd.DataFrame, 
        geojson_data: Dict[str, Any], 
        geography_type: str,
        value_column: str,
        state_fips: Optional[str] = None
    ) -> tuple[Dict[str, Any], pd.DataFrame]:
        """
        Prepare data and GeoJSON for mapping visualization.
        
        Args:
            df: Census data DataFrame
            geojson_data: GeoJSON geographic boundaries
            geography_type: Geography type
            value_column: Column with values to visualize
            
        Returns:
            Tuple of (prepared_geojson, prepared_dataframe)
        """
        if geography_type not in self.geography_layers:
            return geojson_data, df
        
        layer_info = self.geography_layers[geography_type]
        id_field = layer_info['id_field']
        
        # Extract FIPS codes from DataFrame
        geographic_columns = [col for col in df.columns if any(
            geo_term in col.lower() for geo_term in ['fips', 'state', 'county', 'tract', 'district', 'place']
        )]
        
        if not geographic_columns:
            print("⚠️  No geographic identifier columns found in data")
            return geojson_data, df
        
        # Add properties to GeoJSON features for matching
        try:
            location_mapping = self.get_location_mapping(geojson_data, geography_type)
            
            # Enhance DataFrame with location names if needed
            if 'location_name' not in df.columns and location_mapping:
                # Try to match by the first geographic column
                geo_col = geographic_columns[0]
                df['location_name'] = df[geo_col].astype(str).map(location_mapping)
            
            print(f"✅ Prepared {len(geojson_data['features'])} geographic features for mapping")
            
            # Create proper GEOID for congressional districts
            if geography_type == "congressional district" and 'state' in df.columns and 'congressional district' in df.columns:
                # Test which GEOID format matches the GeoJSON
                if geojson_data['features']:
                    sample_geojson_geoid = None
                    for feature in geojson_data['features'][:5]:  # Check first 5 features
                        if 'properties' in feature and 'GEOID' in feature['properties']:
                            sample_geojson_geoid = feature['properties']['GEOID']
                            break
                    
                    if sample_geojson_geoid:
                        print(f"🔍 Sample GeoJSON GEOID: {sample_geojson_geoid} (length: {len(sample_geojson_geoid)})")
                        
                        # Create GEOID based on GeoJSON format length
                        if len(sample_geojson_geoid) == 5:  # 5-digit format: state(2) + district(3)
                            df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(3)
                            print(f"🔍 Using 5-digit GEOID format")
                        else:  # 4-digit format: state(2) + district(2)  
                            df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(2)
                            print(f"🔍 Using 4-digit GEOID format")
                    else:
                        # Fallback to 5-digit format
                        df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(3)
                        print(f"🔍 No GEOID found in GeoJSON, using 5-digit format as fallback")
                        
                    sample_geoids = df['geoid'].head(3).tolist()
                    print(f"🔍 Created data GEOIDs: {sample_geoids}")
                else:
                    print(f"⚠️  No GeoJSON features found for GEOID creation")
            
            # Create proper GEOID for counties
            if geography_type == "county" and 'state' in df.columns and 'county' in df.columns:
                # Test which GEOID format matches the GeoJSON
                if geojson_data['features']:
                            sample_geojson_geoid = None
                            sample_geojson_geo_id = None
                            
                            for feature in geojson_data['features'][:5]:  # Check first 5 features
                                if 'properties' in feature:
                                    if 'GEOID' in feature['properties']:
                                        sample_geojson_geoid = feature['properties']['GEOID']
                                    if 'GEO_ID' in feature['properties']:
                                        sample_geojson_geo_id = feature['properties']['GEO_ID']
                                    if sample_geojson_geoid or sample_geojson_geo_id:
                                        break
                            
                            if sample_geojson_geo_id and sample_geojson_geo_id.startswith('0500000US'):
                                # Alternative source uses full GEO_ID format
                                print(f"🔍 Alternative source GEO_ID format detected: {sample_geojson_geo_id}")
                                df['geoid'] = '0500000US' + df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(3)
                                print(f"🔍 Using full GEO_ID format for alternative source")
                            elif sample_geojson_geoid:
                                print(f"🔍 Sample County GeoJSON GEOID: {sample_geojson_geoid} (length: {len(sample_geojson_geoid)})")
                                
                                # Create GEOID based on GeoJSON format length
                                if len(sample_geojson_geoid) == 5:  # 5-digit format: state(2) + county(3)
                                    df['geoid'] = df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(3)
                                    print(f"🔍 Using 5-digit county GEOID format")
                                else:  # 4-digit format: state(2) + county(2)  
                                    df['geoid'] = df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(2)
                                    print(f"🔍 Using 4-digit county GEOID format")
                            else:
                                # For alternative county source, use full GEO_ID format as default
                                df['geoid'] = '0500000US' + df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(3)
                                print(f"🔍 Using full GEO_ID format for alternative source (default)")
                                
                            sample_geoids = df['geoid'].head(3).tolist()
                            print(f"🔍 Created county data GEOIDs: {sample_geoids}")
                    
                    # Filter GeoJSON to only include counties for the specific state
                    if state_fips:
                        state_fips_str = str(state_fips).zfill(2)
                        print(f"🔍 Filtering GeoJSON to state: {state_fips_str}")
                        filtered_features = []
                        for feature in geojson_data['features']:
                            if 'properties' in feature and 'STATE' in feature['properties']:
                                if str(feature['properties']['STATE']) == state_fips_str:
                                    filtered_features.append(feature)
                        
                        if filtered_features:
                            geojson_data['features'] = filtered_features
                            print(f"✅ Filtered GeoJSON to {len(filtered_features)} counties for state {state_fips_str}")
                        else:
                            print(f"⚠️  No counties found for state {state_fips_str}")
                else:
                    print(f"⚠️  No GeoJSON features found for county GEOID creation")
            
            # Debug: Check data matching
            if geographic_columns:
                print(f"🔍 Geographic columns in data: {geographic_columns}")
                geo_col = geographic_columns[0]
                sample_values = df[geo_col].head(3).tolist()
                print(f"🔍 Sample values in {geo_col}: {sample_values}")
                
                if geojson_data['features']:
                    sample_feature = geojson_data['features'][0]
                    if 'properties' in sample_feature:
                        print(f"🔍 Sample GeoJSON properties: {list(sample_feature['properties'].keys())}")
                        if id_field in sample_feature['properties']:
                            print(f"🔍 Sample GeoJSON {id_field}: {sample_feature['properties'][id_field]}")
                        # Also check GEOID
                        if 'GEOID' in sample_feature['properties']:
                            print(f"🔍 Sample GeoJSON GEOID: {sample_feature['properties']['GEOID']}")
                        # Check GEO_ID format for alternative source
                        if 'GEO_ID' in sample_feature['properties']:
                            print(f"🔍 Sample GeoJSON GEO_ID: {sample_feature['properties']['GEO_ID']}")
                            # Check if it's a full GEO_ID or just the county part
                            geo_id_value = sample_feature['properties']['GEO_ID']
                            if geo_id_value.startswith('0500000US'):
                                print(f"🔍 Full GEO_ID format detected: {geo_id_value}")
                                # Extract the county FIPS from full GEO_ID
                                county_fips = geo_id_value[-5:]  # Last 5 digits
                                print(f"🔍 Extracted county FIPS: {county_fips}")
                            else:
                                print(f"🔍 Simple GEO_ID format: {geo_id_value}")
            
        except Exception as e:
            print(f"⚠️  Error preparing data for mapping: {e}")
        
        return geojson_data, df
    
    def get_map_center(self, geography_type: str, state_fips: Optional[str] = None) -> tuple[float, float]:
        """
        Get appropriate map center coordinates for the geography.
        
        Args:
            geography_type: Geography type
            state_fips: State FIPS code
            
        Returns:
            Tuple of (latitude, longitude)
        """
        # State-specific centers
        state_centers = {
            '06': (36.7783, -119.4179),  # California
            '24': (39.0458, -76.6413),   # Maryland
            '48': (31.9686, -99.9018),   # Texas
            '36': (40.7589, -73.9851),   # New York
            '12': (27.6648, -81.5158),   # Florida
            '11': (38.9072, -77.0369),   # Washington DC
            '17': (40.6331, -89.3985),   # Illinois
            '26': (44.3148, -85.6024),   # Michigan
            '39': (40.4173, -82.9071),   # Ohio
            '42': (40.5908, -77.2098),   # Pennsylvania
            '51': (37.7693, -78.1699),   # Virginia
            '53': (47.4009, -121.4905),  # Washington
        }
        
        if state_fips and state_fips in state_centers:
            return state_centers[state_fips]
        
        # Default US center
        return (39.8283, -98.5795)
    
    def get_zoom_level(self, geography_type: str, feature_count: int) -> int:
        """
        Get appropriate zoom level based on geography type and feature count.
        
        Args:
            geography_type: Geography type
            feature_count: Number of geographic features
            
        Returns:
            Appropriate zoom level
        """
        zoom_levels = {
            'us': 3,
            'state': 4,
            'county': 6,
            'congressional district': 6,
            'state legislative district (upper chamber)': 7,
            'state legislative district (lower chamber)': 7,
            'tract': 8,
            'block group': 9,
            'place': 7,
            'zip code tabulation area': 8
        }
        
        base_zoom = zoom_levels.get(geography_type, 6)
        
        # Adjust based on feature count
        if feature_count < 10:
            return min(base_zoom + 1, 12)
        elif feature_count > 100:
            return max(base_zoom - 1, 3)
        
        return base_zoom
    
    def get_supported_geographies(self) -> List[str]:
        """Get list of supported geographic levels for mapping."""
        return list(self.geography_layers.keys())