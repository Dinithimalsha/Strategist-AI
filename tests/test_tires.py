import unittest
from strategies.tires import TireStrategy

class TestTireStrategy(unittest.TestCase):
    def test_prediction(self):
        strategy = TireStrategy()
        
        # Feed linear wear data: 2% per lap
        # Lap 1: 2%
        strategy.update(1, 2.0)
        # Lap 2: 4%
        strategy.update(2, 4.0)
        # Lap 3: 6%
        strategy.update(3, 6.0)
        
        # y = 2x. We want y=70. x should be 35.
        # Allow small floating point error
        self.assertAlmostEqual(strategy.predicted_life, 35.0, delta=0.1)
        
    def test_advice(self):
        strategy = TireStrategy()
        strategy.predicted_life = 20.0
        
        # Current lap 18. 2 laps left.
        advice = strategy.get_advice(current_lap=18)
        self.assertIn("Box soon", advice)

if __name__ == '__main__':
    unittest.main()
