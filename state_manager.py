class StateManager:
    def __init__(self):
        self.current_lap = 0
        self.total_laps = 60 # Default, should be updated from Session packet
        self.fuel_remaining = 0.0
        self.tire_wear = [0.0, 0.0, 0.0, 0.0] # FL, FR, RL, RR
        self.car_speed = 0.0
        self.session_time = 0.0
        
        # Incident tracking
        self.safety_car_status = 0  # 0=none, 1=full, 2=virtual
        self.yellow_flag = False
        self.lap_data_packet = None  # Store for race context
        
    def update_telemetry(self, packet):
        # packet is PacketCarTelemetryData
        idx = packet.header.player_car_index
        car_data = packet.car_telemetry_data[idx]
        
        self.car_speed = car_data.speed
        # Note: Fuel is in CarStatus, not Telemetry. 
        # Tire wear is in CarStatus (F1 23) or CarDamage (F1 23)? 
        # Checking docs: Wear is in CarDamageData. Fuel is in CarStatusData.
        
    def update_car_status(self, packet):
        # packet is PacketCarStatusData
        idx = packet.header.player_car_index
        car_data = packet.car_status_data[idx]
        self.fuel_remaining = car_data.fuel_in_tank
        
    def update_car_damage(self, packet):
        # packet is PacketCarDamageData
        idx = packet.header.player_car_index
        car_data = packet.car_damage_data[idx]
        self.tire_wear = [
            car_data.tyres_wear[0],
            car_data.tyres_wear[1],
            car_data.tyres_wear[2],
            car_data.tyres_wear[3]
        ]

    def update_session(self, packet):
        self.total_laps = packet.total_laps
        self.session_time = packet.header.session_time
        
        # Track session flags for incidents
        # Safety car status: 0=none, 1=full, 2=virtual
        self.safety_car_status = packet.safety_car_status
        
        # Track flags (yellow, red, etc.)
        # These are in marshal zones, we'll track if any yellow flag exists
        self.yellow_flag = False
        for zone in packet.marshal_zones:
            if zone.zone_flag == 1:  # Yellow flag
                self.yellow_flag = True
                break
    
    def update_lap_data(self, packet):
        """Store the lap data packet for race context."""
        self.lap_data_packet = packet
