import torch
from torch import nn

class BiLSTMNetwork(nn.Module):
    """The actual neural network architecture"""
    def __init__(self, input_size=9, hidden_size=128, output_size=3, num_layers=2):
        super(BiLSTMNetwork, self).__init__()
        self.lstm = nn.LSTM(
            input_size, 
            hidden_size, 
            num_layers=num_layers, 
            bidirectional=True, 
            batch_first=True
        )
        self.fc = nn.Linear(hidden_size * 2, output_size)  # Multiply by 2 for bidirectional

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        # Take the output from the last time step
        last_time_step = lstm_out[:, -1, :]
        output = self.fc(last_time_step)
        return output


class BiLSTMModel:
    """Wrapper class for loading and using the BiLSTM model"""
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = self.load_model()
        self.model.eval()

    def load_model(self):
        """Load the trained BiLSTM model from the specified path"""
        # Create model architecture
        model = BiLSTMNetwork(input_size=9, hidden_size=128, output_size=3, num_layers=2)
        
        # Load saved state dict
        state_dict = torch.load(self.model_path, map_location=torch.device('cpu'))
        model.load_state_dict(state_dict)
        
        return model

    def predict(self, x):
        """Make predictions"""
        self.model.eval()
        with torch.no_grad():
            if not isinstance(x, torch.Tensor):
                x = torch.tensor(x, dtype=torch.float32)
            return self.model(x)