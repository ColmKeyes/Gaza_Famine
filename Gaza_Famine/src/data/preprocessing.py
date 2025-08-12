"""
Satellite Image Preprocessing Pipeline
Handles data loading, preprocessing, and augmentation for deep learning models
"""

import os
import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.enums import Resampling
import cv2
from typing import List, Tuple, Dict, Optional, Union
import albumentations as A
from albumentations.pytorch import ToTensorV2
import torch
from torch.utils.data import Dataset, DataLoader
from pathlib import Path
import json
from tqdm import tqdm


class SatelliteImagePreprocessor:
    """
    Preprocesses satellite imagery for deep learning models
    Handles tiling, normalization, and data augmentation
    """
    
    def __init__(self, 
                 tile_size: int = 512,
                 overlap: float = 0.2,
                 bands: List[str] = ['B04', 'B03', 'B02'],  # RGB for Sentinel-2
                 normalize: bool = True):
        """
        Args:
            tile_size: Size of tiles to extract
            overlap: Overlap between tiles (0-1)
            bands: List of band names to use
            normalize: Whether to normalize pixel values
        """
        self.tile_size = tile_size
        self.overlap = overlap
        self.bands = bands
        self.normalize = normalize
        self.stride = int(tile_size * (1 - overlap))
        
    def read_satellite_image(self, image_path: str) -> np.ndarray:
        """Read multi-band satellite image"""
        with rasterio.open(image_path) as src:
            # Read specified bands
            if hasattr(src, 'descriptions') and src.descriptions[0]:
                # If band descriptions are available
                band_indices = [i+1 for i, desc in enumerate(src.descriptions) 
                              if any(band in desc for band in self.bands)]
            else:
                # Default to first N bands
                band_indices = list(range(1, min(len(self.bands) + 1, src.count + 1)))
            
            # Read bands
            image = np.stack([src.read(i) for i in band_indices], axis=-1)
            
            # Get metadata
            transform = src.transform
            crs = src.crs
            
        return image, transform, crs
    
    def normalize_image(self, image: np.ndarray, 
                       method: str = 'percentile') -> np.ndarray:
        """
        Normalize satellite imagery
        
        Args:
            image: Input image
            method: Normalization method ('percentile', 'minmax', 'standardize')
        """
        if method == 'percentile':
            # Clip to 2nd and 98th percentile
            p2 = np.percentile(image, 2, axis=(0, 1), keepdims=True)
            p98 = np.percentile(image, 98, axis=(0, 1), keepdims=True)
            image = np.clip(image, p2, p98)
            image = (image - p2) / (p98 - p2 + 1e-8)
            
        elif method == 'minmax':
            min_val = image.min(axis=(0, 1), keepdims=True)
            max_val = image.max(axis=(0, 1), keepdims=True)
            image = (image - min_val) / (max_val - min_val + 1e-8)
            
        elif method == 'standardize':
            mean = image.mean(axis=(0, 1), keepdims=True)
            std = image.std(axis=(0, 1), keepdims=True)
            image = (image - mean) / (std + 1e-8)
            
        return image
    
    def create_tiles(self, image: np.ndarray, 
                    mask: Optional[np.ndarray] = None) -> List[Dict]:
        """
        Create overlapping tiles from large image
        
        Returns:
            List of dictionaries containing tile data and metadata
        """
        h, w = image.shape[:2]
        tiles = []
        
        for y in range(0, h - self.tile_size + 1, self.stride):
            for x in range(0, w - self.tile_size + 1, self.stride):
                # Extract tile
                tile_img = image[y:y+self.tile_size, x:x+self.tile_size]
                
                tile_data = {
                    'image': tile_img,
                    'coords': (x, y),
                    'size': (self.tile_size, self.tile_size)
                }
                
                # Add mask if provided
                if mask is not None:
                    tile_mask = mask[y:y+self.tile_size, x:x+self.tile_size]
                    tile_data['mask'] = tile_mask
                    
                    # Skip tiles with no positive labels (optional)
                    if mask.max() > 0 and tile_mask.max() == 0:
                        continue
                
                tiles.append(tile_data)
                
        return tiles
    
    def reconstruct_from_tiles(self, tiles: List[np.ndarray], 
                             original_shape: Tuple[int, int],
                             tile_coords: List[Tuple[int, int]]) -> np.ndarray:
        """
        Reconstruct full image from tiles with overlap handling
        """
        h, w = original_shape[:2]
        num_classes = tiles[0].shape[-1] if len(tiles[0].shape) > 2 else 1
        
        # Initialize output and weight arrays
        output = np.zeros((h, w, num_classes), dtype=np.float32)
        weights = np.zeros((h, w), dtype=np.float32)
        
        # Create weight matrix for blending (higher in center)
        tile_weight = self._create_tile_weight_matrix()
        
        # Accumulate predictions
        for tile, (x, y) in zip(tiles, tile_coords):
            if len(tile.shape) == 2:
                tile = tile[..., np.newaxis]
                
            output[y:y+self.tile_size, x:x+self.tile_size] += tile * tile_weight[..., np.newaxis]
            weights[y:y+self.tile_size, x:x+self.tile_size] += tile_weight
            
        # Normalize by weights
        output = output / (weights[..., np.newaxis] + 1e-8)
        
        return output.squeeze() if num_classes == 1 else output
    
    def _create_tile_weight_matrix(self) -> np.ndarray:
        """Create weight matrix for tile blending"""
        # Create 1D weight vector
        weight_1d = np.ones(self.tile_size)
        margin = int(self.tile_size * self.overlap / 2)
        
        # Linear fade at edges
        for i in range(margin):
            weight = i / margin
            weight_1d[i] = weight
            weight_1d[-(i+1)] = weight
            
        # Create 2D weight matrix
        weight_2d = weight_1d[:, np.newaxis] * weight_1d[np.newaxis, :]
        
        return weight_2d


