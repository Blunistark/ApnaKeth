# ML Models Setup Guide

## Overview
Download pre-trained agricultural AI models to power the analysis microservices.

## Quick Start

```powershell
# Navigate to project root
cd D:\ApnaKeth\agricultural-analysis-platform

# Activate virtual environment (recommended)
.\venv\Scripts\Activate.ps1

# Download all models
python scripts\download_all_models.py
```

This will:
- ✅ Install required dependencies (huggingface-hub, requests, tqdm, etc.)
- ✅ Create placeholder ML models for all services
- ✅ Verify all models are in place

---

## Models Overview

| Model | Service | Type | Purpose |
|-------|---------|------|---------|
| **ml_vi_model.pkl** | ml-vi-service | Random Forest | NDVI vegetation health analysis |
| **hvsi_model.h5** | hvsi-envi-service | TensorFlow CNN-LSTM | Hybrid vegetation stress index |
| **envi_model.pth** | hvsi-envi-service | PyTorch ResNet | Spectral analysis & crop classification |
| **bilstm_model.pth** | weather-soil-service | PyTorch BiLSTM | Weather-soil time series forecasting |
| **fcnn_model.pth** | weather-soil-service | PyTorch Dense NN | Soil property analysis |

---

## Manual Download (Optional)

### From HuggingFace

```python
from huggingface_hub import hf_hub_download

# Download pre-trained ResNet for crop classification
model_path = hf_hub_download(
    repo_id="microsoft/resnet-50",
    filename="pytorch_model.bin",
    cache_dir="./hvsi-envi-service/trained_models/"
)
```

### From Kaggle

1. Get API credentials: https://www.kaggle.com/settings → Create New API Token
2. Place `kaggle.json` in `~/.kaggle/`
3. Run:

```bash
kaggle datasets download -d alessiocorrado99/sen12ms
```

### From GitHub Releases

```bash
# Example: Download CropHarvest model
wget https://github.com/nasaharvest/cropharvest/releases/download/v1.0/model.pkl \
  -O ml-vi-service/trained_models/ml_vi_model.pkl
```

---

## Recommended Model Sources

### 🌾 Agricultural AI Repositories

1. **CropHarvest** - Crop type classification models
   - https://github.com/nasaharvest/cropharvest
   - Pre-trained on global satellite data

2. **AgML** - Agricultural ML toolkit
   - https://github.com/Project-AgML/AgML
   - Includes crop disease, yield prediction models

3. **SEN12MS** - Sentinel-1/2 classification
   - https://github.com/schmitt-muc/SEN12MS
   - Multi-spectral land cover models

4. **EuroCrops** - European crop models
   - https://github.com/maja601/EuroCrops
   - High-accuracy crop type classifiers

### 🤗 HuggingFace Models

- **Satellite Image Segmentation**: `nvidia/segformer-b0-finetuned-ade-512-512`
- **Crop Classification**: `google/vit-base-patch16-224`
- **Remote Sensing**: Search "satellite" or "remote sensing" on HuggingFace

### 📊 Kaggle Datasets

- **Crop Disease**: https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset
- **Sentinel-2 Crop Type**: https://www.kaggle.com/datasets/alessiocorrado99/sen12ms
- **Soil Properties**: https://www.kaggle.com/datasets/cdminix/soil-properties

---

## Verify Models

After downloading, verify all models exist:

```powershell
python scripts\download_all_models.py  # Includes verification
```

Or manually check:

```powershell
ls ml-vi-service\trained_models\
ls hvsi-envi-service\trained_models\
ls weather-soil-service\trained_models\
```

Expected output:
```
✓ ml_vi_model.pkl (0.05 MB)
✓ hvsi_model.h5 (2.31 MB)
✓ envi_model.pth (0.12 MB)
✓ bilstm_model.pth (0.25 MB)
✓ fcnn_model.pth (0.15 MB)
```

---

## Start ML Services

Once models are downloaded:

```powershell
# Start all ML services
docker compose up ml-vi-service hvsi-envi-service weather-soil-service

# Or start individually
docker compose up ml-vi-service
```

Check logs to verify models load successfully:

```powershell
docker compose logs ml-vi-service
```

Expected output:
```
INFO: Loading ML VI model from trained_models/ml_vi_model.pkl
INFO: Model loaded successfully
INFO: Starting FastAPI server on port 8002
```

---

## Upgrade to Production Models

The placeholder models work for development but should be replaced for production:

### Option 1: Fine-tune on Your Data

1. Collect regional agricultural data (satellite, weather, soil samples)
2. Use transfer learning with downloaded base models
3. Train on your specific crops and region
4. Validate accuracy on hold-out test set

### Option 2: Use Domain-Specific Models

1. Search HuggingFace/Kaggle for models trained on similar crops/regions
2. Download and test with your data
3. Fine-tune if accuracy is insufficient

### Option 3: Contact Model Providers

- **NASA Harvest**: https://nasaharvest.org/ (CropHarvest models)
- **Google Earth Engine**: Pre-trained models for agriculture
- **ESA Copernicus**: Sentinel-based crop models

---

## Model Update Workflow

```powershell
# 1. Download new model
python scripts\download_specific_model.py --model envi_model

# 2. Stop service
docker compose stop hvsi-envi-service

# 3. Replace model file
Move-Item new_envi_model.pth hvsi-envi-service\trained_models\envi_model.pth -Force

# 4. Restart service
docker compose up -d hvsi-envi-service

# 5. Verify
docker compose logs hvsi-envi-service | Select-String "model loaded"
```

---

## Troubleshooting

### "Module not found" errors

```powershell
pip install -r requirements-training.txt
```

### "Permission denied" on model files

```powershell
# Windows: Run as Administrator
icacls "hvsi-envi-service\trained_models\*" /grant Everyone:F
```

### Models not loading in Docker

Check volume mounts in `docker-compose.yml`:

```yaml
ml-vi-service:
  volumes:
    - ./ml-vi-service/trained_models:/app/trained_models:ro  # :ro = read-only
```

### Out of memory when loading models

Reduce model size or increase Docker memory:

```powershell
# Settings → Docker → Resources → Memory → Increase to 8GB
```

---

## Additional Resources

- **Sentinel Hub**: https://www.sentinel-hub.com/ (Satellite data access)
- **OpenWeather API**: https://openweathermap.org/api (Weather data)
- **FAO Soil Portal**: http://www.fao.org/soils-portal/ (Soil data)
- **TensorFlow Hub**: https://tfhub.dev/google/collections/remote_sensing/1

---

## Next Steps

1. ✅ Download models using `scripts/download_all_models.py`
2. ✅ Verify models exist in `trained_models/` directories
3. ✅ Start ML services with `docker compose up`
4. ✅ Test analysis endpoints via Backend API
5. 🔄 Replace with production models when ready
