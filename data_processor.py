#!/usr/bin/env python3
"""
Gaza Famine Mapping - Data Processing Module
Handles satellite data acquisition and processing for humanitarian monitoring
"""

import json
import requests
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, List, Tuple
import os

class GazaDataProcessor:
    """Main class for processing Gaza humanitarian crisis data"""
    
    def __init__(self):
        self.gaza_bounds = {
            'north': 31.590,
            'south': 31.217, 
            'east': 34.526,
            'west': 34.268
        }
        
        # Sample humanitarian data points
        self.sample_data = {
            'infrastructure_damage': [
                {'lat': 31.5, 'lng': 34.45, 'damage_level': 0.9, 'type': 'hospital', 'name': 'Gaza City Hospital', 'date': '2023-10-15'},
                {'lat': 31.35, 'lng': 34.42, 'damage_level': 0.6, 'type': 'school', 'name': 'School Complex', 'date': '2023-10-20'},
                {'lat': 31.25, 'lng': 34.38, 'damage_level': 0.95, 'type': 'water', 'name': 'Water Treatment Plant', 'date': '2023-11-02'},
                {'lat': 31.48, 'lng': 34.41, 'damage_level': 0.8, 'type': 'residential', 'name': 'Residential Block A', 'date': '2023-10-25'},
                {'lat': 31.32, 'lng': 34.39, 'damage_level': 0.7, 'type': 'mosque', 'name': 'Community Mosque', 'date': '2023-11-08'}
            ],
            'displacement_camps': [
                {'lat': 31.45, 'lng': 34.40, 'population': 15000, 'name': 'Refugee Camp A', 'date': '2023-10-12', 'conditions': 'overcrowded'},
                {'lat': 31.30, 'lng': 34.35, 'population': 8500, 'name': 'Temporary Shelter B', 'date': '2023-10-25', 'conditions': 'basic'},
                {'lat': 31.52, 'lng': 34.43, 'population': 12000, 'name': 'Emergency Camp C', 'date': '2023-11-01', 'conditions': 'critical'},
                {'lat': 31.28, 'lng': 34.37, 'population': 6800, 'name': 'Family Shelter D', 'date': '2023-11-15', 'conditions': 'basic'}
            ],
            'medical_facilities': [
                {'lat': 31.52, 'lng': 34.44, 'status': 'damaged', 'name': 'Al-Shifa Hospital', 'date': '2023-11-10', 'capacity': 0.2},
                {'lat': 31.28, 'lng': 34.39, 'status': 'operational', 'name': 'Field Hospital', 'date': '2023-12-01', 'capacity': 0.8},
                {'lat': 31.42, 'lng': 34.41, 'status': 'partially_operational', 'name': 'Gaza European Hospital', 'date': '2023-10-30', 'capacity': 0.4},
                {'lat': 31.38, 'lng': 34.43, 'status': 'destroyed', 'name': 'Local Clinic', 'date': '2023-10-18', 'capacity': 0.0}
            ],
            'food_distribution': [
                {'lat': 31.46, 'lng': 34.42, 'type': 'UN_distribution', 'name': 'UN Food Center', 'date': '2023-12-01', 'daily_capacity': 5000},
                {'lat': 31.33, 'lng': 34.38, 'type': 'NGO_kitchen', 'name': 'Community Kitchen', 'date': '2023-11-20', 'daily_capacity': 1200},
                {'lat': 31.51, 'lng': 34.45, 'type': 'emergency_aid', 'name': 'Emergency Aid Point', 'date': '2023-11-05', 'daily_capacity': 800}
            ],
            'agricultural_areas': [
                {'lat': 31.40, 'lng': 34.30, 'crop_loss': 0.85, 'area_hectares': 150, 'type': 'olive_groves', 'date': '2023-10-20'},
                {'lat': 31.35, 'lng': 34.32, 'crop_loss': 0.92, 'area_hectares': 200, 'type': 'vegetable_farms', 'date': '2023-10-15'},
                {'lat': 31.25, 'lng': 34.35, 'crop_loss': 0.78, 'area_hectares': 120, 'type': 'citrus_orchards', 'date': '2023-11-01'}
            ]
        }
    
    def generate_temporal_data(self, start_date: str = "2023-10-07", end_date: str = "2024-01-10") -> Dict:
        """Generate temporal progression of crisis indicators"""
        
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Generate daily data points
        dates = []
        damaged_buildings = []
        displaced_population = []
        medical_facilities_hit = []
        agricultural_loss = []
        
        current_date = start
        base_damage = 0
        base_displaced = 0
        base_medical = 0
        base_agricultural = 0.1
        
        while current_date <= end:
            dates.append(current_date.strftime("%Y-%m-%d"))
            
            # Simulate escalating crisis with some randomness
            days_since_start = (current_date - start).days
            
            # Exponential growth with some leveling off
            damage_factor = min(1.0, days_since_start / 90.0)
            
            damaged_buildings.append(int(base_damage + (18500 * damage_factor) + np.random.normal(0, 100)))
            displaced_population.append(int(base_displaced + (1900000 * damage_factor) + np.random.normal(0, 5000)))
            medical_facilities_hit.append(int(base_medical + (130 * damage_factor) + np.random.normal(0, 2)))
            agricultural_loss.append(min(0.95, base_agricultural + (0.85 * damage_factor) + np.random.normal(0, 0.02)))
            
            current_date += timedelta(days=1)
        
        return {
            'dates': dates,
            'damaged_buildings': damaged_buildings,
            'displaced_population': displaced_population,
            'medical_facilities_hit': medical_facilities_hit,
            'agricultural_loss': agricultural_loss
        }
    
    def simulate_satellite_analysis(self, lat: float, lng: float, date: str) -> Dict:
        """Simulate satellite image analysis for a specific location and date"""
        
        # Simulate different types of analysis
        analysis_results = {
            'coordinates': {'lat': lat, 'lng': lng},
            'analysis_date': date,
            'change_detection': {
                'building_damage_probability': np.random.uniform(0.3, 0.95),
                'vegetation_loss': np.random.uniform(0.1, 0.8),
                'infrastructure_change': np.random.uniform(0.2, 0.9)
            },
            'sar_coherence': {
                'coherence_loss': np.random.uniform(0.4, 0.9),
                'surface_roughness_change': np.random.uniform(0.2, 0.7)
            },
            'optical_analysis': {
                'ndvi_change': np.random.uniform(-0.6, -0.1),
                'built_up_area_change': np.random.uniform(-0.8, -0.2),
                'burn_scar_probability': np.random.uniform(0.1, 0.7)
            }
        }
        
        return analysis_results
    
    def get_humanitarian_indicators(self, date_filter: str = None) -> Dict:
        """Get current humanitarian indicators with optional date filtering"""
        
        indicators = {
            'total_damaged_buildings': 18500,
            'total_displaced': 1900000,
            'medical_facilities_damaged': 130,
            'agricultural_loss_percentage': 65,
            'food_insecurity_level': 'catastrophic',
            'water_access_percentage': 15,
            'electricity_access_percentage': 5,
            'last_updated': datetime.now().isoformat()
        }
        
        # Add breakdown by category
        indicators['breakdown'] = {
            'infrastructure': {
                'hospitals': 35,
                'schools': 280,
                'mosques': 150,
                'residential_buildings': 17500,
                'water_facilities': 15
            },
            'displacement': {
                'refugee_camps': 12,
                'temporary_shelters': 45,
                'host_families': 150000,
                'unrwa_facilities': 150
            }
        }
        
        return indicators
    
    def export_geojson(self, data_type: str = 'all') -> Dict:
        """Export data as GeoJSON for web mapping"""
        
        features = []
        
        if data_type in ['all', 'infrastructure']:
            for point in self.sample_data['infrastructure_damage']:
                feature = {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [point['lng'], point['lat']]
                    },
                    'properties': {
                        'type': 'infrastructure_damage',
                        'name': point['name'],
                        'damage_level': point['damage_level'],
                        'facility_type': point['type'],
                        'date': point['date']
                    }
                }
                features.append(feature)
        
        if data_type in ['all', 'displacement']:
            for point in self.sample_data['displacement_camps']:
                feature = {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [point['lng'], point['lat']]
                    },
                    'properties': {
                        'type': 'displacement_camp',
                        'name': point['name'],
                        'population': point['population'],
                        'conditions': point['conditions'],
                        'date': point['date']
                    }
                }
                features.append(feature)
        
        if data_type in ['all', 'medical']:
            for point in self.sample_data['medical_facilities']:
                feature = {
                    'type': 'Feature',
                    'geometry': {
                        'type': 'Point',
                        'coordinates': [point['lng'], point['lat']]
                    },
                    'properties': {
                        'type': 'medical_facility',
                        'name': point['name'],
                        'status': point['status'],
                        'capacity': point['capacity'],
                        'date': point['date']
                    }
                }
                features.append(feature)
        
        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        return geojson
    
    def save_data_files(self, output_dir: str = 'data'):
        """Save processed data to JSON files"""
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save temporal data
        temporal_data = self.generate_temporal_data()
        with open(f'{output_dir}/temporal_data.json', 'w') as f:
            json.dump(temporal_data, f, indent=2)
        
        # Save humanitarian indicators
        indicators = self.get_humanitarian_indicators()
        with open(f'{output_dir}/humanitarian_indicators.json', 'w') as f:
            json.dump(indicators, f, indent=2)
        
        # Save GeoJSON data
        geojson_data = self.export_geojson()
        with open(f'{output_dir}/gaza_crisis_data.geojson', 'w') as f:
            json.dump(geojson_data, f, indent=2)
        
        print(f"Data files saved to {output_dir}/ directory")
        print(f"- temporal_data.json: {len(temporal_data['dates'])} daily records")
        print(f"- humanitarian_indicators.json: Current crisis statistics")
        print(f"- gaza_crisis_data.geojson: {len(geojson_data['features'])} geographic features")

def main():
    """Main function to demonstrate data processing capabilities"""
    
    print("Gaza Famine Mapping - Data Processor")
    print("=" * 50)
    
    processor = GazaDataProcessor()
    
    # Generate and save data files
    processor.save_data_files()
    
    # Show sample analysis
    print("\nSample Satellite Analysis:")
    sample_analysis = processor.simulate_satellite_analysis(31.5, 34.45, "2023-11-15")
    print(f"Location: {sample_analysis['coordinates']}")
    print(f"Building Damage Probability: {sample_analysis['change_detection']['building_damage_probability']:.2f}")
    print(f"Vegetation Loss: {sample_analysis['change_detection']['vegetation_loss']:.2f}")
    
    # Show current indicators
    print("\nCurrent Humanitarian Indicators:")
    indicators = processor.get_humanitarian_indicators()
    print(f"Damaged Buildings: {indicators['total_damaged_buildings']:,}")
    print(f"Displaced Population: {indicators['total_displaced']:,}")
    print(f"Medical Facilities Damaged: {indicators['medical_facilities_damaged']}")
    print(f"Agricultural Loss: {indicators['agricultural_loss_percentage']}%")

if __name__ == "__main__":
    main()
