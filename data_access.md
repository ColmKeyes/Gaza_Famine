# Satellite Data Access Implementation Guide

## Current Tile Request Handling

The tile requests shown in your logs are handled in the following locations:

### 1. API Endpoint (api_server.py)
- Route: `/api/tiles/<provider>/<int:z>/<int:x>/<int:y>`
- Function: `get_satellite_tile()`
- Handles all tile requests including Pleiades
- Example request: `GET /api/tiles/pleiades/13/4881/3337?date=2023-11-15`
- Current implementation:
  ```python
  @app.route('/api/tiles/<provider>/<int:z>/<int:x>/<int:y>')
  def get_satellite_tile(provider, z, x, y):
      try:
          date = request.args.get('date', '2023-11-15')
          # For Pleiades and other commercial providers
          tile_data = satellite_handler.generate_damage_assessment_tile(x, y, z, date, provider)
          return Response(tile_data, mimetype='image/png')
      except Exception as e:
          return jsonify({'error': str(e)}), 500
  ```

### 2. Satellite Imagery Handler (satellite_imagery_handler.py)
- Class: `SatelliteImageryHandler`
- Key methods:
  - `generate_damage_assessment_tile()`: Generates tile images
  - `get_pleiades_imagery()`: Retrieves Pleiades metadata
- Current implementation uses simulated data for demonstration

## Integrating Real Satellite Data Sources

### 1. NASA EarthData Integration

#### Implementation Steps:
1. Register at [NASA EarthData](https://earthdata.nasa.gov/)
2. Add credentials to `src/data/credentials.py`:
   ```python
   NASA_EARTHDATA_USER = 'your_username'
   NASA_EARTHDATA_PASS = 'your_password'
   ```
3. Create `nasa_earthdata_handler.py`:
   ```python
   import requests
   from src.data.credentials import NASA_EARTHDATA_USER, NASA_EARTHDATA_PASS
   
   class NASADataHandler:
       BASE_URL = "https://appeears.earthdatacloud.nasa.gov/api/"
       
       def get_tile(self, z, x, y, date, product="MOD13Q1"):
           # Authenticate
           session = requests.Session()
           session.auth = (NASA_EARTHDATA_USER, NASA_EARTHDATA_PASS)
           
           # Request tile data
           params = {
               'z': z,
               'x': x,
               'y': y,
               'date': date,
               'product': product
           }
           response = session.get(f"{self.BASE_URL}tile", params=params)
           return response.content
   ```

### 2. UP42 Integration for Pleiades Data

#### Implementation Steps:
1. Sign up at [UP42](https://up42.com/)
2. Add credentials to `src/data/credentials.py`:
   ```python
   UP42_API_KEY = 'your_api_key'
   UP42_PROJECT_ID = 'your_project_id'
   ```
3. Update `satellite_imagery_handler.py`:
   ```python
   import up42
   
   class SatelliteImageryHandler:
       def __init__(self):
           # Initialize UP42
           self.up42 = up42.initialize(
               project_id=credentials.UP42_PROJECT_ID,
               project_api_key=credentials.UP42_API_KEY
           )
           
       def get_real_pleiades_imagery(self, date, bbox):
           # Search Pleiades imagery
           search_params = {
               "datetime": f"{date}T00:00:00Z/{date}T23:59:59Z",
               "bbox": bbox,
               "collections": ["pleiades"]
           }
           results = self.up42.search(search_params=search_params)
           return results
   ```

### 3. General Integration Pattern

1. **Authentication**:
   - Store credentials in `src/data/credentials.py`
   - Import credentials in handler files

2. **API Client**:
   - Create dedicated handler classes for each provider
   - Implement methods for:
     - Searching imagery
     - Downloading tiles
     - Processing responses

3. **Caching**:
   - Implement tile caching to reduce API calls
   - Use local storage for frequently accessed tiles

4. **Error Handling**:
   - Add retry logic for failed requests
   - Implement rate limiting awareness

## Migration Plan to Real Data

### Phase 1: NASA EarthData Integration
1. Implement `nasa_earthdata_handler.py`
2. Modify `api_server.py` to use NASA handler for MODIS requests
3. Update tile generation to use real NDVI data

### Phase 2: UP42 Commercial Data
1. Implement UP42 authentication
2. Replace `get_pleiades_imagery()` with real API calls
3. Update `generate_damage_assessment_tile()` to use actual Pleiades tiles

### Phase 3: Hybrid Data Pipeline
```mermaid
graph TD
    A[Client Request] --> B{Provider}
    B -->|pleiades| C[UP42 Handler]
    B -->|modis| D[NASA Handler]
    B -->|sentinel| E[FreeSatelliteHandler]
    C --> F[Tile Generation]
    D --> F
    E --> F
    F --> G[Response]
```

## Key Files to Modify
1. `api_server.py`: Update routing to use real data handlers
2. `satellite_imagery_handler.py`: Implement commercial API integration
3. `free_satellite_handler.py`: Enhance with NASA integration
4. `src/data/credentials.py`: Add new credential fields
5. `configs/api_endpoints.yaml`: Add provider-specific endpoints

## Next Steps
1. Obtain API keys from NASA EarthData and UP42
2. Implement authentication flows
3. Start with small test areas to validate data quality
4. Gradually replace simulated data with real sources
5. Implement caching to optimize performance
