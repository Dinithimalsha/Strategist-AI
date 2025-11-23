class PitStrategy:
    """
    Detects undercut and overcut opportunities based on race context.
    """
    def __init__(self):
        self.pit_stop_time_loss = 20.0  # seconds (typical F1 pit stop)
        self.undercut_gap_threshold = 2.5  # seconds
        self.overcut_gap_threshold = 3.0  # seconds
        self.fresh_tire_advantage = 1.0  # seconds per lap (conservative estimate)
        
        # Track if rival recently pitted
        self.rival_pit_detected = {}  # {car_index: lap_number}
        
    def detect_undercut_opportunity(self, race_context, player_tire_age, current_lap):
        """
        Detect if we should undercut the car ahead.
        
        Conditions:
        - Gap to car ahead < 2.5s
        - Our tires are reasonable (not critical yet)
        - Car ahead potentially on older tires
        """
        if race_context.gap_to_car_ahead == 999.0:
            return None  # No car ahead
        
        if race_context.gap_to_car_ahead > self.undercut_gap_threshold:
            return None  # Gap too large
        
        # Check if we're in a reasonable pit window (not too early)
        if current_lap < 10:
            return None  # Too early to pit
        
        # If gap is close, suggest undercut
        if race_context.gap_to_car_ahead < self.undercut_gap_threshold:
            return f"Gap to P{race_context.player_position - 1} is {race_context.gap_to_car_ahead:.1f}s. Consider undercutting. Box this lap."
        
        return None
    
    def detect_overcut_response(self, race_context, player_tire_life, current_lap):
        """
        Detect if rival ahead just pitted and we should stay out (overcut).
        
        This is a simplified version. In reality, we'd need to detect
        when the rival's lap time suddenly increases (pit lap).
        """
        # Simplified: Check if gap suddenly increased (rival pitted)
        # In a real implementation, we'd track lap-by-lap gap changes
        
        if race_context.gap_to_car_ahead > 10.0 and race_context.gap_to_car_ahead < 25.0:
            # Gap is in "pit window" range (rival might have just pitted)
            # If our tire life is good, stay out
            if player_tire_life > 60.0:  # 60% life remaining
                return "Rival ahead may have pitted. Staying out to overcut. Push on these tires."
        
        return None
    
    def detect_pit_response_to_behind(self, race_context, current_lap):
        """
        Detect if car behind is getting close and might undercut us.
        """
        if race_context.gap_to_car_behind == 999.0:
            return None
        
        if race_context.gap_to_car_behind < 2.0:
            return f"Car behind is {race_context.gap_to_car_behind:.1f}s back. Risk of being undercut. Consider pitting soon."
        
        return None
