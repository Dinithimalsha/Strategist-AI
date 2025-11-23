import logging

class OpponentTracker:
    """
    Tracks the state of opponent cars, specifically estimating hidden data
    like tire age and compound based on pit stop events.
    """
    
    def __init__(self):
        self.opponent_data = {} # Map: car_index -> dict
        # {
        #   'tire_age': int,
        #   'compound': int,
        #   'last_pit_lap': int,
        #   'pitted_last_lap': bool
        # }
        
    def update(self, packet):
        """
        Update tracker with new Lap Data packet.
        """
        for i in range(22): # Max cars
            try:
                car_lap = packet.lap_data[i]
                
                # Initialize if new
                if i not in self.opponent_data:
                    self.opponent_data[i] = {
                        'tire_age': 0,
                        'compound': 0, # Unknown
                        'last_pit_lap': 0,
                        'pitted_last_lap': False,
                        'current_lap': car_lap.current_lap_num
                    }
                
                data = self.opponent_data[i]
                current_lap = car_lap.current_lap_num
                
                # Check for Pit Stop (Status 1=Pitting, 2=In Pit Area)
                is_pitting = (car_lap.pit_status != 0)
                
                # If they were pitting last update but NOT now -> They just finished a stop
                # Or if pit_status is 2 (In Pit Area), we assume they changed tires
                if is_pitting and not data['pitted_last_lap']:
                    # They just entered pits
                    pass
                
                # Detect tire change event (simplified: if they leave pits)
                # In F1 telemetry, we don't get an explicit "tire changed" event for opponents easily.
                # We assume if they spent time in pits, they changed tires.
                if data['pitted_last_lap'] and not is_pitting:
                    # Just left pits -> Reset tire age
                    data['tire_age'] = 0
                    data['last_pit_lap'] = current_lap
                    logging.info(f"Car {i} pitted. Resetting tire age.")
                
                # Increment tire age if lap changed
                if current_lap > data['current_lap']:
                    data['tire_age'] += 1
                    data['current_lap'] = current_lap
                
                data['pitted_last_lap'] = is_pitting
                
            except IndexError:
                continue

    def get_tire_age(self, car_index):
        """Get estimated tire age for a car"""
        return self.opponent_data.get(car_index, {}).get('tire_age', 0)
