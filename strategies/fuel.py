from collections import deque

class FuelStrategy:
    def __init__(self, total_laps):
        self.total_laps = total_laps
        self.fuel_history = deque(maxlen=5) # Keep last 5 laps for rolling average
        self.current_lap_fuel_start = None
        self.last_lap_number = 0
        self.avg_fuel_per_lap = 0.0

    def update(self, current_fuel, current_lap):
        """
        Updates the fuel state. Should be called every frame or periodically.
        """
        # Detect new lap
        if current_lap > self.last_lap_number:
            if self.current_lap_fuel_start is not None:
                used_fuel = self.current_lap_fuel_start - current_fuel
                if used_fuel > 0:
                    self.fuel_history.append(used_fuel)
                    self.avg_fuel_per_lap = sum(self.fuel_history) / len(self.fuel_history)
            
            self.current_lap_fuel_start = current_fuel
            self.last_lap_number = current_lap

        # Initialize if first run
        if self.current_lap_fuel_start is None:
            self.current_lap_fuel_start = current_fuel
            self.last_lap_number = current_lap

    def get_advice(self, current_fuel, laps_remaining):
        """
        Returns strategic advice based on fuel state.
        """
        if self.avg_fuel_per_lap <= 0:
            return None

        fuel_needed = laps_remaining * self.avg_fuel_per_lap
        fuel_diff = current_fuel - fuel_needed

        if fuel_diff < -1.0: # Short by more than 1kg
            return "Critical fuel. Lift and coast extensively."
        elif fuel_diff < 0: # Short by a bit
            return "Fuel tight. Lift and coast into heavy braking zones."
        elif fuel_diff > 2.0: # Excess fuel
            return "Fuel is safe. Use rich mix."
        
        return None