class BuildingDamageDataset(Dataset):
    """
    PyTorch Dataset for building damage detection
    """
    
    def __init__(self,
                 image_dir: str,
                 mask_dir: Optional[str] = None,
                 transform: Optional[A.Compose] = None,
                 preprocessor: Optional[SatelliteImagePreprocessor] = None,
                 mode: str = 'train'):
        """
        Args:
            image_dir: Directory containing satellite images
            mask_dir: Directory containing damage masks
            transform: Albumentations transform pipeline
            preprocessor: Image preprocessor
            mode: 'train', 'val', or 'test'
        """
        self.image_dir = Path(image_dir)
        self.mask_dir = Path(mask_dir) if mask_dir else None
        self.transform = transform
        self.preprocessor = preprocessor or SatelliteImagePreprocessor()
        self.mode = mode
        
        # Get list of images
        self.image_files = sorted(list(self.image_dir.glob('*.tif')))
        
        # Create tiles from all images
        self.tiles = []
        self._create_dataset()
        
    def _create_dataset(self):
        """Create dataset by tiling all images"""
        print(f"Creating {self.mode} dataset...")
        
        for img_path in tqdm(self.image_files):
            # Read image
            image, _, _ = self.preprocessor.read_satellite_image(str(img_path))
            
            # Normalize
            if self.preprocessor.normalize:
                image = self.preprocessor.normalize_image(image)
                
            # Read mask if available
            mask = None
            if self.mask_dir:
                mask_path = self.mask_dir / img_path.name.replace('.tif', '_mask.tif')
                if mask_path.exists():
                    with rasterio.open(mask_path) as src:
                        mask = src.read(1)
                        
            # Create tiles
            tiles = self.preprocessor.create_tiles(image, mask)
            
            # Add source file info
            for tile in tiles:
                tile['source'] = img_path.name
                
            self.tiles.extend(tiles)
            
        print(f"Created {len(self.tiles)} tiles")
        
    def __len__(self):
        return len(self.tiles)
    
    def __getitem__(self, idx):
        tile_data = self.tiles[idx]
        image = tile_data['image']
        
        # Convert to uint8 for augmentations
        if image.dtype != np.uint8:
            image = (image * 255).astype(np.uint8)
            
        sample = {'image': image}
        
        if 'mask' in tile_data:
            sample['mask'] = tile_data['mask']
            
        # Apply augmentations
        if self.transform:
            augmented = self.transform(**sample)
            image = augmented['image']
            mask = augmented.get('mask', None)
        else:
            image = torch.from_numpy(image).permute(2, 0, 1).float() / 255.0
            if 'mask' in sample:
                mask = torch.from_numpy(sample['mask']).long()
                
        if mask is not None:
            return image, mask
        return image


def get_training_augmentation(tile_size: int = 512):
    """Get augmentation pipeline for training"""
    return A.Compose([
        # Geometric transforms
        A.RandomRotate90(p=0.5),
        A.Flip(p=0.5),
        A.Transpose(p=0.5),
        
        # Slight shifts and scales
        A.ShiftScaleRotate(
            shift_limit=0.1,
            scale_limit=0.1,
            rotate_limit=15,
            p=0.5
        ),
        
        # Color augmentations (careful with satellite imagery)
        A.RandomBrightnessContrast(
            brightness_limit=0.1,
            contrast_limit=0.1,
            p=0.3
        ),
        
        # Noise
        A.OneOf([
            A.GaussNoise(var_limit=(10.0, 30.0)),
            A.MultiplicativeNoise(),
        ], p=0.2),
        
        # Atmospheric effects simulation
        A.OneOf([
            A.RandomFog(fog_coef_lower=0.1, fog_coef_upper=0.3, p=1),
            A.RandomShadow(p=1),
        ], p=0.1),
        
        # Normalize and convert to tensor
        A.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
        ToTensorV2()
    ])


def get_validation_augmentation():
    """Get augmentation pipeline for validation/test"""
    return A.Compose([
        A.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        ),
        ToTensorV2()
    ])


def create_dataloaders(
    train_image_dir: str,
    train_mask_dir: str,
    val_image_dir: str,
    val_mask_dir: str,
    batch_size: int = 16,
    num_workers: int = 4,
    tile_size: int = 512,
    overlap: float = 0.2
) -> Tuple[DataLoader, DataLoader]:
    """
    Create training and validation dataloaders
    """
    # Create preprocessor
    preprocessor = SatelliteImagePreprocessor(
        tile_size=tile_size,
        overlap=overlap
    )
    
    # Create datasets
    train_dataset = BuildingDamageDataset(
        image_dir=train_image_dir,
        mask_dir=train_mask_dir,
        transform=get_training_augmentation(tile_size),
        preprocessor=preprocessor,
        mode='train'
    )
    
    val_dataset = BuildingDamageDataset(
        image_dir=val_image_dir,
        mask_dir=val_mask_dir,
        transform=get_validation_augmentation(),
        preprocessor=preprocessor,
        mode='val'
    )
    
    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True
    )
    
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )
    
    return train_loader, val_loader


if __name__ == "__main__":
    # Test preprocessing pipeline
    preprocessor = SatelliteImagePreprocessor(tile_size=512, overlap=0.2)
    
    # Test with dummy data
    dummy_image = np.random.rand(2048, 2048, 3)
    tiles = preprocessor.create_tiles(dummy_image)
    
    print(f"Created {len(tiles)} tiles from image of shape {dummy_image.shape}")
    print(f"Tile shape: {tiles[0]['image'].shape}")
