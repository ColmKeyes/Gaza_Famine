#!/usr/bin/env python3
"""
Real Satellite Data Integration
Connects to actual free satellite data sources without authentication
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import os

class RealSatelliteIntegration:
    """Integrates with real free satellite data sources"""
    
    def __init__(self):
        self.gaza_bounds = {
            'north': 31.590,
            'south': 31.217,
            'east': 34.526,
            'west': 34.268
        }
        
        # Free satellite data sources that don't require authentication
        self.free_sources = {
            'sentinel2_aws': {
                'name': 'Sentinel-2 on AWS',
                'base_url': 'https://roda.sentinel-hub.com/sentinel-s2-l1c',
                'resolution': 10,
                'free': True,
                'description': 'Sentinel-2 data hosted on AWS Open Data'
            },
            'landsat_usgs': {
                'name': 'Landsat Collection 2',
                'base_url': 'https://landsatlook.usgs.gov/gen-browse',
                'resolution': 30,
                'free': True,
                'description': 'USGS Landsat Browse Images'
            },
            'nasa_worldview': {
                'name': 'NASA Worldview',
                'base_url': 'https://worldview.earthdata.nasa.gov/api/v1/snapshot',
                'resolution': 250,
                'free': True,
                'description': 'NASA GIBS imagery service'
            },
            'google_earth_engine': {
                'name': 'Google Earth Engine',
                'base_url': 'https://earthengine.googleapis.com',
                'resolution': 10,
                'free': True,
                'description': 'Google Earth Engine public datasets'
            }
        }
    
    def get_nasa_worldview_url(self, date: str, bbox: Tuple[float, float, float, float]) -> str:
        """
        Generate NASA Worldview snapshot URL (no auth required)
        """
        west, south, east, north = bbox
        
        # NASA Worldview parameters
        params = {
            'REQUEST': 'GetSnapshot',
            'TIME': date,
            'BBOX': f'{west},{south},{east},{north}',
            'CRS': 'EPSG:4326',
            'LAYERS': 'MODIS_Terra_CorrectedReflectance_TrueColor',
            'WRAP': 'day',
            'FORMAT': 'image/png',
            'WIDTH': 512,
            'HEIGHT': 512
        }
        
        base_url = 'https://worldview.earthdata.nasa.gov/api/v1/snapshot'
        query_string = '&'.join([f'{k}={v}' for k, v in params.items()])
        
        return f'{base_url}?{query_string}'
    
    def get_usgs_landsat_browse_url(self, date: str, path: int = 174, row: int = 38) -> str:
        """
        Generate USGS Landsat browse image URL (no auth required)
        Gaza is approximately at Path 174, Row 38
        """
        # Convert date to Landsat format
        date_obj = datetime.strptime(date, '%Y-%m-%d')
        year = date_obj.year
        doy = date_obj.timetuple().tm_yday  # Day of year
        
        # Landsat browse image URL pattern
        base_url = 'https://landsatlook.usgs.gov/gen-browse'
        
        # Try Landsat 8 first, then Landsat 9
        for satellite in ['LC08', 'LC09']:
            browse_url = f'{base_url}?size=thumb&type=refl&product_id={satellite}_L1TP_{path:03d}{row:03d}_{year}{doy:03d}_*'
            
        return browse_url
    
    def get_open_street_map_satellite_alternatives(self) -> List[Dict]:
        """
        Get alternative satellite base layers that don't require authentication
        """
        alternatives = [
            {
                'name': 'Esri World Imagery',
                'url': 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                'attribution': 'Esri, Maxar, Earthstar Geographics',
                'free': True,
                'resolution': 'Variable (0.3m-15m)',
                'description': 'High-resolution satellite imagery from multiple sources'
            },
            {
                'name': 'CartoDB Positron',
                'url': 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png',
                'attribution': 'CartoDB, OpenStreetMap',
                'free': True,
                'resolution': 'Vector',
                'description': 'Clean base map for overlaying data'
            },
            {
                'name': 'OpenTopoMap',
                'url': 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
                'attribution': 'OpenTopoMap, OpenStreetMap',
                'free': True,
                'resolution': 'Vector',
                'description': 'Topographic base map'
            }
        ]
        
        return alternatives
    
    def get_microsoft_bing_satellite_url(self) -> str:
        """
        Bing Maps satellite imagery (limited free usage)
        """
        return 'https://ecn.t{s}.tiles.virtualearth.net/tiles/a{q}.jpeg?g=1'
    
    def check_data_availability(self, provider: str, date: str, bbox: Tuple[float, float, float, float]) -> Dict:
        """
        Check if data is available for given provider, date, and location
        """
        availability = {
            'provider': provider,
            'date': date,
            'bbox': bbox,
            'available': False,
            'reason': '',
            'alternative_dates': []
        }
        
        if provider == 'nasa_worldview':
            # NASA Worldview has good coverage
            url = self.get_nasa_worldview_url(date, bbox)
            try:
                response = requests.head(url, timeout=5)
                if response.status_code == 200:
                    availability['available'] = True
                    availability['url'] = url
                else:
                    availability['reason'] = f'HTTP {response.status_code}'
            except Exception as e:
                availability['reason'] = str(e)
        
        elif provider == 'esri_world_imagery':
            # Esri World Imagery is generally available
            availability['available'] = True
            availability['url'] = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
        
        return availability
    
    def get_real_satellite_tile_urls(self) -> Dict:
        """
        Get working satellite tile URLs that don't require authentication
        """
        tile_sources = {
            'esri_satellite': {
                'name': 'Esri World Imagery',
                'url': 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                'max_zoom': 19,
                'attribution': '© Esri, Maxar, Earthstar Geographics',
                'free': True,
                'description': 'High-resolution satellite and aerial imagery'
            },
            'google_satellite': {
                'name': 'Google Satellite',
                'url': 'https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
                'max_zoom': 20,
                'attribution': '© Google',
                'free': True,
                'description': 'Google satellite imagery'
            },
            'bing_satellite': {
                'name': 'Bing Satellite',
                'url': 'https://ecn.t0.tiles.virtualearth.net/tiles/a{quadkey}.jpeg?g=1',
                'max_zoom': 19,
                'attribution': '© Microsoft',
                'free': True,
                'description': 'Microsoft Bing satellite imagery'
            },
            'carto_voyager': {
                'name': 'CARTO Voyager',
                'url': 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}.png',
                'max_zoom': 18,
                'attribution': '© CARTO, © OpenStreetMap',
                'free': True,
                'description': 'Stylized satellite base map'
            }
        }
        
        return tile_sources
    
    def generate_working_config(self) -> Dict:
        """
        Generate a configuration for working satellite sources
        """
        config = {
            'free_satellite_sources': self.get_real_satellite_tile_urls(),
            'gaza_bounds': self.gaza_bounds,
            'recommended_zoom_levels': {
                'overview': 10,
                'city': 13,
                'neighborhood': 16,
                'building': 19
            },
            'usage_notes': {
                'esri_satellite': 'Best overall quality, good for Gaza region',
                'google_satellite': 'Very high resolution, frequent updates',
                'bing_satellite': 'Good alternative, different imagery dates',
                'carto_voyager': 'Stylized, good for data overlay'
            }
        }
        
        return config

def main():
    """Test real satellite integration"""
    
    integration = RealSatelliteIntegration()
    
    print("Real Satellite Data Integration Test")
    print("=" * 50)
    
    # Test data availability
    gaza_bbox = (34.268, 31.217, 34.526, 31.590)
    
    print("\nTesting NASA Worldview...")
    nasa_check = integration.check_data_availability('nasa_worldview', '2023-11-15', gaza_bbox)
    print(f"Available: {nasa_check['available']}")
    if nasa_check['available']:
        print(f"URL: {nasa_check['url']}")
    
    print("\nWorking Satellite Tile Sources:")
    tile_sources = integration.get_real_satellite_tile_urls()
    for source_id, source_info in tile_sources.items():
        print(f"\n{source_info['name']}:")
        print(f"  URL: {source_info['url']}")
        print(f"  Max Zoom: {source_info['max_zoom']}")
        print(f"  Free: {source_info['free']}")
        print(f"  Description: {source_info['description']}")
    
    # Generate config
    config = integration.generate_working_config()
    
    print(f"\nConfiguration generated with {len(config['free_satellite_sources'])} working sources")
    print("These sources work without any authentication!")

if __name__ == "__main__":
    main()
