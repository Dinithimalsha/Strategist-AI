import time

class TelemetryStream:
    """
    Converts RaceEngineer state to JSON format for frontend consumption.
    """
    @staticmethod
    def serialize(race_engineer):
        """
        Serialize current race state to JSON.
        """
        state = race_engineer.state
        race_context = race_engineer.race_context
        
        # Calculate average tire wear
        avg_tire_wear = sum(state.tire_wear) / 4.0 if sum(state.tire_wear) > 0 else 0
        
        # Build telemetry data
        data = {
            "timestamp": time.time(),
            "session": {
                "currentLap": state.current_lap,
                "totalLaps": state.total_laps,
                "sessionTime": state.session_time
            },
            "car": {
                "speed": state.car_speed,
                "position": race_context.player_position,
                "fuel": {
                    "remaining": state.fuel_remaining,
                    "avgConsumption": race_engineer.fuel_strategy.avg_fuel_per_lap,
                    "lapsRemaining": state.fuel_remaining / race_engineer.fuel_strategy.avg_fuel_per_lap if race_engineer.fuel_strategy.avg_fuel_per_lap > 0 else 0
                },
                "tires": {
                    "wear": {
                        "FL": state.tire_wear[0],
                        "FR": state.tire_wear[1],
                        "RL": state.tire_wear[2],
                        "RR": state.tire_wear[3]
                    },
                    "avgWear": avg_tire_wear,
                    "predictedLife": race_engineer.tire_strategy.predicted_life if race_engineer.tire_strategy.predicted_life else 0
                }
            },
            "raceContext": {
                "gapAhead": race_context.gap_to_car_ahead,
                "gapBehind": race_context.gap_to_car_behind,
                "carAheadIndex": race_context.car_ahead_index,
                "carBehindIndex": race_context.car_behind_index
            },
            "incidents": {
                "safetyCarStatus": state.safety_car_status,
                "yellowFlag": state.yellow_flag
            }
        }
        
        return data
