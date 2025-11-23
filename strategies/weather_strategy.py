import logging

class WeatherStrategy:
    """
    Analyze weather conditions and provide strategy advice.
    """
    def __init__(self):
        self.current_weather = None
        self.rain_probability = 0
        self.track_temperature = 0
        self.air_temperature = 0
    
    def update(self, session_data):
        """Update weather data from PacketSessionData"""
        if not session_data:
            return
        
        self.current_weather = session_data.weather
        self.track_temperature = session_data.track_temperature
        self.air_temperature = session_data.air_temperature
        
        # Rain probability (if available in future packet versions)
        # For now, detect rain from weather type
        if hasattr(session_data, 'forecast_accuracy'):
            self.rain_probability = self._estimate_rain_probability(session_data)
    
    def _estimate_rain_probability(self, session_data):
        """Estimate rain probability from weather data"""
        # Weather types: 0 = clear, 1 = light cloud, 2 = overcast, 
        # 3 = light rain, 4 = heavy rain, 5 = storm
        weather = session_data.weather
        
        if weather >= 3:  # Already raining
            return 100
        elif weather == 2:  # Overcast
            return 60
        elif weather == 1:  # Light cloud
            return 20
        else:  # Clear
            return 5
    
    def should_change_strategy(self, tire_life_percent, current_lap):
        """
        Determine if weather warrants a strategy change.
        
        Returns:
            str: Advice message or None
        """
        # If rain is imminent and tires are old, stay out to change directly to inters
        if self.rain_probability > 60 and tire_life_percent < 40:
            return f"Rain probability {self.rain_probability}%. Stay out, prepare for Intermediates."
        
        # If already raining and on slicks, recommend immediate pit
        if self.current_weather and self.current_weather >= 3:
            return "It's raining! Box for Intermediates immediately."
        
        return None
    
    def get_weather_status(self):
        """Get current weather status"""
        weather_names = {
            0: "Clear",
            1: "Light Cloud",
            2: "Overcast",
            3: "Light Rain",
            4: "Heavy Rain",
            5: "Storm"
        }
        
        weather_name = weather_names.get(self.current_weather, "Unknown")
        return f"{weather_name}, Track: {self.track_temperature}°C, Air: {self.air_temperature}°C"
