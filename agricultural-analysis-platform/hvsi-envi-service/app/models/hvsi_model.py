class HVSIModel:
    def __init__(self, model_path: str):
        from tensorflow.keras.models import load_model
        self.model = load_model(model_path)

    def predict(self, input_data):
        import numpy as np
        input_data = np.array(input_data)
        predictions = self.model.predict(input_data)
        return predictions

    def preprocess(self, raw_data):
        # Implement preprocessing steps specific to HVSI model
        processed_data = raw_data  # Placeholder for actual preprocessing
        return processed_data

    def evaluate(self, test_data, test_labels):
        loss, accuracy = self.model.evaluate(test_data, test_labels)
        return {"loss": loss, "accuracy": accuracy}