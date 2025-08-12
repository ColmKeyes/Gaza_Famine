"""
Building Damage Detection using U-Net Architecture
Detects and classifies building damage in satellite imagery
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
import segmentation_models_pytorch as smp


class ConvBlock(nn.Module):
    """Basic convolutional block for U-Net"""
    def __init__(self, in_channels, out_channels, kernel_size=3, padding=1):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size, padding=padding)
        self.bn1 = nn.BatchNorm2d(out_channels)
        self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size, padding=padding)
        self.bn2 = nn.BatchNorm2d(out_channels)
        self.relu = nn.ReLU(inplace=True)
        
    def forward(self, x):
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.relu(self.bn2(self.conv2(x)))
        return x


class BuildingDamageUNet(nn.Module):
    """
    U-Net model for building damage detection
    
    Classes:
    0: Background
    1: Undamaged building
    2: Partially damaged building
    3: Destroyed building
    """
    
    def __init__(self, in_channels=3, num_classes=4, features=[64, 128, 256, 512]):
        super().__init__()
        self.encoder = nn.ModuleList()
        self.decoder = nn.ModuleList()
        self.pool = nn.MaxPool2d(kernel_size=2, stride=2)
        
        # Encoder
        for feature in features:
            self.encoder.append(ConvBlock(in_channels, feature))
            in_channels = feature
            
        # Bottleneck
        self.bottleneck = ConvBlock(features[-1], features[-1] * 2)
        
        # Decoder
        for feature in reversed(features):
            self.decoder.append(
                nn.ConvTranspose2d(feature * 2, feature, kernel_size=2, stride=2)
            )
            self.decoder.append(ConvBlock(feature * 2, feature))
            
        # Final convolution
        self.final_conv = nn.Conv2d(features[0], num_classes, kernel_size=1)
        
    def forward(self, x):
        skip_connections = []
        
        # Encoder path
        for down in self.encoder:
            x = down(x)
            skip_connections.append(x)
            x = self.pool(x)
            
        x = self.bottleneck(x)
        skip_connections = skip_connections[::-1]
        
        # Decoder path
        for idx in range(0, len(self.decoder), 2):
            x = self.decoder[idx](x)
            skip_connection = skip_connections[idx // 2]
            
            if x.shape != skip_connection.shape:
                x = F.interpolate(x, size=skip_connection.shape[2:])
                
            concat_skip = torch.cat((skip_connection, x), dim=1)
            x = self.decoder[idx + 1](concat_skip)
            
        return self.final_conv(x)


class BuildingDamageResNetUNet(nn.Module):
    """
    U-Net with ResNet50 encoder for improved feature extraction
    Uses pretrained weights for better performance
    """
    
    def __init__(self, num_classes=4, encoder_name="resnet50", pretrained=True):
        super().__init__()
        
        # Use segmentation_models_pytorch for easier implementation
        self.model = smp.Unet(
            encoder_name=encoder_name,
            encoder_weights="imagenet" if pretrained else None,
            in_channels=3,
            classes=num_classes,
            activation=None,  # We'll apply softmax during inference
            decoder_channels=(256, 128, 64, 32, 16),
            decoder_attention_type="scse"  # Spatial and channel squeeze & excitation
        )
        
    def forward(self, x):
        return self.model(x)


class DamageAssessmentModel(nn.Module):
    """
    Complete damage assessment model with additional features:
    - Multi-scale processing
    - Attention mechanisms
    - Auxiliary outputs for better training
    """
    
    def __init__(self, num_classes=4, backbone="efficientnet-b4"):
        super().__init__()
        
        # Main segmentation model
        self.segmentation_model = smp.DeepLabV3Plus(
            encoder_name=backbone,
            encoder_weights="imagenet",
            in_channels=3,
            classes=num_classes,
            activation=None,
            encoder_output_stride=16,
            decoder_channels=256,
            decoder_atrous_rates=(12, 24, 36),
            upsampling=4
        )
        
        # Auxiliary classifier for deep supervision
        self.aux_classifier = nn.Sequential(
            nn.Conv2d(256, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, num_classes, kernel_size=1)
        )
        
        # Edge detection branch for building boundaries
        self.edge_detector = nn.Sequential(
            nn.Conv2d(256, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 1, kernel_size=1),
            nn.Sigmoid()
        )
        
    def forward(self, x, return_aux=False):
        # Get encoder features
        features = self.segmentation_model.encoder(x)
        
        # Main segmentation output
        decoder_output = self.segmentation_model.decoder(*features)
        main_output = self.segmentation_model.segmentation_head(decoder_output)
        
        if return_aux:
            # Auxiliary outputs for training
            aux_output = self.aux_classifier(features[-2])
            aux_output = F.interpolate(aux_output, size=x.shape[2:], 
                                     mode='bilinear', align_corners=False)
            
            edge_output = self.edge_detector(features[-2])
            edge_output = F.interpolate(edge_output, size=x.shape[2:], 
                                      mode='bilinear', align_corners=False)
            
            return main_output, aux_output, edge_output
        
        return main_output


class LightweightDamageDetector(nn.Module):
    """
    Lightweight model for real-time inference on edge devices
    Based on MobileNetV3 backbone
    """
    
    def __init__(self, num_classes=4):
        super().__init__()
        
        self.model = smp.Unet(
            encoder_name="mobilenet_v2",
            encoder_weights="imagenet",
            in_channels=3,
            classes=num_classes,
            activation=None,
            decoder_channels=(128, 64, 32, 16),
            decoder_use_batchnorm=True
        )
        
    def forward(self, x):
        return self.model(x)


def create_model(model_type="resnet_unet", num_classes=4, pretrained=True):
    """
    Factory function to create different model variants
    
    Args:
        model_type: Type of model to create
        num_classes: Number of output classes
        pretrained: Whether to use pretrained weights
        
    Returns:
        PyTorch model
    """
    
    if model_type == "basic_unet":
        return BuildingDamageUNet(num_classes=num_classes)
    elif model_type == "resnet_unet":
        return BuildingDamageResNetUNet(num_classes=num_classes, pretrained=pretrained)
    elif model_type == "deeplabv3plus":
        return DamageAssessmentModel(num_classes=num_classes)
    elif model_type == "lightweight":
        return LightweightDamageDetector(num_classes=num_classes)
    else:
        raise ValueError(f"Unknown model type: {model_type}")


if __name__ == "__main__":
    # Test model creation and forward pass
    model = create_model("resnet_unet", num_classes=4)
    model.eval()
    
    # Test input
    x = torch.randn(2, 3, 512, 512)
    
    with torch.no_grad():
        output = model(x)
        
    print(f"Input shape: {x.shape}")
    print(f"Output shape: {output.shape}")
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
