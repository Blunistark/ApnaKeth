#!/usr/bin/env python3
"""
Test script to verify all ML models load and work correctly
"""

import sys
from pathlib import Path

# Add service directories to path
base_path = Path(__file__).parent.parent
sys.path.insert(0, str(base_path / "ml-vi-service"))
sys.path.insert(0, str(base_path / "hvsi-envi-service"))
sys.path.insert(0, str(base_path / "weather-soil-service"))

def test_ml_vi_model():
    """Test ML VI model loading and prediction"""
    print("\n" + "="*60)
    print("Testing ML VI Model (Random Forest)")
    print("="*60)
    
    try:
        from app.models.ml_model import MLVIModel
        import numpy as np
        
        model_path = base_path / "ml-vi-service" / "trained_models" / "ml_vi_model.pkl"
        print(f"Loading from: {model_path}")
        
        model = MLVIModel(str(model_path))
        print("✓ Model loaded successfully")
        
        # Test prediction with dummy NDVI data
        test_data = np.random.rand(10)  # 10 NDVI values
        health_score = model.calculate_vegetation_health_score(test_data.tolist())
        stress = model.detect_stress_indicators(test_data.tolist())
        
        print(f"✓ Health score: {health_score:.2f}")
        print(f"✓ Stress indicators: {stress}")
        print("✅ ML VI Model: PASSED")
        return True
        
    except Exception as e:
        print(f"✗ ML VI Model: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_hvsi_model():
    """Test HVSI model loading"""
    print("\n" + "="*60)
    print("Testing HVSI Model (TensorFlow CNN-LSTM)")
    print("="*60)
    
    try:
        from app.models.hvsi_model import HVSIModel
        import numpy as np
        
        model_path = base_path / "hvsi-envi-service" / "trained_models" / "hvsi_model.h5"
        print(f"Loading from: {model_path}")
        
        model = HVSIModel(str(model_path))
        print("✓ Model loaded successfully")
        
        # Test prediction with dummy data (shape: 1, 10, 32, 32, 3)
        test_data = np.random.rand(1, 10, 32, 32, 3).astype(np.float32)
        prediction = model.predict(test_data)
        
        print(f"✓ Prediction shape: {prediction.shape}")
        print(f"✓ Prediction value: {prediction[0][0]:.4f}")
        print("✅ HVSI Model: PASSED")
        return True
        
    except Exception as e:
        print(f"✗ HVSI Model: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_envi_model():
    """Test ENVI model loading"""
    print("\n" + "="*60)
    print("Testing ENVI Model (PyTorch ResNet)")
    print("="*60)
    
    try:
        from app.models.envi_model import ENVIModel
        import torch
        
        model_path = base_path / "hvsi-envi-service" / "trained_models" / "envi_model.pth"
        print(f"Loading from: {model_path}")
        
        model = ENVIModel(str(model_path))
        print("✓ Model loaded successfully")
        
        # Test prediction with dummy spectral data (shape: 1, 13, 64, 64)
        test_data = torch.randn(1, 13, 64, 64)
        prediction = model.predict(test_data)
        
        print(f"✓ Prediction shape: {prediction.shape}")
        print(f"✓ Prediction: {prediction}")
        print("✅ ENVI Model: PASSED")
        return True
        
    except Exception as e:
        print(f"✗ ENVI Model: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_bilstm_model():
    """Test BiLSTM model loading"""
    print("\n" + "="*60)
    print("Testing BiLSTM Model (PyTorch LSTM)")
    print("="*60)
    
    try:
        from app.models.bilstm_model import BiLSTMModel
        import torch
        
        model_path = base_path / "weather-soil-service" / "trained_models" / "bilstm_model.pth"
        print(f"Loading from: {model_path}")
        
        model = BiLSTMModel(str(model_path))
        print("✓ Model loaded successfully")
        
        # Test prediction with dummy weather-soil time series (shape: 1, 60, 9)
        test_data = torch.randn(1, 60, 9)
        prediction = model.predict(test_data)
        
        print(f"✓ Prediction shape: {prediction.shape}")
        print(f"✓ Prediction: {prediction}")
        print("✅ BiLSTM Model: PASSED")
        return True
        
    except Exception as e:
        print(f"✗ BiLSTM Model: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fcnn_model():
    """Test FCNN model loading"""
    print("\n" + "="*60)
    print("Testing FCNN Model (PyTorch Dense NN)")
    print("="*60)
    
    try:
        from app.models.fcnn_model import FCNNModel
        import torch
        
        model_path = base_path / "weather-soil-service" / "trained_models" / "fcnn_model.pth"
        print(f"Loading from: {model_path}")
        
        model = FCNNModel(str(model_path))
        print("✓ Model loaded successfully")
        
        # Test prediction with dummy soil properties (shape: 1, 8)
        test_data = torch.randn(1, 8)
        prediction = model.predict(test_data)
        
        print(f"✓ Prediction shape: {prediction.shape}")
        print(f"✓ Prediction: {prediction}")
        print("✅ FCNN Model: PASSED")
        return True
        
    except Exception as e:
        print(f"✗ FCNN Model: FAILED - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*60)
    print("  ML Models Validation Test Suite")
    print("="*60)
    
    results = {
        "ML VI Model": test_ml_vi_model(),
        "HVSI Model": test_hvsi_model(),
        "ENVI Model": test_envi_model(),
        "BiLSTM Model": test_bilstm_model(),
        "FCNN Model": test_fcnn_model()
    }
    
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)
    
    for model_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{model_name:.<30} {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 All models validated successfully!")
        print("✓ Models are ready to use in production")
    else:
        print("⚠ Some models failed validation")
        print("✗ Check errors above and fix before deployment")
    print("="*60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
