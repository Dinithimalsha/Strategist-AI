import unittest
import sys
import os
import logging
from unittest.mock import Mock, patch

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from race_engineer import RaceEngineer

class TestMLAutomation(unittest.TestCase):
    def setUp(self):
        # Suppress logging during tests
        logging.getLogger().setLevel(logging.ERROR)
        
        # Mock dependencies
        with patch('voice_engine.VoiceEngine'), \
             patch('voice.speech_recognizer.SpeechRecognizer'), \
             patch('vision.screen_capture.ScreenCapture'), \
             patch('vision.hud_detector.HUDDetector'):
            self.engineer = RaceEngineer()
            
    def test_race_simulation_20_laps(self):
        """
        Simulate a 20-lap race segment to verify state evolution.
        Focus: Opponent Tracker Reset & Tire Wear Learning
        """
        print("\n=== Starting 20-Lap Automation Test ===")
        
        # Setup: Car 1 will pit on Lap 10
        car_index = 1
        
        # Initialize previous lap numbers for tracker logic
        for i in range(22):
            self.engineer.opponent_tracker.opponent_data[i] = {
                'tire_age': 0,
                'compound': 0,
                'last_pit_lap': 0,
                'pitted_last_lap': False,
                'current_lap': 0
            }

        for lap in range(1, 21):
            # --- 1. Lap Data Packet (Packet 2) ---
            packet = Mock()
            packet.header.packet_id = 2 
            packet.header.player_car_index = 0
            packet.lap_data = [Mock() for _ in range(22)]
            
            for i in range(22):
                packet.lap_data[i].current_lap_num = lap
                packet.lap_data[i].pit_status = 0
                packet.lap_data[i].car_position = i + 1
                packet.lap_data[i].last_lap_time = 80.0
                packet.lap_data[i].last_lap_time_in_ms = 80000 # 80s * 1000
                packet.lap_data[i].delta_to_car_in_front_in_ms = 1000
                packet.lap_data[i].sector1_time_in_ms = 25000
                packet.lap_data[i].sector2_time_in_ms = 25000
            
            # Car 1 Pit Logic
            if lap == 10:
                packet.lap_data[car_index].pit_status = 1 # Pitting
            elif lap == 11:
                # Just exited pits? 
                # In our logic: if pitted_last_lap and not is_pitting -> Reset
                packet.lap_data[car_index].pit_status = 0 
                
            self.engineer.process_packet(packet)
            
            # --- Verification ---
            tracker_age = self.engineer.opponent_tracker.get_tire_age(car_index)
            
            # Debug print
            # print(f"Lap {lap}: Car 1 Age {tracker_age} (Pit Status {packet.lap_data[car_index].pit_status})")

            if lap == 11:
                # Logic: Lap 10 (Pitting) -> Lap 11 (Not Pitting)
                # The update() runs. It sees pitted_last_lap=True, is_pitting=False.
                # Resets age to 0.
                # Then checks lap increment: 11 > 10 -> age becomes 1?
                # Let's check the implementation details.
                # If reset happens, age=0. Then lap increment happens?
                # Yes, in opponent_tracker.py:
                # 1. Check pit exit -> Reset to 0
                # 2. Check lap increment -> Increment
                # So on Lap 11, age should be 1 (0 + 1 for the new lap)
                self.assertLessEqual(tracker_age, 1, f"Lap {lap}: Tire age should be low after pit stop")
            
            elif lap > 11:
                # Age should be increasing
                self.assertGreater(tracker_age, 0)
                
            # --- 2. Car Damage Packet (Packet 10) ---
            # Feed tire wear data for Player (Car 0)
            damage_packet = Mock()
            damage_packet.header.packet_id = 10
            damage_packet.header.player_car_index = 0
            # Simulate non-linear wear: 2% * lap + extra
            wear = (lap * 2.0) + (lap * lap * 0.05) 
            damage_packet.car_damage_data = [Mock(tyres_wear=[wear] * 4)]
            
            # Mock State update for wear (normally handled in process_packet)
            self.engineer.state.tire_wear = [wear] * 4
            self.engineer.state.current_lap = lap
            
            self.engineer.process_packet(damage_packet)
            
        # --- Final Verification ---
        # 1. Tire Wear Predictor History
        history = self.engineer.tire_predictor.history.get(16, [])
        self.assertEqual(len(history), 20, "Should have 20 data points for tire wear")
        
        # 2. Tire Wear Model Training
        # With 20 points, it should have trained a model
        self.assertIn(16, self.engineer.tire_predictor.models, "Model should be trained")
        
        # 3. Prediction
        # Predict wear for Lap 25
        pred = self.engineer.tire_predictor.predict_wear(16, 25)
        self.assertGreater(pred, 0)
        print(f"Predicted Wear at Lap 25: {pred:.2f}%")
        
        print("=== Automation Test Passed ===")

if __name__ == '__main__':
    unittest.main()
