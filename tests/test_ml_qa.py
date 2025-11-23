import unittest
import numpy as np
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from unittest.mock import Mock, patch
from ml.tire_predictor import TireWearPredictor
from strategies.opponent_tracker import OpponentTracker
from ml.pit_predictor import PitPredictor

class TestMLQA(unittest.TestCase):
    """
    QA-Level tests for Machine Learning components.
    Focuses on edge cases, error handling, and data integrity.
    """

    def setUp(self):
        self.tire_predictor = TireWearPredictor()
        self.opponent_tracker = OpponentTracker()
        self.pit_predictor = PitPredictor()

    # === Tire Wear Predictor QA ===
    def test_tire_predictor_insufficient_data(self):
        """Test prediction with too few data points"""
        # Only 2 points, need 5 to train
        self.tire_predictor.update(16, 1.0, 2.0)
        self.tire_predictor.update(16, 2.0, 4.0)
        
        # Should fallback to linear extrapolation
        pred = self.tire_predictor.predict_wear(16, 10.0)
        self.assertGreater(pred, 0)
        self.assertLess(pred, 100)

    def test_tire_predictor_bounds(self):
        """Test that predictions stay within 0-100%"""
        # Train a model that would naturally explode
        # e.g. exponential growth
        for i in range(10):
            self.tire_predictor.update(16, float(i), float(i**2))
            
        # Predict far future
        pred = self.tire_predictor.predict_wear(16, 1000.0)
        self.assertLessEqual(pred, 100.0)
        self.assertGreaterEqual(pred, 0.0)

    def test_tire_predictor_duplicate_updates(self):
        """Test handling of duplicate data points (same lap)"""
        self.tire_predictor.update(16, 1.0, 2.0)
        self.tire_predictor.update(16, 1.0, 2.0) # Duplicate
        
        self.assertEqual(len(self.tire_predictor.history[16]), 1)

    # === Opponent Tracker QA ===
    def test_opponent_tracker_new_car(self):
        """Test tracking a car that appears mid-session"""
        packet = Mock()
        packet.lap_data = [Mock() for _ in range(22)]
        for i in range(22):
            packet.lap_data[i].current_lap_num = 0
            packet.lap_data[i].pit_status = 0
            
        # Car 5 appears
        packet.lap_data[5].current_lap_num = 10
        packet.lap_data[5].pit_status = 0
        
        self.opponent_tracker.update(packet)
        
        # Should be initialized
        self.assertIn(5, self.opponent_tracker.opponent_data)
        self.assertEqual(self.opponent_tracker.get_tire_age(5), 0)

    def test_opponent_tracker_pit_cycle(self):
        """Test full pit cycle detection"""
        packet = Mock()
        packet.lap_data = [Mock() for _ in range(22)]
        for i in range(22):
            packet.lap_data[i].current_lap_num = 0
            packet.lap_data[i].pit_status = 0
            
        car = packet.lap_data[1]
        car.current_lap_num = 10
        
        # 1. Driving
        car.pit_status = 0
        self.opponent_tracker.update(packet)
        
        # 2. Entering Pits
        car.pit_status = 1
        self.opponent_tracker.update(packet)
        self.assertTrue(self.opponent_tracker.opponent_data[1]['pitted_last_lap'])
        
        # 3. In Pits
        car.pit_status = 2
        self.opponent_tracker.update(packet)
        
        # 4. Leaving Pits (Reset Trigger)
        car.pit_status = 0
        self.opponent_tracker.update(packet)
        
        self.assertEqual(self.opponent_tracker.get_tire_age(1), 0)
        self.assertEqual(self.opponent_tracker.opponent_data[1]['last_pit_lap'], 10)

    def test_opponent_tracker_lap_increment(self):
        """Test tire age increments with laps"""
        packet = Mock()
        # Create mocks but ensure current_lap_num is an integer
        packet.lap_data = [Mock() for _ in range(22)]
        for i in range(22):
            packet.lap_data[i].current_lap_num = 0
            packet.lap_data[i].pit_status = 0
            
        car = packet.lap_data[1]
        
        # Lap 10
        car.current_lap_num = 10
        self.opponent_tracker.update(packet)
        
        # Lap 11
        car.current_lap_num = 11
        self.opponent_tracker.update(packet)
        
        self.assertEqual(self.opponent_tracker.get_tire_age(1), 1)

    # === Pit Predictor QA ===
    def test_pit_predictor_no_model(self):
        """Test behavior when no model is loaded"""
        # Force no model
        self.pit_predictor.is_ready = False
        
        # Should return heuristic
        prob = self.pit_predictor.predict_pit_probability(10, 25, 80.0, 1, 0)
        self.assertEqual(prob, 0.8) # Heuristic for old tires

    def test_pit_predictor_invalid_inputs(self):
        """Test robustness against bad inputs"""
        self.pit_predictor.is_ready = False
        # Negative tire age
        prob = self.pit_predictor.predict_pit_probability(10, -5, 80.0, 1, 0)
        self.assertEqual(prob, 0.1) # Default heuristic

if __name__ == '__main__':
    unittest.main()
