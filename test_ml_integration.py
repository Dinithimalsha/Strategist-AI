import unittest
from unittest.mock import Mock, MagicMock
from race_engineer import RaceEngineer
from ml.tire_predictor import TireWearPredictor
from strategies.opponent_tracker import OpponentTracker

class TestMLIntegration(unittest.TestCase):
    def setUp(self):
        # Mock dependencies to avoid starting threads/audio
        with unittest.mock.patch('voice_engine.VoiceEngine'), \
             unittest.mock.patch('voice.speech_recognizer.SpeechRecognizer'), \
             unittest.mock.patch('vision.screen_capture.ScreenCapture'):
            self.engineer = RaceEngineer()

    def test_components_initialized(self):
        """Verify ML components are loaded"""
        self.assertIsInstance(self.engineer.tire_predictor, TireWearPredictor)
        self.assertIsInstance(self.engineer.opponent_tracker, OpponentTracker)
        self.assertIsNotNone(self.engineer.pit_predictor)

    def test_tire_predictor_update(self):
        """Verify tire predictor receives updates"""
        # Mock state
        self.engineer.state.tire_wear = [20, 20, 20, 20]
        self.engineer.state.current_lap = 10
        
        # Mock packet ID 10 (Car Damage)
        packet = Mock()
        packet.header.packet_id = 10
        packet.car_damage_data = [Mock(tyres_wear=[20, 20, 20, 20])]
        
        # Run process_packet
        self.engineer.process_packet(packet)
        
        # Check if predictor has history
        # Compound 16 is hardcoded in race_engineer.py for now
        self.assertIn(16, self.engineer.tire_predictor.history)
        self.assertEqual(len(self.engineer.tire_predictor.history[16]), 1)
        self.assertEqual(self.engineer.tire_predictor.history[16][0], (10, 20.0))

    def test_opponent_tracker_update(self):
        """Verify opponent tracker updates"""
        # Mock packet ID 2 (Lap Data)
        packet = Mock()
        packet.header.packet_id = 2
        packet.header.player_car_index = 0
        
        # Mock lap data for opponent (Car 1)
        opponent_lap = Mock()
        opponent_lap.current_lap_num = 5
        opponent_lap.pit_status = 0
        opponent_lap.last_lap_time = 80.0
        opponent_lap.car_position = 2
        
        # Create list of 22 cars
        packet.lap_data = [Mock() for _ in range(22)]
        packet.lap_data[1] = opponent_lap
        
        # Run process_packet
        self.engineer.process_packet(packet)
        
        # Check tracker
        age = self.engineer.opponent_tracker.get_tire_age(1)
        self.assertEqual(age, 0) # Initial state

if __name__ == '__main__':
    unittest.main()
