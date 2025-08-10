#!/usr/bin/env python3
"""
Gaza Famine Mapping - Simple API Server
Serves humanitarian crisis data via REST API
"""

from flask import Flask, jsonify, send_from_directory, request, Response
from flask_cors import CORS
import json
import os
from data_processor import GazaDataProcessor
from satellite_imagery_handler import SatelliteImageryHandler
from free_satellite_handler import FreeSatelliteHandler

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize data processor and satellite handlers
processor = GazaDataProcessor()
satellite_handler = SatelliteImageryHandler()
free_satellite_handler = FreeSatelliteHandler()

@app.route('/')
def index():
    """Serve the main webpage"""
    return send_from_directory('.', 'index.html')

@app.route('/enhanced')
def enhanced():
    """Serve the enhanced high-resolution imagery webpage"""
    return send_from_directory('.', 'index_enhanced.html')

@app.route('/real')
def real_satellite():
    """Serve the real satellite imagery webpage"""
    return send_from_directory('.', 'index_real_satellite.html')

@app.route('/api/humanitarian-indicators')
def get_humanitarian_indicators():
    """Get current humanitarian indicators"""
    try:
        indicators = processor.get_humanitarian_indicators()
        return jsonify(indicators)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/temporal-data')
def get_temporal_data():
    """Get temporal progression data"""
    try:
        start_date = request.args.get('start_date', '2023-10-07')
        end_date = request.args.get('end_date', '2024-01-10')
        
        temporal_data = processor.generate_temporal_data(start_date, end_date)
        return jsonify(temporal_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/geojson')
def get_geojson_data():
    """Get GeoJSON data for mapping"""
    try:
        data_type = request.args.get('type', 'all')
        geojson_data = processor.export_geojson(data_type)
        return jsonify(geojson_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/satellite-analysis')
def get_satellite_analysis():
    """Get satellite analysis for specific coordinates"""
    try:
        lat = float(request.args.get('lat', 31.5))
        lng = float(request.args.get('lng', 34.45))
        date = request.args.get('date', '2023-11-15')
        
        analysis = processor.simulate_satellite_analysis(lat, lng, date)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/crisis-stats')
def get_crisis_stats():
    """Get real-time crisis statistics"""
    try:
        # Load from saved data files if they exist
        stats = {
            'damaged_buildings': 18500,
            'displaced_population': 1900000,
            'medical_facilities_hit': 130,
            'agricultural_loss': 65,
            'last_updated': '2024-01-10T12:00:00Z'
        }
        
        # Try to load from data files
        try:
            with open('data/humanitarian_indicators.json', 'r') as f:
                data = json.load(f)
                stats.update({
                    'damaged_buildings': data['total_damaged_buildings'],
                    'displaced_population': data['total_displaced'],
                    'medical_facilities_hit': data['medical_facilities_damaged'],
                    'agricultural_loss': data['agricultural_loss_percentage'],
                    'last_updated': data['last_updated']
                })
        except FileNotFoundError:
            pass
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'Gaza Famine Mapping API'})

@app.route('/api/tiles/<provider>/<int:z>/<int:x>/<int:y>')
def get_satellite_tile(provider, z, x, y):
    """Serve satellite imagery tiles"""
    try:
        date = request.args.get('date', '2023-11-15')
        
        # Check if it's a free satellite provider
        if provider in ['sentinel2', 'landsat8', 'modis']:
            if provider == 'sentinel2':
                tile_data = free_satellite_handler.generate_sentinel2_tile(x, y, z, date)
            elif provider == 'landsat8':
                tile_data = free_satellite_handler.generate_landsat_tile(x, y, z, date)
            elif provider == 'modis':
                tile_data = free_satellite_handler.generate_modis_tile(x, y, z, date)
        else:
            # Use commercial satellite handler
            tile_data = satellite_handler.generate_damage_assessment_tile(x, y, z, date, provider)
        
        return Response(tile_data, mimetype='image/png')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/satellite/pleiades')
def get_pleiades_imagery():
    """Get Pléiades imagery metadata"""
    try:
        date = request.args.get('date', '2023-11-15')
        west = float(request.args.get('west', 34.268))
        south = float(request.args.get('south', 31.217))
        east = float(request.args.get('east', 34.526))
        north = float(request.args.get('north', 31.590))
        
        bbox = (west, south, east, north)
        imagery = satellite_handler.get_pleiades_imagery(date, bbox)
        
        return jsonify(imagery)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/change-detection')
def get_change_detection():
    """Perform change detection analysis"""
    try:
        before_date = request.args.get('before_date', '2023-10-06')
        after_date = request.args.get('after_date', '2023-11-15')
        west = float(request.args.get('west', 34.268))
        south = float(request.args.get('south', 31.217))
        east = float(request.args.get('east', 34.526))
        north = float(request.args.get('north', 31.590))
        
        bbox = (west, south, east, north)
        analysis = satellite_handler.analyze_change_detection(before_date, after_date, bbox)
        
        return jsonify(analysis)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/temporal-series')
def get_temporal_series():
    """Get temporal imagery series"""
    try:
        start_date = request.args.get('start_date', '2023-10-07')
        end_date = request.args.get('end_date', '2024-01-10')
        interval_days = int(request.args.get('interval_days', 7))
        west = float(request.args.get('west', 34.268))
        south = float(request.args.get('south', 31.217))
        east = float(request.args.get('east', 34.526))
        north = float(request.args.get('north', 31.590))
        
        bbox = (west, south, east, north)
        series = satellite_handler.get_temporal_imagery_series(bbox, start_date, end_date, interval_days)
        
        return jsonify({'series': series, 'count': len(series)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/satellite/<provider>')
def get_satellite_metadata(provider):
    """Get satellite metadata for any provider"""
    try:
        date = request.args.get('date', '2023-11-15')
        west = float(request.args.get('west', 34.268))
        south = float(request.args.get('south', 31.217))
        east = float(request.args.get('east', 34.526))
        north = float(request.args.get('north', 31.590))
        
        bbox = (west, south, east, north)
        
        if provider in ['sentinel2', 'landsat8', 'modis']:
            metadata = free_satellite_handler.get_free_imagery_metadata(provider, date, bbox)
        else:
            metadata = satellite_handler.get_pleiades_imagery(date, bbox)
        
        return jsonify(metadata)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/spectral-indices')
def get_spectral_indices():
    """Calculate spectral indices for damage assessment"""
    try:
        provider = request.args.get('provider', 'sentinel2')
        date = request.args.get('date', '2023-11-15')
        west = float(request.args.get('west', 34.268))
        south = float(request.args.get('south', 31.217))
        east = float(request.args.get('east', 34.526))
        north = float(request.args.get('north', 31.590))
        
        bbox = (west, south, east, north)
        indices = free_satellite_handler.calculate_indices(provider, date, bbox)
        
        return jsonify(indices)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Gaza Famine Mapping API Server...")
    print("Access the web interface at: http://localhost:5000")
    print("API endpoints available at: http://localhost:5000/api/")
    
    # Ensure data directory exists and generate initial data
    if not os.path.exists('data'):
        print("Generating initial data files...")
        processor.save_data_files()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
