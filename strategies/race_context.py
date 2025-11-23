from collections import deque

class RaceContext:
    """
    Tracks race context: positions, gaps, and opponent performance.
    """
    def __init__(self):
        self.player_position = 0
        self.total_cars = 20
        self.gap_to_car_ahead = 999.0  # seconds
        self.gap_to_car_behind = 999.0  # seconds
        self.car_ahead_index = -1
        self.car_behind_index = -1
        
        # Track last lap times for each car
        self.last_lap_times = {}  # {car_index: deque of last 3 lap times}
        
    def update(self, lap_data_packet, player_index):
        """
        Update race context from LapData packet.
        """
        # Get all lap data
        lap_data_list = lap_data_packet.lap_data
        
        # Build position map: {position: car_index}
        position_map = {}
        for idx, car_lap_data in enumerate(lap_data_list):
            pos = car_lap_data.car_position
            if pos > 0:  # Valid position
                position_map[pos] = idx
        
        # Find player position
        player_lap_data = lap_data_list[player_index]
        self.player_position = player_lap_data.car_position
        
        # Find car ahead
        if self.player_position > 1:
            ahead_pos = self.player_position - 1
            if ahead_pos in position_map:
                self.car_ahead_index = position_map[ahead_pos]
                # Gap is stored in lap_data as delta to car in front
                self.gap_to_car_ahead = abs(player_lap_data.delta_to_car_in_front_in_ms) / 1000.0
            else:
                self.gap_to_car_ahead = 999.0
        else:
            self.gap_to_car_ahead = 999.0  # Leading the race
            self.car_ahead_index = -1
        
        # Find car behind
        if self.player_position < len(position_map):
            behind_pos = self.player_position + 1
            if behind_pos in position_map:
                self.car_behind_index = position_map[behind_pos]
                # Gap to car behind is their delta to us
                behind_lap_data = lap_data_list[self.car_behind_index]
                self.gap_to_car_behind = abs(behind_lap_data.delta_to_car_in_front_in_ms) / 1000.0
            else:
                self.gap_to_car_behind = 999.0
        else:
            self.gap_to_car_behind = 999.0  # Last place
            self.car_behind_index = -1
        
        # Track lap times
        for idx, car_lap_data in enumerate(lap_data_list):
            last_lap_time = car_lap_data.last_lap_time_in_ms / 1000.0
            if last_lap_time > 0:  # Valid lap time
                if idx not in self.last_lap_times:
                    self.last_lap_times[idx] = deque(maxlen=3)
                self.last_lap_times[idx].append(last_lap_time)
    
    def get_average_lap_time(self, car_index):
        """Get average lap time for a car (last 3 laps)."""
        if car_index in self.last_lap_times and len(self.last_lap_times[car_index]) > 0:
            return sum(self.last_lap_times[car_index]) / len(self.last_lap_times[car_index])
        return None
