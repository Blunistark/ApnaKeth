import torch
import torch.nn as nn

class ENVINetwork(nn.Module):
    """The actual neural network architecture for spectral analysis"""
    def __init__(self, in_channels=13, num_classes=5):
        super(ENVINetwork, self).__init__()
        self.conv1 = nn.Conv2d(in_channels, 64, 3, padding=1)
        self.conv2 = nn.Conv2d(64, 128, 3, padding=1)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(128, num_classes)
    
    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = torch.relu(self.conv2(x))
        x = self.pool(x)
        x = x.view(x.size(0), -1)
        x = self.fc(x)
        return x


class ENVIModel:
    """Wrapper class for loading and using the ENVI model"""
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = self.load_model()
        self.model.eval()

    def load_model(self):
        """Load the trained ENVI model from the specified path"""
        # Create model architecture
        model = ENVINetwork(in_channels=13, num_classes=5)
        
        # Load saved state dict
        state_dict = torch.load(self.model_path, map_location=torch.device('cpu'))
        model.load_state_dict(state_dict)
        
        return model

    def predict(self, input_data):
        """Perform prediction using the loaded ENVI model"""
        self.model.eval()
        with torch.no_grad():
            if not isinstance(input_data, torch.Tensor):
                input_data = torch.tensor(input_data, dtype=torch.float32)
            predictions = self.model(input_data)
        return predictions

    def preprocess(self, raw_data):
        """Preprocess the raw data before feeding it into the model"""
        # Convert to tensor if needed
        if not isinstance(raw_data, torch.Tensor):
            return torch.tensor(raw_data, dtype=torch.float32)
        return raw_data

    def postprocess(self, predictions):
        """Postprocess the model predictions"""
        # Convert to numpy for easier handling
        if isinstance(predictions, torch.Tensor):
            return predictions.cpu().numpy()
        return predictions