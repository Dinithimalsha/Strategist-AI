import unittest
from strategies.fuel import FuelStrategy

class TestFuelStrategy(unittest.TestCase):
    def test_fuel_consumption(self):
        strategy = FuelStrategy(total_laps=50)
        
        # Lap 1 start
        strategy.update(100.0, 1)
        # Lap 2 start (used 2kg)
        strategy.update(98.0, 2)
        
        self.assertEqual(strategy.avg_fuel_per_lap, 2.0)
        
        # Lap 3 start (used 1.5kg)
        strategy.update(96.5, 3)
        
        # Avg should be (2.0 + 1.5) / 2 = 1.75
        self.assertEqual(strategy.avg_fuel_per_lap, 1.75)

    def test_advice_shortage(self):
        strategy = FuelStrategy(total_laps=10)
        strategy.avg_fuel_per_lap = 2.0
        
        # 5 laps left, need 10kg. Have 8kg. Diff = -2.
        advice = strategy.get_advice(current_fuel=8.0, laps_remaining=5)
        self.assertIn("Critical fuel", advice)

if __name__ == '__main__':
    unittest.main()
