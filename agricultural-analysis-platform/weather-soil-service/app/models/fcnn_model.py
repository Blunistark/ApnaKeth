import torch
import torch.nn as nn

class FCNNNetwork(nn.Module):
    """The actual neural network architecture"""
    def __init__(self, input_size=8, num_classes=4):
        super(FCNNNetwork, self).__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, num_classes)
        )
    
    def forward(self, x):
        return self.network(x)


class FCNNModel:
    """Wrapper class for loading and using the FCNN model"""
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = self.load_model()
        self.model.eval()

    def load_model(self):
        """Load the trained FCNN model from the specified path"""
        # Create model architecture
        model = FCNNNetwork(input_size=8, num_classes=4)
        
        # Load saved state dict
        state_dict = torch.load(self.model_path, map_location=torch.device('cpu'))
        model.load_state_dict(state_dict)
        
        return model

    def predict(self, input_data):
        """Perform prediction using the loaded model"""
        self.model.eval()
        with torch.no_grad():
            if not isinstance(input_data, torch.Tensor):
                input_data = torch.tensor(input_data, dtype=torch.float32)
            predictions = self.model(input_data)
        return predictions

    def preprocess_input(self, raw_data):
        """Preprocess the raw input data for the model"""
        # Convert to tensor if needed
        if not isinstance(raw_data, torch.Tensor):
            return torch.tensor(raw_data, dtype=torch.float32)
        return raw_data

    def postprocess_output(self, model_output):
        """Postprocess the model output to a usable format"""
        # Convert to numpy for easier handling
        if isinstance(model_output, torch.Tensor):
            return model_output.cpu().numpy()
        return model_output