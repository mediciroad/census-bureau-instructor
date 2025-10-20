"""
TIGER/Line GeoJSON data loader for geographic visualizations.
"""

import requests
import json
from typing import Dict, Any, Optional, List
import pandas as pd
import sys
import os

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from src.utils.metropolitan_area_mapping import metro_mapper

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
                'id_field': 'CD119FP'  # Updated to 119th Congress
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
            
            # Census Tracts - Updated service configuration
            'tract': {
                'service': 'tigerWMS_CensusTracts',
                'layer': '0',  # Census Tracts layer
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
            # Metropolitan areas don't have simple polygon boundaries - they're collections of counties
            # We'll use county boundaries and filter by metropolitan area membership
            'metropolitan statistical area/micropolitan statistical area': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
                    # Census Tracts - use direct TIGER2024 downloads
        'tract': None,  # Will be handled by direct download logic
            'block group': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            # Congressional Districts - use reliable source (county boundaries as fallback)
            'congressional district': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            # Places - use county boundaries as fallback
            'place': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            # ZIP Code Tabulation Areas - use county boundaries as fallback
            'zip code tabulation area': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            # School Districts - use county boundaries as fallback
            'school district (unified)': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            'school district (elementary)': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            'school district (secondary)': 'https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json',
            # Special handling for Washington DC - it doesn't have state legislative districts
            'state legislative district (upper chamber)': None,  # Will be handled specially
            'state legislative district (lower chamber)': None   # Will be handled specially
        }
    
    def get_geojson_url(self, geography_type: str, state_fips: Optional[str] = None) -> Optional[str]:
        """
        Generate GeoJSON URL for the specified geography.
        Prioritizes reliable hardcoded sources over broken TIGER/Line services.
        
        Args:
            geography_type: Census geography type
            state_fips: State FIPS code for filtering (optional)
            
        Returns:
            GeoJSON URL or None if not available
        """
        # Note: Washington DC has wards that function as state legislative districts
        # No special blocking needed - DC state legislative districts are valid
        
        # Strategy 1: Direct TIGER2024 downloads for census tracts, congressional districts, state legislative districts, and states
        if geography_type == 'tract' and state_fips:
            tiger_url = self._get_tiger2024_tract_url(state_fips)
            if tiger_url:
                print(f"🗺️  Using direct TIGER2024 download for {geography_type}: {tiger_url}")
                return tiger_url
        elif geography_type == 'congressional district' and state_fips:
            tiger_url = self._get_tiger2024_congressional_district_url(state_fips)
            if tiger_url:
                print(f"🗺️  Using direct TIGER2024 download for {geography_type}: {tiger_url}")
                return tiger_url
        elif geography_type == 'state legislative district (upper chamber)' and state_fips:
            tiger_url = self._get_tiger2024_state_legislative_upper_url(state_fips)
            if tiger_url:
                print(f"🗺️  Using direct TIGER2024 download for {geography_type}: {tiger_url}")
                return tiger_url
        elif geography_type == 'state legislative district (lower chamber)' and state_fips:
            tiger_url = self._get_tiger2024_state_legislative_lower_url(state_fips)
            if tiger_url:
                print(f"🗺️  Using direct TIGER2024 download for {geography_type}: {tiger_url}")
                return tiger_url
        elif geography_type == 'state':
            tiger_url = self._get_tiger2024_state_url()
            if tiger_url:
                print(f"🗺️  Using direct TIGER2024 download for {geography_type}: {tiger_url}")
                return tiger_url
        
        # Strategy 2: Check reliable hardcoded sources
        if geography_type in self.geojson_sources:
            source = self.geojson_sources[geography_type]
            if source is None:
                print(f"⚠️  No GeoJSON source available for {geography_type}")
                return None
            print(f"✅ Using reliable source for {geography_type}: {source}")
            return source
        
        # Strategy 3: Only try TIGER/Line for services we know work
        working_tiger_services = ['Legislative']  # Only congressional districts work reliably
        
        if geography_type in self.geography_layers:
            layer_info = self.geography_layers[geography_type]
            service = layer_info['service']
            
            # Only use TIGER/Line for services we know work
            if service in working_tiger_services:
                layer = layer_info['layer']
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
                tiger_url = f"{base_url}?{param_string}"
                print(f"🗺️  Using TIGER/Line service for {geography_type}: {service}")
                return tiger_url
            else:
                print(f"⚠️  TIGER/Line service {service} not reliable, falling back to county boundaries")
                # Fallback to county boundaries for unreliable TIGER/Line services
                return self.geojson_sources.get('county')
        
        print(f"⚠️  No GeoJSON source available for {geography_type}")
        return None
    
    def _get_tiger2024_tract_url(self, state_fips: str) -> Optional[str]:
        """
        Generate direct TIGER2024 tract download URL for a specific state.
        
        Args:
            state_fips: State FIPS code (e.g., '11' for Washington DC)
            
        Returns:
            Direct download URL for the state's tract file
        """
        # Format: tl_2024_{state_fips}_tract.zip
        # Example: tl_2024_11_tract.zip for Washington DC
        state_fips_padded = str(state_fips).zfill(2)
        
        # Return HTTPS URL (more reliable)
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/TRACT/tl_2024_{state_fips_padded}_tract.zip"
        
        print(f"🔍 Generated TIGER2024 tract URL: {url}")
        return url
    
    def _get_tiger2024_congressional_district_url(self, state_fips: str) -> Optional[str]:
        """
        Generate direct TIGER2024 congressional district download URL for a specific state.
        
        Args:
            state_fips: State FIPS code (e.g., '06' for California)
            
        Returns:
            Direct download URL for the state's congressional district file
        """
        # Format: tl_2024_{state_fips}_cd119.zip (119th Congress)
        # Example: tl_2024_06_cd119.zip for California
        state_fips_padded = str(state_fips).zfill(2)
        
        # Return HTTPS URL (more reliable)
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/CD/tl_2024_{state_fips_padded}_cd119.zip"
        
        print(f"🔍 Generated TIGER2024 congressional district URL: {url}")
        return url
    
    def _get_tiger2024_state_legislative_upper_url(self, state_fips: str) -> Optional[str]:
        """
        Generate direct TIGER2024 state legislative district (upper chamber) download URL for a specific state.
        
        Args:
            state_fips: State FIPS code (e.g., '06' for California)
            
        Returns:
            Direct download URL for the state's upper chamber legislative district file
        """
        # Format: tl_2024_{state_fips}_sldu.zip
        # Example: tl_2024_06_sldu.zip for California
        state_fips_padded = str(state_fips).zfill(2)
        
        # Return HTTPS URL (more reliable)
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/SLDU/tl_2024_{state_fips_padded}_sldu.zip"
        
        print(f"🔍 Generated TIGER2024 state legislative district (upper) URL: {url}")
        return url
    
    def _get_tiger2024_state_legislative_lower_url(self, state_fips: str) -> Optional[str]:
        """
        Generate direct TIGER2024 state legislative district (lower chamber) download URL for a specific state.
        
        Args:
            state_fips: State FIPS code (e.g., '06' for California)
            
        Returns:
            Direct download URL for the state's lower chamber legislative district file
        """
        # Format: tl_2024_{state_fips}_sldl.zip
        # Example: tl_2024_06_sldl.zip for California
        state_fips_padded = str(state_fips).zfill(2)
        
        # Return HTTPS URL (more reliable)
        url = f"https://www2.census.gov/geo/tiger/TIGER2024/SLDL/tl_2024_{state_fips_padded}_sldl.zip"
        
        print(f"🔍 Generated TIGER2024 state legislative district (lower) URL: {url}")
        return url
    
    def _get_tiger2024_state_url(self) -> Optional[str]:
        """
        Generate direct TIGER2024 state download URL.
        
        Returns:
            Direct download URL for all states
        """
        # Format: tl_2024_us_state.zip (all states in one file)
        url = "https://www2.census.gov/geo/tiger/TIGER2024/STATE/tl_2024_us_state.zip"
        
        print(f"🔍 Generated TIGER2024 state URL: {url}")
        return url
    
    def _download_and_process_tiger2024_tract(self, url: str, state_fips: str) -> Optional[Dict[str, Any]]:
        """
        Download and process TIGER2024 tract ZIP file.
        
        Args:
            url: TIGER2024 tract download URL
            state_fips: State FIPS code
            
        Returns:
            Processed GeoJSON data or None if failed
        """
        # Import required modules at the top
        import tempfile
        import zipfile
        import os
        import shutil
        import urllib3
        
        try:
            print(f"📥 Trying to download TIGER2024 tract file from: {url}")
            
            # Suppress SSL warnings for Census Bureau
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            # Check available disk space (need at least 100MB for large states)
            temp_dir = tempfile.gettempdir()
            disk_usage = shutil.disk_usage(temp_dir)
            available_mb = disk_usage.free / (1024 * 1024)
            print(f"💾 Available disk space: {available_mb:.1f} MB")
            
            if available_mb < 100:
                print(f"⚠️  Insufficient disk space ({available_mb:.1f} MB), skipping large file")
                return None
            
            # Try with SSL verification disabled for Census Bureau
            response = requests.get(url, timeout=60, verify=False)  # Disable SSL verification
            response.raise_for_status()
            
            # Use a more specific temporary directory for better cleanup
            work_dir = tempfile.mkdtemp(prefix='tiger2024_')
            print(f"📁 Using work directory: {work_dir}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=work_dir) as tmp_zip:
                tmp_zip.write(response.content)
                tmp_zip_path = tmp_zip.name
            
            print(f"✅ Downloaded {len(response.content)} bytes to {tmp_zip_path}")
            
            # Extract and find the .shp file
            with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
                # List contents
                file_list = zip_ref.namelist()
                print(f"🔍 ZIP contents: {file_list}")
                
                # Find the shapefile (.shp)
                shp_file = None
                for file in file_list:
                    if file.endswith('.shp'):
                        shp_file = file
                        break
                
                if not shp_file:
                    print(f"❌ No .shp file found in ZIP")
                    return None
                
                print(f"✅ Found shapefile: {shp_file}")
                
                # Extract ALL shapefile components (not just .shp)
                print(f"🗺️  Extracting all shapefile components...")
                for file in file_list:
                    if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                        zip_ref.extract(file, work_dir)
                
                shp_path = os.path.join(work_dir, shp_file)
                print(f"✅ Extracted shapefile to: {shp_path}")
                
                # Convert shapefile to GeoJSON using geopandas
                try:
                    import geopandas as gpd
                    print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                    
                    # Read shapefile (geopandas will find all components)
                    gdf = gpd.read_file(shp_path)
                    print(f"✅ Loaded {len(gdf)} tract features")
                    
                    # Convert to GeoJSON
                    geojson_data = json.loads(gdf.to_json())
                    
                    # Clean up temporary files and directory
                    try:
                        shutil.rmtree(work_dir)
                        print(f"🧹 Cleaned up work directory: {work_dir}")
                    except Exception as cleanup_error:
                        print(f"⚠️  Cleanup warning: {cleanup_error}")
                    
                    print(f"✅ Successfully converted TIGER2024 tract data to GeoJSON")
                    return geojson_data
                        
                except ImportError:
                    print(f"⚠️  geopandas not available, cannot process TIGER2024 tract data")
                    return None
                except Exception as gpd_error:
                    print(f"⚠️  Error processing shapefile with geopandas: {gpd_error}")
                    return None
                        
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Download failed for {url}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Unexpected error processing {url}: {e}")
            return None
    
    def _download_and_process_tiger2024_congressional_district(self, url: str, state_fips: str) -> Optional[Dict[str, Any]]:
        """
        Download and process TIGER2024 congressional district ZIP file.
        
        Args:
            url: TIGER2024 congressional district download URL
            state_fips: State FIPS code
            
        Returns:
            Processed GeoJSON data or None if failed
        """
        # Import required modules at the top
        import tempfile
        import zipfile
        import os
        import shutil
        import urllib3
        
        try:
            print(f"📥 Trying to download TIGER2024 congressional district file from: {url}")
            
            # Suppress SSL warnings for Census Bureau
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            # Check available disk space (need at least 50MB for congressional districts)
            temp_dir = tempfile.gettempdir()
            disk_usage = shutil.disk_usage(temp_dir)
            available_mb = disk_usage.free / (1024 * 1024)
            print(f"💾 Available disk space: {available_mb:.1f} MB")
            
            if available_mb < 50:
                print(f"⚠️  Insufficient disk space ({available_mb:.1f} MB), skipping file")
                return None
            
            # Try with SSL verification disabled for Census Bureau
            response = requests.get(url, timeout=60, verify=False)  # Disable SSL verification
            response.raise_for_status()
            
            # Use a more specific temporary directory for better cleanup
            work_dir = tempfile.mkdtemp(prefix='tiger2024_cd_')
            print(f"📁 Using work directory: {work_dir}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=work_dir) as tmp_zip:
                tmp_zip.write(response.content)
                tmp_zip_path = tmp_zip.name
            
            print(f"✅ Downloaded {len(response.content)} bytes to {tmp_zip_path}")
            
            # Extract and find the .shp file
            with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
                # List contents
                file_list = zip_ref.namelist()
                print(f"🔍 ZIP contents: {file_list}")
                
                # Find the shapefile (.shp)
                shp_file = None
                for file in file_list:
                    if file.endswith('.shp'):
                        shp_file = file
                        break
                
                if not shp_file:
                    print(f"❌ No .shp file found in ZIP")
                    return None
                
                print(f"✅ Found shapefile: {shp_file}")
                
                # Extract ALL shapefile components (not just .shp)
                print(f"🗺️  Extracting all shapefile components...")
                for file in file_list:
                    if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                        zip_ref.extract(file, work_dir)
                
                shp_path = os.path.join(work_dir, shp_file)
                print(f"✅ Extracted shapefile to: {shp_path}")
                
                # Convert shapefile to GeoJSON using geopandas
                try:
                    import geopandas as gpd
                    print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                    
                    # Read shapefile (geopandas will find all components)
                    gdf = gpd.read_file(shp_path)
                    print(f"✅ Loaded {len(gdf)} congressional district features")
                    
                    # Convert to GeoJSON
                    geojson_data = json.loads(gdf.to_json())
                    
                    # Clean up temporary files and directory
                    try:
                        shutil.rmtree(work_dir)
                        print(f"🧹 Cleaned up work directory: {work_dir}")
                    except Exception as cleanup_error:
                        print(f"⚠️  Cleanup warning: {cleanup_error}")
                    
                    print(f"✅ Successfully converted TIGER2024 congressional district data to GeoJSON")
                    return geojson_data
                        
                except ImportError:
                    print(f"⚠️  geopandas not available, cannot process TIGER2024 congressional district data")
                    return None
                except Exception as gpd_error:
                    print(f"⚠️  Error processing shapefile with geopandas: {gpd_error}")
                    return None
                        
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Download failed for {url}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Unexpected error processing {url}: {e}")
            return None
    
    def _download_and_process_tiger2024_state_legislative_upper(self, url: str, state_fips: str) -> Optional[Dict[str, Any]]:
        """
        Download and process TIGER2024 state legislative district (upper chamber) ZIP file.
        
        Args:
            url: TIGER2024 state legislative district (upper) download URL
            state_fips: State FIPS code
            
        Returns:
            Processed GeoJSON data or None if failed
        """
        # Import required modules at the top
        import tempfile
        import zipfile
        import os
        import shutil
        import urllib3
        
        try:
            print(f"📥 Trying to download TIGER2024 state legislative district (upper) file from: {url}")
            
            # Suppress SSL warnings for Census Bureau
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            # Check available disk space (need at least 50MB for state legislative districts)
            temp_dir = tempfile.gettempdir()
            disk_usage = shutil.disk_usage(temp_dir)
            available_mb = disk_usage.free / (1024 * 1024)
            print(f"💾 Available disk space: {available_mb:.1f} MB")
            
            if available_mb < 50:
                print(f"⚠️  Insufficient disk space ({available_mb:.1f} MB), skipping file")
                return None
            
            # Try with SSL verification disabled for Census Bureau
            response = requests.get(url, timeout=60, verify=False)  # Disable SSL verification
            response.raise_for_status()
            
            # Use a more specific temporary directory for better cleanup
            work_dir = tempfile.mkdtemp(prefix='tiger2024_sldu_')
            print(f"📁 Using work directory: {work_dir}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=work_dir) as tmp_zip:
                tmp_zip.write(response.content)
                tmp_zip_path = tmp_zip.name
            
            print(f"✅ Downloaded {len(response.content)} bytes to {tmp_zip_path}")
            
            # Extract and find the .shp file
            with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
                # List contents
                file_list = zip_ref.namelist()
                print(f"🔍 ZIP contents: {file_list}")
                
                # Find the shapefile (.shp)
                shp_file = None
                for file in file_list:
                    if file.endswith('.shp'):
                        shp_file = file
                        break
                
                if not shp_file:
                    print(f"❌ No .shp file found in ZIP")
                    return None
                
                print(f"✅ Found shapefile: {shp_file}")
                
                # Extract ALL shapefile components (not just .shp)
                print(f"🗺️  Extracting all shapefile components...")
                for file in file_list:
                    if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                        zip_ref.extract(file, work_dir)
                
                shp_path = os.path.join(work_dir, shp_file)
                print(f"✅ Extracted shapefile to: {shp_path}")
                
                # Convert shapefile to GeoJSON using geopandas
                try:
                    import geopandas as gpd
                    print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                    
                    # Read shapefile (geopandas will find all components)
                    gdf = gpd.read_file(shp_path)
                    print(f"✅ Loaded {len(gdf)} state legislative district (upper) features")
                    
                    # Convert to GeoJSON
                    geojson_data = json.loads(gdf.to_json())
                    
                    # Clean up temporary files and directory
                    try:
                        shutil.rmtree(work_dir)
                        print(f"🧹 Cleaned up work directory: {work_dir}")
                    except Exception as cleanup_error:
                        print(f"⚠️  Cleanup warning: {cleanup_error}")
                    
                    print(f"✅ Successfully converted TIGER2024 state legislative district (upper) data to GeoJSON")
                    return geojson_data
                        
                except ImportError:
                    print(f"⚠️  geopandas not available, cannot process TIGER2024 state legislative district (upper) data")
                    return None
                except Exception as gpd_error:
                    print(f"⚠️  Error processing shapefile with geopandas: {gpd_error}")
                    return None
                        
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Download failed for {url}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Unexpected error processing {url}: {e}")
            return None
    
    def _download_and_process_tiger2024_state_legislative_lower(self, url: str, state_fips: str) -> Optional[Dict[str, Any]]:
        """
        Download and process TIGER2024 state legislative district (lower chamber) ZIP file.
        
        Args:
            url: TIGER2024 state legislative district (lower) download URL
            state_fips: State FIPS code
            
        Returns:
            Processed GeoJSON data or None if failed
        """
        # Import required modules at the top
        import tempfile
        import zipfile
        import os
        import shutil
        import urllib3
        
        try:
            print(f"📥 Trying to download TIGER2024 state legislative district (lower) file from: {url}")
            
            # Suppress SSL warnings for Census Bureau
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            # Check available disk space (need at least 50MB for state legislative districts)
            temp_dir = tempfile.gettempdir()
            disk_usage = shutil.disk_usage(temp_dir)
            available_mb = disk_usage.free / (1024 * 1024)
            print(f"💾 Available disk space: {available_mb:.1f} MB")
            
            if available_mb < 50:
                print(f"⚠️  Insufficient disk space ({available_mb:.1f} MB), skipping file")
                return None
            
            # Try with SSL verification disabled for Census Bureau
            response = requests.get(url, timeout=60, verify=False)  # Disable SSL verification
            response.raise_for_status()
            
            # Use a more specific temporary directory for better cleanup
            work_dir = tempfile.mkdtemp(prefix='tiger2024_sldl_')
            print(f"📁 Using work directory: {work_dir}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=work_dir) as tmp_zip:
                tmp_zip.write(response.content)
                tmp_zip_path = tmp_zip.name
            
            print(f"✅ Downloaded {len(response.content)} bytes to {tmp_zip_path}")
            
            # Extract and find the .shp file
            with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
                # List contents
                file_list = zip_ref.namelist()
                print(f"🔍 ZIP contents: {file_list}")
                
                # Find the shapefile (.shp)
                shp_file = None
                for file in file_list:
                    if file.endswith('.shp'):
                        shp_file = file
                        break
                
                if not shp_file:
                    print(f"❌ No .shp file found in ZIP")
                    return None
                
                print(f"✅ Found shapefile: {shp_file}")
                
                # Extract ALL shapefile components (not just .shp)
                print(f"🗺️  Extracting all shapefile components...")
                for file in file_list:
                    if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                        zip_ref.extract(file, work_dir)
                
                shp_path = os.path.join(work_dir, shp_file)
                print(f"✅ Extracted shapefile to: {shp_path}")
                
                # Convert shapefile to GeoJSON using geopandas
                try:
                    import geopandas as gpd
                    print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                    
                    # Read shapefile (geopandas will find all components)
                    gdf = gpd.read_file(shp_path)
                    print(f"✅ Loaded {len(gdf)} state legislative district (lower) features")
                    
                    # Convert to GeoJSON
                    geojson_data = json.loads(gdf.to_json())
                    
                    # Clean up temporary files and directory
                    try:
                        shutil.rmtree(work_dir)
                        print(f"🧹 Cleaned up work directory: {work_dir}")
                    except Exception as cleanup_error:
                        print(f"⚠️  Cleanup warning: {cleanup_error}")
                    
                    print(f"✅ Successfully converted TIGER2024 state legislative district (lower) data to GeoJSON")
                    return geojson_data
                        
                except ImportError:
                    print(f"⚠️  geopandas not available, cannot process TIGER2024 state legislative district (lower) data")
                    return None
                except Exception as gpd_error:
                    print(f"⚠️  Error processing shapefile with geopandas: {gpd_error}")
                    return None
                        
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Download failed for {url}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Unexpected error processing {url}: {e}")
            return None
    
    def _download_and_process_tiger2024_state(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Download and process TIGER2024 state ZIP file.
        
        Args:
            url: TIGER2024 state download URL
            
        Returns:
            Processed GeoJSON data or None if failed
        """
        # Import required modules at the top
        import tempfile
        import zipfile
        import os
        import shutil
        import urllib3
        
        try:
            print(f"📥 Trying to download TIGER2024 state file from: {url}")
            
            # Suppress SSL warnings for Census Bureau
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            # Check available disk space (need at least 50MB for states)
            temp_dir = tempfile.gettempdir()
            disk_usage = shutil.disk_usage(temp_dir)
            available_mb = disk_usage.free / (1024 * 1024)
            print(f"💾 Available disk space: {available_mb:.1f} MB")
            
            if available_mb < 50:
                print(f"⚠️  Insufficient disk space ({available_mb:.1f} MB), skipping file")
                return None
            
            # Try with SSL verification disabled for Census Bureau
            response = requests.get(url, timeout=60, verify=False)  # Disable SSL verification
            response.raise_for_status()
            
            # Use a more specific temporary directory for better cleanup
            work_dir = tempfile.mkdtemp(prefix='tiger2024_state_')
            print(f"📁 Using work directory: {work_dir}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=work_dir) as tmp_zip:
                tmp_zip.write(response.content)
                tmp_zip_path = tmp_zip.name
            
            print(f"✅ Downloaded {len(response.content)} bytes to {tmp_zip_path}")
            
            # Extract and find the .shp file
            with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
                # List contents
                file_list = zip_ref.namelist()
                print(f"🔍 ZIP contents: {file_list}")
                
                # Find the shapefile (.shp)
                shp_file = None
                for file in file_list:
                    if file.endswith('.shp'):
                        shp_file = file
                        break
                
                if not shp_file:
                    print(f"❌ No .shp file found in ZIP")
                    return None
                
                print(f"✅ Found shapefile: {shp_file}")
                
                # Extract ALL shapefile components (not just .shp)
                print(f"🗺️  Extracting all shapefile components...")
                for file in file_list:
                    if file.endswith(('.shp', '.shx', '.dbf', '.prj', '.cpg')):
                        zip_ref.extract(file, work_dir)
                
                shp_path = os.path.join(work_dir, shp_file)
                print(f"✅ Extracted shapefile to: {shp_path}")
                
                # Convert shapefile to GeoJSON using geopandas
                try:
                    import geopandas as gpd
                    print(f"🗺️  Converting shapefile to GeoJSON: {shp_path}")
                    
                    # Read shapefile (geopandas will find all components)
                    gdf = gpd.read_file(shp_path)
                    print(f"✅ Loaded {len(gdf)} state features")
                    
                    # Convert to GeoJSON
                    geojson_data = json.loads(gdf.to_json())
                    
                    # Clean up temporary files and directory
                    try:
                        shutil.rmtree(work_dir)
                        print(f"🧹 Cleaned up work directory: {work_dir}")
                    except Exception as cleanup_error:
                        print(f"⚠️  Cleanup warning: {cleanup_error}")
                    
                    print(f"✅ Successfully converted TIGER2024 state data to GeoJSON")
                    return geojson_data
                        
                except ImportError:
                    print(f"⚠️  geopandas not available, cannot process TIGER2024 state data")
                    return None
                except Exception as gpd_error:
                    print(f"⚠️  Error processing shapefile with geopandas: {gpd_error}")
                    return None
                        
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Download failed for {url}: {e}")
            return None
        except Exception as e:
            print(f"⚠️  Unexpected error processing {url}: {e}")
            return None
    
    def load_geojson(self, geography_type: str, state_fips: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Load GeoJSON data for the specified geography.
        Handles both direct GeoJSON URLs and TIGER2024 ZIP downloads.
        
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
        
        # Check if this is a TIGER2024 ZIP file
        if url and 'www2.census.gov/geo/tiger/TIGER2024/TRACT' in url:
            print(f"🗺️  Detected TIGER2024 tract download: {url}")
            return self._download_and_process_tiger2024_tract(url, state_fips)
        elif url and 'www2.census.gov/geo/tiger/TIGER2024/CD' in url:
            print(f"🗺️  Detected TIGER2024 congressional district download: {url}")
            return self._download_and_process_tiger2024_congressional_district(url, state_fips)
        elif url and 'www2.census.gov/geo/tiger/TIGER2024/SLDU' in url:
            print(f"🗺️  Detected TIGER2024 state legislative district (upper) download: {url}")
            return self._download_and_process_tiger2024_state_legislative_upper(url, state_fips)
        elif url and 'www2.census.gov/geo/tiger/TIGER2024/SLDL' in url:
            print(f"🗺️  Detected TIGER2024 state legislative district (lower) download: {url}")
            return self._download_and_process_tiger2024_state_legislative_lower(url, state_fips)
        elif url and 'www2.census.gov/geo/tiger/TIGER2024/STATE' in url:
            print(f"🗺️  Detected TIGER2024 state download: {url}")
            return self._download_and_process_tiger2024_state(url)
        
        try:
            print(f"📍 Loading GeoJSON for {geography_type}...")
            # Disable SSL verification for Census Bureau URLs
            if 'www2.census.gov' in url:
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                response = requests.get(url, timeout=30, verify=False)
            else:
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
            
            # Create proper GEOID for states
            if geography_type == "state" and 'state' in df.columns:
                # For states, use the state FIPS code directly as GEOID
                df['geoid'] = df['state'].astype(str).str.zfill(2)
                print(f"🔍 Created state GEOIDs: {df['geoid'].head(3).tolist()}")
            
            # Create proper GEOID for congressional districts
            elif geography_type == "congressional district" and 'state' in df.columns and 'congressional district' in df.columns:
                # Test which GEOID format matches the GeoJSON
                if geojson_data['features']:
                    sample_geojson_geoid = None
                    for feature in geojson_data['features'][:5]:  # Check first 5 features
                        if 'properties' in feature and 'GEOID' in feature['properties']:
                            sample_geojson_geoid = feature['properties']['GEOID']
                            break
                    
                    if sample_geojson_geoid:
                        print(f"🔍 Sample GeoJSON GEOID: {sample_geojson_geoid} (length: {len(sample_geojson_geoid)})")
                        
                        # Special case for Washington DC (FIPS 11) - uses district 98 for at-large
                        if state_fips == '11' and sample_geojson_geoid.startswith('11'):
                            # DC uses 1198 for its at-large district, but Census API returns "01"
                            df['geoid'] = '1198'  # DC's at-large district
                            print(f"🔍 Using special DC at-large district GEOID: 1198")
                        else:
                            # Create GEOID based on GeoJSON format length
                            if len(sample_geojson_geoid) == 5:  # 5-digit format: state(2) + district(3)
                                df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(3)
                                print(f"🔍 Using 5-digit GEOID format")
                            else:  # 4-digit format: state(2) + district(2)  
                                # For congressional districts, zero-pad the district part to 2 digits
                                # Census API returns "01", "02" and TIGER expects "01", "02"
                                df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(2)
                                print(f"🔍 Using 4-digit GEOID format (district zero-padded to 2 digits)")
                    else:
                        # Special case for Washington DC fallback
                        if state_fips == '11':
                            df['geoid'] = '1198'  # DC's at-large district
                            print(f"🔍 No GEOID found in GeoJSON, using DC at-large district as fallback")
                        else:
                            # Fallback to 4-digit format with zero-padded district
                            df['geoid'] = df['state'].astype(str).str.zfill(2) + df['congressional district'].astype(str).str.zfill(2)
                            print(f"🔍 No GEOID found in GeoJSON, using 4-digit format as fallback")
                        
                    sample_geoids = df['geoid'].head(3).tolist()
                    print(f"🔍 Created data GEOIDs: {sample_geoids}")
                else:
                    print(f"⚠️  No GeoJSON features found for GEOID creation")
            
            # Create proper GEOID for state legislative districts
            elif geography_type in ["state legislative district (upper chamber)", "state legislative district (lower chamber)"] and 'state' in df.columns:
                # Determine which column contains the district number
                district_col = None
                if 'state legislative district (upper chamber)' in df.columns:
                    district_col = 'state legislative district (upper chamber)'
                elif 'state legislative district (lower chamber)' in df.columns:
                    district_col = 'state legislative district (lower chamber)'
                
                if district_col and geojson_data['features']:
                    sample_geojson_geoid = None
                    for feature in geojson_data['features'][:5]:  # Check first 5 features
                        if 'properties' in feature and 'GEOID' in feature['properties']:
                            sample_geojson_geoid = feature['properties']['GEOID']
                            break
                    
                    if sample_geojson_geoid:
                        print(f"🔍 Sample GeoJSON GEOID: {sample_geojson_geoid} (length: {len(sample_geojson_geoid)})")
                        
                        # Create GEOID based on GeoJSON format length
                        if len(sample_geojson_geoid) == 4:  # 4-digit format: state(2) + district(2)
                            df['geoid'] = df['state'].astype(str).str.zfill(2) + df[district_col].astype(str).str.zfill(2)
                            print(f"🔍 Using 4-digit GEOID format for state legislative districts")
                        else:  # 5-digit format: state(2) + district(3)
                            df['geoid'] = df['state'].astype(str).str.zfill(2) + df[district_col].astype(str).str.zfill(3)
                            print(f"🔍 Using 5-digit GEOID format for state legislative districts")
                    else:
                        # Fallback to 4-digit format
                        df['geoid'] = df['state'].astype(str).str.zfill(2) + df[district_col].astype(str).str.zfill(2)
                        print(f"🔍 No GEOID found in GeoJSON, using 4-digit format as fallback")
                        
                    sample_geoids = df['geoid'].head(3).tolist()
                    print(f"🔍 Created state legislative district GEOIDs: {sample_geoids}")
                else:
                    print(f"⚠️  No district column found for state legislative districts")
            
            # Create proper GEOID for census tracts
            elif geography_type == "tract" and 'state' in df.columns and 'county' in df.columns and 'tract' in df.columns:
                if geojson_data['features']:
                    sample_geojson_geoid = None
                    for feature in geojson_data['features'][:5]:  # Check first 5 features
                        if 'properties' in feature and 'GEOID' in feature['properties']:
                            sample_geojson_geoid = feature['properties']['GEOID']
                            break
                    
                    if sample_geojson_geoid:
                        print(f"🔍 Sample GeoJSON GEOID: {sample_geojson_geoid} (length: {len(sample_geojson_geoid)})")
                        
                        # Create tract GEOID: state(2) + county(3) + tract(6)
                        df['geoid'] = (df['state'].astype(str).str.zfill(2) + 
                                     df['county'].astype(str).str.zfill(3) + 
                                     df['tract'].astype(str).str.zfill(6))
                        print(f"🔍 Created tract GEOIDs with 11-digit format")
                        
                        sample_geoids = df['geoid'].head(3).tolist()
                        print(f"🔍 Created tract GEOIDs: {sample_geoids}")
                    else:
                        print(f"⚠️  No GEOID found in GeoJSON for tracts")
                else:
                    print(f"⚠️  No GeoJSON features found for tract GEOID creation")
            
            # Filter GeoJSON to only include counties for the specific state (for geographies that actually fall back to county boundaries)
            # Note: Census tracts, congressional districts, and state legislative districts should NOT fall back to county boundaries - they have their own boundaries
            county_fallback_geographies = [
                "county", 
                "metropolitan statistical area/micropolitan statistical area",
                "block group",  # Block groups fall back to county boundaries
                "place",  # Places fall back to county boundaries
                "zip code tabulation area",  # ZCTA fall back to county boundaries
                "school district (unified)",  # School districts fall back to county boundaries
                "school district (elementary)",  # School districts fall back to county boundaries
                "school district (secondary)"  # School districts fall back to county boundaries
            ]
            
            if state_fips and geography_type in county_fallback_geographies:
                state_fips_str = str(state_fips).zfill(2)
                print(f"🔍 Filtering GeoJSON to state: {state_fips_str} for {geography_type}")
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
            
            # Create proper GEOID for counties and metropolitan areas
            # Also handle other geographies that fall back to county boundaries
            # Note: Census tracts and congressional districts are handled separately above and should NOT be processed here
            county_based_geographies = [
                "county", 
                "metropolitan statistical area/micropolitan statistical area",
                "block group",  # Block groups fall back to county boundaries
                "place",  # Places fall back to county boundaries
                "zip code tabulation area",  # ZCTA fall back to county boundaries
                "school district (unified)",  # School districts fall back to county boundaries
                "school district (elementary)",  # School districts fall back to county boundaries
                "school district (secondary)"  # School districts fall back to county boundaries
            ]
            
            if geography_type in county_based_geographies and 'state' in df.columns and 'county' in df.columns:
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
                    
                    # For metropolitan areas, we need to filter counties by metropolitan area membership
                    if geography_type == "metropolitan statistical area/micropolitan statistical area":
                        # Get the metropolitan area codes from the data
                        metro_codes = df['metropolitan statistical area/micropolitan statistical area'].unique().tolist()
                        print(f"🔍 Metropolitan area codes: {metro_codes[:5]}...")
                        
                        # Use our metropolitan area mapper to get proper county-to-metro mapping
                        print(f"🗺️  Using metropolitan area mapper for proper county filtering")
                        
                        # Create a new column mapping each county to its metropolitan area
                        if state_fips == "12":  # Florida
                            # Get all counties that belong to the requested metropolitan areas
                            target_counties = set()
                            for metro_code in metro_codes:
                                target_counties.update(metro_mapper.get_counties_for_metro(metro_code))
                            
                            print(f"🔍 Target counties for metro areas: {list(target_counties)[:10]}...")
                            
                            # Filter GeoJSON to only include counties in the target metropolitan areas
                            filtered_features = []
                            for feature in geojson_data['features']:
                                if 'properties' in feature and 'STATE' in feature['properties']:
                                    if str(feature['properties']['STATE']) == str(state_fips).zfill(2):
                                        if 'COUNTY' in feature['properties']:
                                            county_fips = str(feature['properties']['COUNTY']).zfill(3)
                                            if county_fips in target_counties:
                                                filtered_features.append(feature)
                            
                            if filtered_features:
                                geojson_data['features'] = filtered_features
                                print(f"✅ Filtered GeoJSON to {len(filtered_features)} counties in target metropolitan areas")
                                
                                # Create a mapping from county FIPS to metropolitan area for coloring
                                county_to_metro = {}
                                for metro_code in metro_codes:
                                    for county in metro_mapper.get_counties_for_metro(metro_code):
                                        county_to_metro[county] = metro_code
                                
                                # Add metropolitan area information to the DataFrame for proper coloring
                                df['county_fips'] = df['state'].astype(str).str.zfill(2) + df['county'].astype(str).str.zfill(3)
                                df['metro_area'] = df['county_fips'].map(county_to_metro)
                                
                                print(f"🔍 Created county-to-metro mapping for {len(county_to_metro)} counties")
                            else:
                                print(f"⚠️  No counties found for the specified metropolitan areas")
                        else:
                            print(f"⚠️  Metropolitan area mapping only available for Florida (FIPS 12)")
                        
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
            '01': (32.806671, -86.791130),  # Alabama
            '02': (61.370716, -152.404419), # Alaska
            '04': (33.729759, -111.431221), # Arizona
            '05': (34.969704, -92.373123),  # Arkansas
            '06': (36.7783, -119.4179),     # California
            '08': (39.059811, -105.311104), # Colorado
            '09': (41.597782, -72.755371),  # Connecticut
            '10': (39.318523, -75.507141),  # Delaware
            '11': (38.9072, -77.0369),      # Washington DC
            '12': (27.6648, -81.5158),      # Florida
            '13': (33.040619, -83.643074),  # Georgia
            '15': (21.094318, -157.498337), # Hawaii
            '16': (44.240459, -114.478828), # Idaho
            '17': (40.6331, -89.3985),      # Illinois
            '18': (39.849426, -86.258278),  # Indiana
            '19': (42.011539, -93.210526),  # Iowa
            '20': (38.526600, -96.726486),  # Kansas
            '21': (37.668140, -84.670067),  # Kentucky
            '22': (31.169546, -91.867805),  # Louisiana
            '23': (44.323535, -69.765261),  # Maine
            '24': (39.0458, -76.6413),      # Maryland
            '25': (42.230171, -71.530106),  # Massachusetts
            '26': (44.3148, -85.6024),      # Michigan
            '27': (46.729553, -94.685900),  # Minnesota
            '28': (32.741646, -89.678696),  # Mississippi
            '29': (38.456085, -92.288368),  # Missouri
            '30': (47.052952, -110.454353), # Montana
            '31': (41.125370, -98.268082),  # Nebraska
            '32': (38.313515, -117.055374), # Nevada
            '33': (43.452492, -71.563896),  # New Hampshire
            '34': (40.298904, -74.521011),  # New Jersey
            '35': (34.840515, -106.248482), # New Mexico
            '36': (40.7589, -73.9851),      # New York
            '37': (35.630066, -79.806419),  # North Carolina
            '38': (47.528912, -99.784012),  # North Dakota
            '39': (40.4173, -82.9071),      # Ohio
            '40': (35.565342, -96.928917),  # Oklahoma
            '41': (44.572021, -122.070938), # Oregon
            '42': (40.5908, -77.2098),      # Pennsylvania
            '44': (41.680893, -71.51178),   # Rhode Island
            '45': (33.856892, -80.945007),  # South Carolina
            '46': (44.299782, -99.438828),  # South Dakota
            '47': (35.747845, -86.692345),  # Tennessee
            '48': (31.9686, -99.9018),      # Texas
            '49': (40.150032, -111.862434), # Utah
            '50': (44.045876, -72.710686),  # Vermont
            '51': (37.7693, -78.1699),      # Virginia
            '53': (47.4009, -121.4905),     # Washington
            '54': (38.491226, -80.954453),  # West Virginia
            '55': (44.268543, -89.616508),  # Wisconsin
            '56': (42.755966, -107.302490), # Wyoming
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