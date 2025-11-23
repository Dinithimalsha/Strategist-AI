import numpy as np
from collections import deque

class TireStrategy:
    def __init__(self):
        # Store (lap_number, wear_percentage)
        self.wear_history = deque(maxlen=20) 
        self.predicted_life = None
        self.cliff_percentage = 70.0 # Tire performance drops off here

    def update(self, lap_number, mean_wear):
        """
        Updates tire wear history.
        mean_wear: Average wear of all 4 tires (0-100).
        """
        # Only add data point if it's a new lap or significant change? 
        # Actually, adding every lap is better for regression.
        # Let's avoid adding duplicate lap data, just take the wear at the end of the lap (or current)
        
        # Simple check: if we don't have data for this lap, add it.
        # Or better: just add data points periodically. 
        # For simplicity, let's assume this is called once per lap or we filter.
        
        if not self.wear_history or self.wear_history[-1][0] != lap_number:
             self.wear_history.append((lap_number, mean_wear))
             self._recalculate_prediction()

    def _recalculate_prediction(self):
        if len(self.wear_history) < 3:
            return

        data = np.array(self.wear_history)
        x = data[:, 0] # Laps
        y = data[:, 1] # Wear

        # Linear Regression: y = mx + c
        # We want to find x where y = 70
        
        A = np.vstack([x, np.ones(len(x))]).T
        m, c = np.linalg.lstsq(A, y, rcond=None)[0]

        if m > 0: # Wear is increasing
            # 70 = m * x + c  =>  x = (70 - c) / m
            self.predicted_life = (self.cliff_percentage - c) / m
        else:
            self.predicted_life = 999 # Infinite life (or error)

    def get_advice(self, current_lap):
        if self.predicted_life and self.predicted_life < 999:
            laps_left = self.predicted_life - current_lap
            if laps_left <= 3 and laps_left > 0:
                return f"Tires reaching cliff in {int(laps_left)} laps. Box soon."
            elif laps_left <= 0:
                return "Tires are dead. Box now!"
        return None
