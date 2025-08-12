# Gaza Famine Mapping Project

A comprehensive geospatial analysis and visualization system to map and monitor the humanitarian crisis in Gaza using satellite data and ground truth information.

## Project Overview

This project aims to create an interactive web-based mapping platform that visualizes the ongoing famine and humanitarian crisis in Gaza since October 7th, 2023. The system integrates multiple satellite data sources including high-resolution optical imagery, SAR data, and humanitarian ground truth data to provide real-time insights into the crisis.

## Key Features

- **Multi-source Satellite Data Integration**: Maxar, Sentinel-1 SAR, Sentinel-2 optical, and other satellite sources
- **Interactive Web Interface**: User-friendly map interface for public access
- **Temporal Analysis**: Day-to-day comparison capabilities
- **Humanitarian Indicators**: Agricultural damage, infrastructure destruction, population displacement, food access points
- **Real-time Updates**: Automated data acquisition and processing pipeline
- **Data Export**: Downloadable reports and datasets for researchers and humanitarian organizations

## Data Sources

### Satellite Imagery
- **Maxar WorldView**: High-resolution optical imagery (0.3-0.5m resolution)
- **Sentinel-1**: C-band SAR data for all-weather monitoring
- **Sentinel-2**: Multispectral optical imagery (10m resolution)
- **Planet Labs**: Daily global imagery
- **MODIS**: Vegetation and fire monitoring

### Ground Truth Data
- UN OCHA humanitarian reports
- WHO health facility status
- WFP food distribution points
- UNRWA displacement data
- NGO field reports
- Crowdsourced information

## Technical Architecture

### Backend
- **Python 3.9+** with FastAPI for API services
- **PostGIS/PostgreSQL** for geospatial data storage
- **GDAL/Rasterio** for satellite data processing
- **Sentinel Hub API** for automated data acquisition
- **Docker** for containerized deployment

### Frontend
- **React** with TypeScript
- **Leaflet/MapBox GL JS** for interactive mapping
- **Chart.js** for temporal visualizations
- **Material-UI** for responsive design

### Data Processing
- **Google Earth Engine** for large-scale analysis
- **SNAP/snappy** for SAR processing
- **OpenCV** for change detection
- **Scikit-learn** for classification algorithms

## Installation and Setup

```bash
# Clone the repository
git clone <repository-url>
cd gaza_famine_mapping

# Set up Python environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up database
docker-compose up -d postgres
python scripts/setup_database.py

# Install frontend dependencies
cd frontend
npm install
npm start

# Start backend services
cd ../backend
uvicorn main:app --reload
```

## Usage

### Quick Start
```bash
# Start the API server
python api_server.py

# Access the web interface in your browser:
# Primary dashboard: http://localhost:5000
# Enhanced view: http://localhost:5000/enhanced
# Real-time satellite: http://localhost:5000/real
```

### Detailed Workflow
1. **Data Acquisition**: Configure API keys and run data collection scripts
2. **Processing**: Execute analysis pipelines for change detection and indicator mapping
3. **Visualization**: Access the web interfaces at the URLs above
4. **Export**: Generate reports and download datasets through the API

## Contributing

This is a humanitarian project. Contributions are welcome from researchers, developers, and humanitarian organizations. Please see CONTRIBUTING.md for guidelines.

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Disclaimer

This project is developed for humanitarian and research purposes. All data and analysis should be verified with official sources before use in operational decisions.
