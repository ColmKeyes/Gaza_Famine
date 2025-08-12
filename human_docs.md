# Human Interaction Guide: Gaza Famine Mapping Project

## Quick Start

```bash
# Start the API server
python api_server.py

# Access the web interface in your browser:
# Primary dashboard: http://localhost:5000
# Enhanced view: http://localhost:5000/enhanced
# Real-time satellite: http://localhost:5000/real
```

This documentation explains how builders/developers interact with the codebase, focusing on project structure, satellite data integration, and maintenance workflows.

## 1. Project Structure Summary

Key locations in the project:

- **`api_server.py`**: Main API entry point (FastAPI implementation)
- **`data_processor.py`**: Core data processing pipeline
- **Satellite handlers**:
  - `free_satellite_handler.py`: Access to open-source satellite data (Sentinel, MODIS)
  - `real_satellite_integration.py`: Integration with commercial providers (Maxar, Planet Labs)
  - `satellite_imagery_handler.py`: Common utilities for all satellite data
- **Web interfaces**:
  - `index.html`: Primary visualization dashboard
  - `index_enhanced.html`: Advanced analysis view
  - `index_real_satellite.html`: Real-time satellite imagery view
- **Configuration**:
  - `configs/`: API keys and service configurations
  - `src/data/credentials.py`: Sensitive access credentials
- **Data storage**:
  - `data/`: Contains GeoJSON, JSON, and temporal datasets
  - Sample files: `gaza_crisis_data.geojson`, `humanitarian_indicators.json`
- **ML components**:
  - `src/models/building_damage_unet.py`: Deep learning model for damage assessment
- **Documentation**:
  - `DEMO_GUIDE.md`: Demonstration instructions
  - `README.md`: Project overview
  - `docs/`: Additional documentation resources

## 2. Satellite Data Interaction

The system interacts with satellite data through:

### Data Acquisition
- **Free sources**: Accessed via `free_satellite_handler.py` using:
  - Sentinel Hub API
  - Earth Engine API
  - NASA's MODIS API
- **Commercial sources**: Integrated via `real_satellite_integration.py`:
  - Maxar SecureWatch
  - Planet Labs API
- **Authentication**: Credentials stored in `src/data/credentials.py`

### Data Processing Pipeline
1. Raw data ingested via handlers
2. Processed through `data_processor.py`:
   - Georeferencing and projection alignment
   - Atmospheric correction
   - Temporal stacking
3. Feature extraction:
   - NDVI for vegetation
   - Building damage assessment
   - Displacement tracking
4. Output stored as:
   - Processed imagery (GeoTIFF)
   - Humanitarian indicators (JSON)
   - Temporal datasets

### Key Configuration Points
- Update API endpoints in `configs/api_endpoints.yaml`
- Modify processing parameters in `data_processor.py`
- Add new data sources by extending base handlers

## 3. Builder Interaction Guide

As a builder/maintainer, you'll primarily interact with:

### Setup & Configuration
1. **Environment setup**:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Credential management**:
   - Update `src/data/credentials.py` with service keys
   - Never commit credentials to version control

### Daily Operations
- **Data acquisition**:
  ```bash
  python free_satellite_handler.py  # For open data
  python real_satellite_integration.py  # For commercial data
  ```
  
- **Processing pipeline**:
  ```bash
  python data_processor.py --date=2025-08-11  # Process specific date
  ```
  
- **API server**:
  ```bash
  python api_server.py  # Development mode (runs on port 5000)
  ```

### Maintenance Tasks
- **Adding new indicators**:
  1. Extend `data_processor.py` with new calculation methods
  2. Update `humanitarian_indicators.json` schema
  3. Modify frontend to visualize new indicators

- **Updating models**:
  1. Modify UNET architecture in `src/models/building_damage_unet.py`
  2. Retrain using notebooks in `notebooks/`
  3. Validate with tests in `tests/`

- **Troubleshooting**:
  - Check `logs/` directory for error details
  - Verify satellite handler connectivity using:
    ```python
    from src.data.credentials import validate_apis
    validate_apis()
    ```
  - If web interface doesn't load:
    - Confirm API server is running: `python api_server.py`
    - Access directly: http://localhost:5000
    - Check for port conflicts (other services using port 5000)

## 4. Contribution Workflow
1. Create feature branches from `main`
2. Add tests for new functionality
3. Update documentation (especially `DEMO_GUIDE.md`)
4. Submit pull requests for review
5. Deploy using Docker containers (see `scripts/deploy.sh`)
