import logging
import os
try:
    from sklearn.ensemble import RandomForestClassifier
    import joblib
    import numpy as np
    import pandas as pd
    import sqlite3
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

class PitPredictor:
    """
    Predicts probability of an opponent pitting on the next lap.
    Uses a Random Forest Classifier trained on historical lap data.
    """
    
    def __init__(self, model_path="pit_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.is_ready = False
        
        if SKLEARN_AVAILABLE:
            self._load_model()
        else:
            logging.warning("scikit-learn not available. PitPredictor disabled.")

    def _load_model(self):
        """Load trained model if exists"""
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                self.is_ready = True
                logging.info("Pit Prediction Model loaded.")
            except Exception as e:
                logging.error(f"Failed to load model: {e}")
        else:
            logging.info("No trained model found. Training required.")

    def train(self, db_path="race_data.db"):
        """Train model from collected SQLite data"""
        if not SKLEARN_AVAILABLE:
            return False
            
        try:
            conn = sqlite3.connect(db_path)
            df = pd.read_sql_query("SELECT * FROM lap_data", conn)
            conn.close()
            
            if len(df) < 50:
                logging.warning("Not enough data to train (need 50+ laps)")
                return False
                
            # Features: Lap Number, Tire Age, Last Lap Time, Position, Weather
            # Target: Pitted (0/1)
            
            # Clean data
            df = df.dropna()
            
            X = df[['lap_number', 'tire_age', 'last_lap_time', 'position', 'weather']]
            y = df['pitted']
            
            self.model = RandomForestClassifier(n_estimators=100, max_depth=5)
            self.model.fit(X, y)
            
            joblib.dump(self.model, self.model_path)
            self.is_ready = True
            logging.info(f"Model trained on {len(df)} records. Accuracy: {self.model.score(X, y):.2f}")
            return True
            
        except Exception as e:
            logging.error(f"Training failed: {e}")
            return False

    def predict_pit_probability(self, lap_number, tire_age, last_lap_time, position, weather):
        """
        Predict probability of pitting next lap.
        Returns: float (0.0 to 1.0)
        """
        if not self.is_ready:
            # Fallback heuristic if no model
            if tire_age > 20: return 0.8
            return 0.1
            
        try:
            features = np.array([[lap_number, tire_age, last_lap_time, position, weather]])
            prob = self.model.predict_proba(features)[0][1] # Probability of class 1 (Pitted)
            return prob
        except Exception as e:
            logging.error(f"Prediction failed: {e}")
            return 0.0
