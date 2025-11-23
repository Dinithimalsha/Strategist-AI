import numpy as np
from collections import deque
import logging

class StressLevel:
    LOW = 0      # Calm, straight line
    MEDIUM = 1   # Normal cornering
    HIGH = 2     # Fighting car, heavy braking, overtaking

class InputAnalyzer:
    """
    Analyzes driver inputs (steering, throttle, brake) to estimate cognitive load/stress.
    Uses input jitter (variance) as a proxy for stress.
    """
    
    def __init__(self, window_size=20):
        """
        Args:
            window_size: Number of samples to keep for variance calculation (approx 1 sec at 20Hz)
        """
        self.window_size = window_size
        self.steering_history = deque(maxlen=window_size)
        self.throttle_history = deque(maxlen=window_size)
        self.brake_history = deque(maxlen=window_size)
        
        self.current_stress_level = StressLevel.LOW
        
        # Thresholds (tunable)
        self.steering_var_threshold = 0.05  # High variance = fighting wheel
        self.brake_threshold = 0.8          # Heavy braking = high focus
        
    def update(self, packet):
        """
        Update with new telemetry packet.
        Args:
            packet: Telemetry packet (ID 6)
        """
        idx = packet.header.player_car_index
        telemetry = packet.car_telemetry_data[idx]
        
        # Normalize inputs
        steering = telemetry.steer # -1.0 to 1.0
        throttle = telemetry.throttle # 0.0 to 1.0
        brake = telemetry.brake # 0.0 to 1.0
        
        self.steering_history.append(steering)
        self.throttle_history.append(throttle)
        self.brake_history.append(brake)
        
        self._analyze_stress()
        
    def _analyze_stress(self):
        """Calculate stress level based on history"""
        if len(self.steering_history) < self.window_size:
            return
            
        # Calculate variance
        steering_var = np.var(self.steering_history)
        avg_brake = np.mean(self.brake_history)
        
        # Determine stress
        # 1. Heavy braking is always high stress (corner entry)
        if avg_brake > self.brake_threshold:
            self.current_stress_level = StressLevel.HIGH
            return
            
        # 2. High steering variance (fighting the car / rapid corrections)
        if steering_var > self.steering_var_threshold:
            self.current_stress_level = StressLevel.HIGH
            return
            
        # 3. Moderate steering variance (normal cornering)
        if steering_var > 0.01:
            self.current_stress_level = StressLevel.MEDIUM
            return
            
        # 4. Low variance (straight line)
        self.current_stress_level = StressLevel.LOW

    def get_stress_level(self):
        return self.current_stress_level
