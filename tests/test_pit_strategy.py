import unittest
from strategies.race_context import RaceContext
from strategies.pit_strategy import PitStrategy
from unittest.mock import Mock

class TestPitStrategy(unittest.TestCase):
    def setUp(self):
        self.pit_strategy = PitStrategy()
        self.race_context = Mock(spec=RaceContext)
        
    def test_undercut_opportunity_detected(self):
        """Test that undercut is suggested when gap is small."""
        self.race_context.gap_to_car_ahead = 2.1  # Close gap
        self.race_context.player_position = 2  # P2
        
        result = self.pit_strategy.detect_undercut_opportunity(
            self.race_context, player_tire_age=15, current_lap=20
        )
        
        self.assertIsNotNone(result)
        self.assertIn("undercut", result.lower())
    
    def test_undercut_not_detected_large_gap(self):
        """Test that undercut is NOT suggested when gap is too large."""
        self.race_context.gap_to_car_ahead = 5.0  # Large gap
        self.race_context.player_position = 2
        
        result = self.pit_strategy.detect_undercut_opportunity(
            self.race_context, player_tire_age=15, current_lap=20
        )
        
        self.assertIsNone(result)
    
    def test_undercut_not_detected_too_early(self):
        """Test that undercut is NOT suggested too early in race."""
        self.race_context.gap_to_car_ahead = 2.0
        self.race_context.player_position = 2
        
        result = self.pit_strategy.detect_undercut_opportunity(
            self.race_context, player_tire_age=5, current_lap=5  # Too early
        )
        
        self.assertIsNone(result)
    
    def test_threat_from_behind(self):
        """Test detection of undercut threat from car behind."""
        self.race_context.gap_to_car_behind = 1.8  # Close
        
        result = self.pit_strategy.detect_pit_response_to_behind(
            self.race_context, current_lap=25
        )
        
        self.assertIsNotNone(result)
        self.assertIn("behind", result.lower())

if __name__ == '__main__':
    unittest.main()
