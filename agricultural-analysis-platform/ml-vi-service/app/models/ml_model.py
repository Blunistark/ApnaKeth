class MLVIModel:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = self.load_model()

    def load_model(self):
        import joblib
        return joblib.load(self.model_path)

    def predict(self, ndvi_data: list):
        import numpy as np
        ndvi_array = np.array(ndvi_data).reshape(-1, 1)
        predictions = self.model.predict(ndvi_array)
        return predictions

    def calculate_vegetation_health_score(self, ndvi_values: list) -> float:
        score = np.mean(ndvi_values) * 100  # Scale to 0-100
        return score

    def detect_stress_indicators(self, ndvi_values: list) -> dict:
        stress_indicators = {
            "drought": any(value < 0.2 for value in ndvi_values),
            "flood": any(value > 0.8 for value in ndvi_values),
        }
        return stress_indicators