import logging
import numpy as np
try:
    from sklearn.preprocessing import PolynomialFeatures
    from sklearn.linear_model import LinearRegression
    from sklearn.pipeline import make_pipeline
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

class TireWearPredictor:
    """
    Predicts future tire wear using Polynomial Regression.
    Tire wear is non-linear (accelerates as rubber degrades).
    """
    
    def __init__(self):
        self.models = {} # Map: compound_id -> model
        self.history = {} # Map: compound_id -> list of (laps, wear_%)
        
    def update(self, compound_id, laps_driven, wear_percentage):
        """
        Add a data point to the history for this compound.
        Args:
            compound_id: int (e.g., 16=Soft, 17=Medium, 18=Hard)
            laps_driven: float
            wear_percentage: float (0.0 to 100.0)
        """
        if compound_id not in self.history:
            self.history[compound_id] = []
            
        # Avoid duplicate points for the same lap
        if self.history[compound_id] and self.history[compound_id][-1][0] == laps_driven:
            return
            
        self.history[compound_id].append((laps_driven, wear_percentage))
        
        # Retrain if we have enough data (e.g., every 5 laps)
        if len(self.history[compound_id]) >= 5 and len(self.history[compound_id]) % 5 == 0:
            self._train(compound_id)

    def _train(self, compound_id):
        """Train a polynomial regression model for this compound"""
        if not SKLEARN_AVAILABLE:
            return

        data = np.array(self.history[compound_id])
        X = data[:, 0].reshape(-1, 1) # Laps
        y = data[:, 1] # Wear
        
        # Degree 2 polynomial (parabolic curve) fits tire wear well
        model = make_pipeline(PolynomialFeatures(degree=2), LinearRegression())
        model.fit(X, y)
        
        self.models[compound_id] = model
        logging.info(f"Tire Model trained for compound {compound_id}. Points: {len(data)}")

    def predict_wear(self, compound_id, target_lap):
        """
        Predict wear percentage at a future lap.
        Returns: float (wear %)
        """
        if not SKLEARN_AVAILABLE or compound_id not in self.models:
            # Fallback: Linear extrapolation if no model
            if compound_id in self.history and len(self.history[compound_id]) > 1:
                last_laps, last_wear = self.history[compound_id][-1]
                prev_laps, prev_wear = self.history[compound_id][-5] if len(self.history[compound_id]) > 5 else self.history[compound_id][0]
                
                rate = (last_wear - prev_wear) / (last_laps - prev_laps) if last_laps > prev_laps else 1.5
                return last_wear + (rate * (target_lap - last_laps))
            return 0.0

        model = self.models[compound_id]
        prediction = model.predict([[target_lap]])[0]
        return max(0.0, min(100.0, prediction)) # Clamp 0-100

    def get_remaining_life(self, compound_id, current_laps, current_wear, limit=70.0):
        """
        Calculate how many laps until wear reaches the limit.
        """
        # Simple iterative search (fast enough for 100 laps)
        for lap in range(int(current_laps), int(current_laps) + 50):
            pred = self.predict_wear(compound_id, lap)
            if pred >= limit:
                return lap - current_laps
        return 50 # >50 laps remaining
