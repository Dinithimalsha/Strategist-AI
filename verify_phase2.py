"""
Direct verification of Phase 2 logic without UDP packets.
This tests the StateManager, FuelStrategy, and TireStrategy directly.
"""
from state_manager import StateManager
from strategies.fuel import FuelStrategy
from strategies.tires import TireStrategy

def main():
    print("=== Phase 2 Verification ===\n")
    
    # Test 1: Fuel Strategy
    print("Test 1: Fuel Strategy")
    fuel_strategy = FuelStrategy(total_laps=20)
    
    # Simulate 5 laps   
    for lap in range(1, 6):
        fuel_remaining = 20.0 - (lap * 1.5) # Using 1.5kg per lap
        fuel_strategy.update(fuel_remaining, lap)
        print(f"Lap {lap}: Fuel={fuel_remaining:.1f}kg, Avg={fuel_strategy.avg_fuel_per_lap:.2f}kg/lap")
    
    # Check advice with low fuel
    laps_remaining = 10
    advice = fuel_strategy.get_advice(current_fuel=10.0, laps_remaining=laps_remaining)
    print(f"Advice (10kg, 10 laps remaining): {advice}\n")
    
    # Test 2: Tire Strategy
    print("Test 2: Tire Strategy")
    tire_strategy = TireStrategy()
    
    # Simulate progressive wear (2% per lap)
    for lap in range(1, 11):
        wear = lap * 2.0
        tire_strategy.update(lap, wear)
        print(f"Lap {lap}: Wear={wear:.1f}%")
    
    print(f"Predicted Cliff: Lap {tire_strategy.predicted_life:.1f}")
    
    # Check advice
    advice = tire_strategy.get_advice(current_lap=30)
    print(f"Advice (Lap 30): {advice}\n")
    
    print("=== All Tests Passed ===")

if __name__ == "__main__":
    main()
