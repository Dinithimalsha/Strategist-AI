from collections import defaultdict, deque
import logging

class OpponentProfiler:
    """
    Profile opponents by tracking their lap times and sector performance.
    """
    def __init__(self, track_top_n=3, history_size=5):
        """
        Args:
            track_top_n: Number of top rivals to track
            history_size: Number of laps to keep in history
        """
        self.track_top_n = track_top_n
        self.history_size = history_size
        
        # Store lap times: {car_index: deque([lap1, lap2, ...])}
        self.lap_times = defaultdict(lambda: deque(maxlen=history_size))
        
        # Store sector times: {car_index: {sector: deque([time1, time2, ...])}}
        self.sector_times = defaultdict(lambda: defaultdict(lambda: deque(maxlen=history_size)))
    
    def update(self, lap_data_packet):
        """Update opponent data from PacketLapData"""
        if not lap_data_packet:
            return
        
        for car_idx, lap_data in enumerate(lap_data_packet.lap_data):
            # Store lap time
            if lap_data.last_lap_time_in_ms > 0:
                lap_time_seconds = lap_data.last_lap_time_in_ms / 1000.0
                self.lap_times[car_idx].append(lap_time_seconds)
            
            # Store sector times (if available)
            if hasattr(lap_data, 'sector1_time_in_ms') and lap_data.sector1_time_in_ms > 0:
                self.sector_times[car_idx][1].append(lap_data.sector1_time_in_ms / 1000.0)
            if hasattr(lap_data, 'sector2_time_in_ms') and lap_data.sector2_time_in_ms > 0:
                self.sector_times[car_idx][2].append(lap_data.sector2_time_in_ms / 1000.0)
    
    def get_average_lap_time(self, car_idx):
        """Get average lap time for a car"""
        if car_idx not in self.lap_times or len(self.lap_times[car_idx]) == 0:
            return None
        return sum(self.lap_times[car_idx]) / len(self.lap_times[car_idx])
    
    def compare_sector_performance(self, player_idx, rival_idx, sector):
        """Compare sector performance between player and rival"""
        player_times = self.sector_times.get(player_idx, {}).get(sector, [])
        rival_times = self.sector_times.get(rival_idx, {}).get(sector, [])
        
        if not player_times or not rival_times:
            return None
        
        player_avg = sum(player_times) / len(player_times)
        rival_avg = sum(rival_times) / len(rival_times)
        
        delta = player_avg - rival_avg
        return delta  # Positive = player slower, Negative = player faster
    
    def get_weakest_sector(self, car_idx):
        """Find the weakest sector for a car (slowest relative to average)"""
        if car_idx not in self.sector_times:
            return None
        
        sector_avgs = {}
        for sector, times in self.sector_times[car_idx].items():
            if times:
                sector_avgs[sector] = sum(times) / len(times)  
        
        if not sector_avgs:
            return None
        
        # Find slowest sector
        slowest_sector = max(sector_avgs, key=sector_avgs.get)
        return slowest_sector
