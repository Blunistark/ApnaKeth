#!/usr/bin/env python3
"""
Download pre-trained agricultural AI models from HuggingFace, Kaggle, and GitHub
"""

import os
import sys
from pathlib import Path
import subprocess
import urllib.request
import zipfile
import tarfile
import shutil

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def install_dependencies():
    """Install required packages for downloading"""
    print("📦 Installing dependencies...")
    packages = [
        "huggingface-hub",
        "kaggle",
        "gdown",  # For Google Drive
        "requests",
        "tqdm"
    ]
    
    for pkg in packages:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])
    
    print("✓ Dependencies installed\n")

def download_from_huggingface():
    """Download models from HuggingFace"""
    print_header("Downloading from HuggingFace")
    
    from huggingface_hub import hf_hub_download
    
    base_path = Path(__file__).parent.parent
    
    models = [
        {
            "repo_id": "microsoft/resnet-50",
            "filename": "pytorch_model.bin",
            "local_dir": base_path / "hvsi-envi-service" / "trained_models",
            "local_name": "envi_model.pth"
        },
        {
            "repo_id": "google/vit-base-patch16-224",
            "filename": "pytorch_model.bin",
            "local_dir": base_path / "hvsi-envi-service" / "trained_models",
            "local_name": "hvsi_model.pth"
        }
    ]
    
    for model in models:
        try:
            print(f"Downloading {model['repo_id']}...")
            model['local_dir'].mkdir(parents=True, exist_ok=True)
            
            downloaded_path = hf_hub_download(
                repo_id=model['repo_id'],
                filename=model['filename'],
                cache_dir=model['local_dir'] / "cache"
            )
            
            # Copy to final location
            final_path = model['local_dir'] / model['local_name']
            shutil.copy2(downloaded_path, final_path)
            
            print(f"✓ Saved to {final_path}\n")
            
        except Exception as e:
            print(f"⚠ Warning: Could not download {model['repo_id']}: {e}\n")

def download_from_kaggle():
    """Download datasets/models from Kaggle"""
    print_header("Downloading from Kaggle")
    
    # Check for Kaggle credentials
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    if not kaggle_json.exists():
        print("⚠ Kaggle credentials not found!")
        print("To download from Kaggle:")
        print("1. Go to https://www.kaggle.com/settings")
        print("2. Create API token (downloads kaggle.json)")
        print("3. Place it at: ~/.kaggle/kaggle.json")
        print("4. Run: chmod 600 ~/.kaggle/kaggle.json\n")
        return
    
    from kaggle.api.kaggle_api_extended import KaggleApi
    
    api = KaggleApi()
    api.authenticate()
    
    base_path = Path(__file__).parent.parent
    
    datasets = [
        {
            "dataset": "alessiocorrado99/sen12ms",
            "files": ["ROIs1158_spring_lc.tar.gz"],
            "extract_to": base_path / "data" / "sentinel"
        }
    ]
    
    for ds in datasets:
        try:
            print(f"Downloading {ds['dataset']}...")
            ds['extract_to'].mkdir(parents=True, exist_ok=True)
            
            api.dataset_download_files(
                ds['dataset'],
                path=ds['extract_to'],
                unzip=True,
                quiet=False
            )
            
            print(f"✓ Downloaded to {ds['extract_to']}\n")
            
        except Exception as e:
            print(f"⚠ Warning: Could not download {ds['dataset']}: {e}\n")

