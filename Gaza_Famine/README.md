# Gaza Famine - AI-Powered Damage Assessment

## Overview

This project uses deep learning models and satellite imagery to assess and map damage in Gaza, focusing on:
- Building damage detection
- Agricultural land loss mapping
- Infrastructure impact analysis
- Temporal change detection

## Project Structure

```
Gaza_Famine/
├── models/                    # Deep learning models
│   ├── building_damage/       # Building damage detection models
│   ├── land_classification/   # Land use classification
│   └── change_detection/      # Temporal change analysis
├── data/                      # Data storage
│   ├── satellite_imagery/     # Raw satellite images
│   ├── annotations/           # Training annotations
│   └── processed/             # Processed datasets
├── src/                       # Source code
│   ├── preprocessing/         # Data preprocessing
│   ├── training/              # Model training scripts
│   ├── inference/             # Inference pipeline
│   └── visualization/         # Results visualization
├── notebooks/                 # Jupyter notebooks
├── web/                       # Web interface
└── docs/                      # Documentation

```

## Deep Learning Models

### 1. Building Damage Detection

**Model Architecture**: U-Net with ResNet50 backbone
- **Input**: High-resolution satellite imagery (pre/post event)
- **Output**: Segmentation masks showing:
  - Undamaged buildings
  - Partially damaged buildings
  - Completely destroyed buildings
  - Rubble/debris

**Training Data Sources**:
- xBD Dataset (xView2 Challenge)
- SpaceNet Building Detection
- Custom annotated Gaza imagery

### 2. Agricultural Land Loss

**Model Architecture**: DeepLabV3+ with EfficientNet backbone
- **Input**: Multispectral satellite imagery
- **Output**: Land classification maps showing:
  - Active agricultural land
  - Abandoned/damaged farmland
  - Urban areas
  - Water bodies

### 3. Change Detection

**Model Architecture**: Siamese Network with attention mechanism
- **Input**: Bi-temporal satellite image pairs
- **Output**: Change probability maps

## Data Pipeline

### Satellite Imagery Sources
1. **Free/Open Access**:
   - Sentinel-2 (10m resolution, multispectral)
   - Landsat 8/9 (30m resolution)
   - MODIS (250m resolution, daily)

2. **Commercial (if available)**:
   - Maxar WorldView (30cm resolution)
   - Planet SkySat (50cm resolution)
   - Airbus Pléiades (50cm resolution)

### Preprocessing Steps
1. Cloud masking and atmospheric correction
2. Image co-registration and orthorectification
3. Temporal alignment
4. Tile generation (256x256, 512x512 patches)
5. Data augmentation

## Implementation Plan

### Phase 1: Infrastructure Setup (Week 1)
- [ ] Set up GPU environment (CUDA, cuDNN)
- [ ] Install deep learning frameworks (PyTorch/TensorFlow)
- [ ] Create data pipeline architecture
- [ ] Set up MLflow for experiment tracking

### Phase 2: Data Collection & Preparation (Week 2-3)
- [ ] Download historical Sentinel-2 imagery
- [ ] Collect ground truth data
- [ ] Create annotation tools
- [ ] Build preprocessing pipeline

### Phase 3: Model Development (Week 4-6)
- [ ] Implement U-Net for building damage
- [ ] Train initial models
- [ ] Implement evaluation metrics
- [ ] Fine-tune on Gaza-specific data

### Phase 4: Deployment (Week 7-8)
- [ ] Create inference API
- [ ] Integrate with web interface
- [ ] Add real-time processing
- [ ] Deploy to cloud platform

## Technical Requirements

### Hardware
- GPU: NVIDIA GPU with 8GB+ VRAM (RTX 3070 or better)
- RAM: 32GB minimum
- Storage: 500GB+ for imagery data

### Software
```
python>=3.8
pytorch>=2.0
torchvision>=0.15
segmentation-models-pytorch
rasterio
geopandas
scikit-learn
opencv-python
albumentations
mlflow
tensorboard
```

## Model Training

### Building Damage Detection
```python
# Example training command
python train_building_damage.py \
    --data_path ./data/processed/buildings \
    --model unet_resnet50 \
    --epochs 100 \
    --batch_size 16 \
    --learning_rate 0.001 \
    --augmentation heavy
```

### Evaluation Metrics
- IoU (Intersection over Union)
- F1 Score
- Precision/Recall
- Per-class accuracy

## API Endpoints

```
POST /api/analyze/building-damage
POST /api/analyze/land-change
POST /api/analyze/temporal-change
GET  /api/results/{analysis_id}
GET  /api/statistics/region
```

## Ethical Considerations

This project aims to:
- Document humanitarian crisis impacts
- Support aid organizations
- Provide objective damage assessment
- Respect privacy and sensitivity of the situation

## Contributing

Please read CONTRIBUTING.md for details on our code of conduct and the process for submitting pull requests.

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- Satellite imagery providers
- Open source ML community
- Humanitarian organizations working in Gaza