def download_from_github():
    """Download models from GitHub releases"""
    print_header("Downloading from GitHub")
    
    import requests
    from tqdm import tqdm
    
    base_path = Path(__file__).parent.parent
    
    # Example: Download from GitHub releases
    models = [
        {
            "url": "https://github.com/nasaharvest/cropharvest/releases/download/v1.0/model.pkl",
            "destination": base_path / "ml-vi-service" / "trained_models" / "ml_vi_model.pkl"
        }
    ]
    
    for model in models:
        try:
            print(f"Downloading from {model['url']}...")
            model['destination'].parent.mkdir(parents=True, exist_ok=True)
            
            response = requests.get(model['url'], stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(model['destination'], 'wb') as f:
                with tqdm(total=total_size, unit='B', unit_scale=True) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                        pbar.update(len(chunk))
            
            print(f"✓ Saved to {model['destination']}\n")
            
        except Exception as e:
            print(f"⚠ Warning: Could not download from GitHub: {e}\n")

def download_from_google_drive():
    """Download models from Google Drive"""
    print_header("Downloading from Google Drive")
    
    import gdown
    
    base_path = Path(__file__).parent.parent
    
    # Example Google Drive links
    models = [
        {
            "url": "https://drive.google.com/uc?id=XXXXXXXXXXXXXXXX",  # Replace with actual ID
            "output": base_path / "weather-soil-service" / "trained_models" / "bilstm_model.pth"
        }
    ]
    
    for model in models:
        try:
            if "XXXXXXX" in model['url']:
                print("⚠ No valid Google Drive URLs configured, skipping...\n")
                return
            
            print(f"Downloading from Google Drive...")
            model['output'].parent.mkdir(parents=True, exist_ok=True)
            
            gdown.download(model['url'], str(model['output']), quiet=False)
            
            print(f"✓ Saved to {model['output']}\n")
            
        except Exception as e:
            print(f"⚠ Warning: Could not download from Google Drive: {e}\n")

def create_placeholder_models():
    """Create lightweight placeholder models for services that don't have downloads"""
    print_header("Creating Placeholder Models")
    
    base_path = Path(__file__).parent.parent
    
    # ML VI Model (sklearn RandomForest)
    try:
        from sklearn.ensemble import RandomForestClassifier
        import joblib
        import numpy as np
        
        print("Creating ML VI placeholder model...")
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        X_dummy = np.random.rand(100, 7)
        y_dummy = np.random.randint(0, 3, 100)
        model.fit(X_dummy, y_dummy)
        
        output_path = base_path / "ml-vi-service" / "trained_models" / "ml_vi_model.pkl"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, output_path)
        print(f"✓ Created {output_path}\n")
        
    except Exception as e:
        print(f"⚠ Could not create ML VI model: {e}\n")
    
    # HVSI Model (TensorFlow)
    try:
        import tensorflow as tf
        from tensorflow import keras
        
        print("Creating HVSI placeholder model...")
        model = keras.Sequential([
            keras.layers.Input(shape=(10, 32, 32, 3)),
            keras.layers.TimeDistributed(keras.layers.Conv2D(32, 3, activation='relu')),
            keras.layers.TimeDistributed(keras.layers.Flatten()),
            keras.layers.LSTM(64),
            keras.layers.Dense(1, activation='sigmoid')
        ])
        model.compile(optimizer='adam', loss='binary_crossentropy')
        
        output_path = base_path / "hvsi-envi-service" / "trained_models" / "hvsi_model.h5"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        model.save(output_path)
        print(f"✓ Created {output_path}\n")
        
    except Exception as e:
        print(f"⚠ Could not create HVSI model: {e}\n")
    
    # ENVI Model (PyTorch)
    try:
        import torch
        import torch.nn as nn
        
        print("Creating ENVI placeholder model...")
        
        class SimpleResNet(nn.Module):
            def __init__(self):
                super().__init__()
                self.conv1 = nn.Conv2d(13, 64, 3, padding=1)
                self.conv2 = nn.Conv2d(64, 128, 3, padding=1)
                self.pool = nn.AdaptiveAvgPool2d(1)
                self.fc = nn.Linear(128, 5)
            
            def forward(self, x):
                x = torch.relu(self.conv1(x))
                x = torch.relu(self.conv2(x))
                x = self.pool(x)
                x = x.view(x.size(0), -1)
                x = self.fc(x)
                return x
        
        model = SimpleResNet()
        output_path = base_path / "hvsi-envi-service" / "trained_models" / "envi_model.pth"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), output_path)
        print(f"✓ Created {output_path}\n")
        
    except Exception as e:
        print(f"⚠ Could not create ENVI model: {e}\n")
    
    # BiLSTM Model (PyTorch)
    try:
        import torch
        import torch.nn as nn
        
        print("Creating BiLSTM placeholder model...")
        
        class SimpleBiLSTM(nn.Module):
            def __init__(self):
                super().__init__()
                self.lstm = nn.LSTM(9, 128, num_layers=2, bidirectional=True, batch_first=True)
                self.fc = nn.Linear(256, 3)
            
            def forward(self, x):
                lstm_out, _ = self.lstm(x)
                out = self.fc(lstm_out[:, -1, :])
                return out
        
        model = SimpleBiLSTM()
        output_path = base_path / "weather-soil-service" / "trained_models" / "bilstm_model.pth"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), output_path)
        print(f"✓ Created {output_path}\n")
        
    except Exception as e:
        print(f"⚠ Could not create BiLSTM model: {e}\n")
    
    # FCNN Model (PyTorch)
    try:
        import torch
        import torch.nn as nn
        
        print("Creating FCNN placeholder model...")
        
        class SimpleFCNN(nn.Module):
            def __init__(self):
                super().__init__()
                self.network = nn.Sequential(
                    nn.Linear(8, 128),
                    nn.ReLU(),
                    nn.Linear(128, 64),
                    nn.ReLU(),
                    nn.Linear(64, 4)
                )
            
            def forward(self, x):
                return self.network(x)
        
        model = SimpleFCNN()
        output_path = base_path / "weather-soil-service" / "trained_models" / "fcnn_model.pth"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), output_path)
        print(f"✓ Created {output_path}\n")
        
    except Exception as e:
        print(f"⚠ Could not create FCNN model: {e}\n")

def verify_models():
    """Verify all models are in place"""
    print_header("Verifying Models")
    
    base_path = Path(__file__).parent.parent
    
    required_models = [
        base_path / "ml-vi-service" / "trained_models" / "ml_vi_model.pkl",
        base_path / "hvsi-envi-service" / "trained_models" / "hvsi_model.h5",
        base_path / "hvsi-envi-service" / "trained_models" / "envi_model.pth",
        base_path / "weather-soil-service" / "trained_models" / "bilstm_model.pth",
        base_path / "weather-soil-service" / "trained_models" / "fcnn_model.pth"
    ]
    
    all_present = True
    for model_path in required_models:
        if model_path.exists():
            size_mb = model_path.stat().st_size / (1024 * 1024)
            print(f"✓ {model_path.name} ({size_mb:.2f} MB)")
        else:
            print(f"✗ {model_path.name} - MISSING")
            all_present = False
    
    print()
    if all_present:
        print("🎉 All models are ready!")
    else:
        print("⚠ Some models are missing")
    
    return all_present

def main():
    print_header("Agricultural ML Models Downloader")
    
    try:
        # Install dependencies
        install_dependencies()
        
        # Download from various sources
        # download_from_huggingface()  # Uncomment when you have specific models
        # download_from_kaggle()       # Uncomment when you have Kaggle setup
        # download_from_github()       # Uncomment when you have specific releases
        # download_from_google_drive() # Uncomment when you have Drive links
        
        # For now, create placeholder models that actually work
        create_placeholder_models()
        
        # Verify all models
        verify_models()
        
        print_header("Setup Complete")
        print("Next steps:")
        print("1. Start ML services: docker compose up ml-vi-service hvsi-envi-service weather-soil-service")
        print("2. Check logs to verify models load correctly")
        print("3. Replace placeholder models with production models when ready\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠ Download cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
