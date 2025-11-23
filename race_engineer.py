from state_manager import StateManager
from strategies.fuel import FuelStrategy
from strategies.tires import TireStrategy
from strategies.race_context import RaceContext
from strategies.pit_strategy import PitStrategy
from voice_engine import VoiceEngine
from audio_manager import AudioManager, Priority
from biometrics.input_analyzer import StressLevel
import logging
import asyncio

# Phase 5: WebSocket streaming
try:
    from api.stream_manager import StreamManager
    from api.telemetry_stream import TelemetryStream
    WEBSOCKET_AVAILABLE = True
except ImportError:
    WEBSOCKET_AVAILABLE = False
    logging.warning("WebSocket streaming not available. Run FastAPI server separately.")

# Phase 6: Voice Input
try:
    from voice.speech_recognizer import SpeechRecognizer
    from voice.wake_word_detector import WakeWordDetector
    from voice.intent_parser import IntentParser
    VOICE_INPUT_AVAILABLE = True
except ImportError:
    VOICE_INPUT_AVAILABLE = False
    logging.warning("Voice input not available. Install vosk and pyaudio.")

class RaceEngineer:
    def __init__(self):
        self.state = StateManager()
        self.fuel_strategy = FuelStrategy(total_laps=60)
        self.tire_strategy = TireStrategy()
        
        # Phase 4: Race Context and Pit Strategy
        self.race_context = RaceContext()
        self.pit_strategy = PitStrategy()
        
        # Voice Interface
        self.voice_engine = VoiceEngine()
        self.voice_engine.start()
        self.audio_manager = AudioManager(self.voice_engine, cooldown_seconds=5.0)
        
        # Phase 5: WebSocket Streaming
        if WEBSOCKET_AVAILABLE:
            self.stream_manager = StreamManager()
            self.stream_enabled = True
        else:
            self.stream_manager = None
            self.stream_enabled = False
        
        # Phase 6: Voice Input
        if VOICE_INPUT_AVAILABLE:
            try:
                self.speech_recognizer = SpeechRecognizer()
                self.wake_word_detector = WakeWordDetector()
                self.intent_parser = IntentParser()
                self.speech_recognizer.start()
                self.voice_input_enabled = True
                logging.info("Voice input system enabled")
                # Start voice processing thread
                import threading
                self.voice_thread = threading.Thread(target=self._process_voice_commands, daemon=True)
                self.voice_thread.start()
            except Exception as e:
                logging.error(f"Failed to initialize voice input: {e}")
                self.voice_input_enabled = False
        else:
            self.voice_input_enabled = False

        # Phase 8: Computer Vision (v3.0)
        try:
            from vision.screen_capture import ScreenCapture
            from vision.hud_detector import HUDDetector
            self.vision_enabled = True
            self.screen_capture = ScreenCapture(target_fps=10)
            self.hud_detector = HUDDetector()
            self.screen_capture.start()
            logging.info("Vision system enabled (Screen Capture + HUD Detector)")
            
            # Start vision processing thread
            import threading
            self.vision_thread = threading.Thread(target=self._process_vision_loop, daemon=True)
            self.vision_thread.start()
            
        except ImportError as e:
            logging.warning(f"Vision system not available: {e}")
            self.vision_enabled = False
        except Exception as e:
            logging.error(f"Failed to initialize vision system: {e}")
            self.vision_enabled = False

        # Phase 9: Biometrics (Input Analysis)
        from biometrics.input_analyzer import InputAnalyzer
        self.input_analyzer = InputAnalyzer()

        # Phase 10: Machine Learning (Data Collection)
        from ml.data_collector import DataCollector
        from ml.pit_predictor import PitPredictor
        from ml.tire_predictor import TireWearPredictor
        from strategies.opponent_tracker import OpponentTracker
        
        self.data_collector = DataCollector()
        self.pit_predictor = PitPredictor()
        self.tire_predictor = TireWearPredictor()
        self.opponent_tracker = OpponentTracker()
        
    def process_packet(self, packet):
        packet_id = packet.header.packet_id
        
        # Update State
        if packet_id == 6: # Telemetry
            self.state.update_telemetry(packet)
            
            # Phase 9: Biometrics Update
            self.input_analyzer.update(packet)
            stress_level = self.input_analyzer.get_stress_level()
            is_high_stress = (stress_level == StressLevel.HIGH)
            self.audio_manager.set_stress_level(is_high_stress)
            
        elif packet_id == 7: # Car Status
            self.state.update_car_status(packet)
            # Update Fuel Strategy
            self.fuel_strategy.update(self.state.fuel_remaining, self.state.current_lap)
        elif packet_id == 10: # Car Damage
            self.state.update_car_damage(packet)
            # Update Tire Strategy
            avg_wear = sum(self.state.tire_wear) / 4.0
            self.tire_strategy.update(self.state.current_lap, avg_wear)
            
            # Update ML Tire Predictor
            # Assuming compound 16 (Soft) for now as we don't have compound in Damage packet
            # Ideally we get compound from Session packet or setup
            current_compound = 16 
            self.tire_predictor.update(current_compound, self.state.current_lap, avg_wear)
        elif packet_id == 1: # Session
            self.state.update_session(packet)
            self.fuel_strategy.total_laps = self.state.total_laps
        elif packet_id == 2: # Lap Data
             idx = packet.header.player_car_index
             self.state.current_lap = packet.lap_data[idx].current_lap_num
             # Update race context
             self.state.update_lap_data(packet)
             self.race_context.update(packet, idx)
             
             # Phase 7: Opponent Profiling
             if hasattr(self, 'opponent_profiler'):
                 self.opponent_profiler.update(packet)
                 
             # Phase 10: Data Collection & ML Updates
             # Update Opponent Tracker (State Estimation)
             self.opponent_tracker.update(packet)
             
             # Log data when a car finishes a lap
             if not hasattr(self, 'last_logged_laps'):
                 self.last_logged_laps = {}
             
             for i in range(22): # Check all cars
                 try:
                     car_lap = packet.lap_data[i]
                     current_lap = car_lap.current_lap_num
                     
                     # Initialize if new car
                     if i not in self.last_logged_laps:
                         self.last_logged_laps[i] = current_lap
                         continue
                         
                     # If lap number increased, they finished a lap
                     if current_lap > self.last_logged_laps[i]:
                         # Get estimated tire info from OpponentTracker
                         tire_age = self.opponent_tracker.get_tire_age(i)
                         compound = 0 # Still hard to guess without visual confirmation
                         
                         self.data_collector.log_lap(
                             car_index=i,
                             lap_number=self.last_logged_laps[i],
                             tire_compound=compound,
                             tire_age=tire_age,
                             last_lap_time=car_lap.last_lap_time,
                             position=car_lap.car_position,
                             gap_ahead=0.0, 
                             weather=self.state.weather_forecast[0].weather if self.state.weather_forecast else 0,
                             track_temp=self.state.track_temperature,
                             pitted=(car_lap.pit_status != 0)
                         )
                         
                         self.last_logged_laps[i] = current_lap
                         
                         # Run ML Inference for this car
                         if i != packet.header.player_car_index:
                             self._check_opponent_prediction(i, car_lap, tire_age)
                             
                 except IndexError:
                     continue
                 except Exception as e:
                     logging.error(f"Error logging lap for car {i}: {e}")
                     continue

        # Update busy state based on G-force (if telemetry has it)
        # For now, we'll skip this detection in Phase 3
        # self.audio_manager.set_busy_state(is_busy)
        
        # === Phase 4: Incident Detection ===
        # Check for safety car or yellow flags (CRITICAL priority)
        if self.state.safety_car_status == 1:
            self.audio_manager.speak("Safety car deployed!", Priority.CRITICAL)
        elif self.state.safety_car_status == 2:
            self.audio_manager.speak("Virtual safety car!", Priority.CRITICAL)
        
        if self.state.yellow_flag:
            self.audio_manager.speak("Yellow flag. Caution ahead.", Priority.CRITICAL)
        
        # === Phase 2 & 3: Fuel and Tire Advice ===
        laps_remaining = self.state.total_laps - self.state.current_lap
        
        fuel_msg = self.fuel_strategy.get_advice(self.state.fuel_remaining, laps_remaining)
        if fuel_msg:
            # Fuel warnings are CRITICAL
            self.audio_manager.speak(fuel_msg, Priority.CRITICAL)
            
        tire_msg = self.tire_strategy.get_advice(self.state.current_lap)
        if tire_msg:
            # Tire warnings are NORMAL priority (can be delayed)
            spoken = self.audio_manager.speak(tire_msg, Priority.NORMAL)
            if spoken:
                logging.info(f"[ENGINEER] {tire_msg}")
        
        # === Phase 4: Pit Strategy Advice ===
        # Calculate tire life (100% - avg wear)
        avg_wear = sum(self.state.tire_wear) / 4.0 if sum(self.state.tire_wear) > 0 else 0
        tire_life = 100.0 - avg_wear
        
        # Undercut opportunity
        undercut_msg = self.pit_strategy.detect_undercut_opportunity(
            self.race_context, avg_wear, self.state.current_lap
        )
        if undercut_msg:
            spoken = self.audio_manager.speak(undercut_msg, Priority.NORMAL)
            if spoken:
                logging.info(f"[STRATEGY] {undercut_msg}")
        
        # Overcut response
        overcut_msg = self.pit_strategy.detect_overcut_response(
            self.race_context, tire_life, self.state.current_lap
        )
        if overcut_msg:
            spoken = self.audio_manager.speak(overcut_msg, Priority.NORMAL)
            if spoken:
                logging.info(f"[STRATEGY] {overcut_msg}")
        
        # Undercut threat from behind
        threat_msg = self.pit_strategy.detect_pit_response_to_behind(
            self.race_context, self.state.current_lap
        )
        if threat_msg:
            spoken = self.audio_manager.speak(threat_msg, Priority.NORMAL)
            if spoken:
                logging.info(f"[STRATEGY] {threat_msg}")
        
        # === Phase 5: WebSocket Streaming ===
        # Broadcast telemetry data to connected UI clients
        if self.stream_enabled and self.stream_manager:
            telemetry_data = TelemetryStream.serialize(self)
            # Run async broadcast in event loop
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # Create task without awaiting (fire-and-forget)
                    asyncio.create_task(self.stream_manager.broadcast(telemetry_data))
                else:
                    # Fallback: run in new event loop
                    asyncio.run(self.stream_manager.broadcast(telemetry_data))
            except Exception as e:
                # Silently fail if WebSocket unavailable (UI not critical for core functionality)
                pass
            
        # Return empty list (audio is now handled by AudioManager)
        return []
    
    # === Phase 6: Voice Command Handlers ===
    def _process_voice_commands(self):
        """Process voice commands in background thread"""
        import time
        while True:
            if not self.voice_input_enabled:
                time.sleep(1)
                continue
            
            # Get recognized text
            text = self.speech_recognizer.get_text()
            if not text:
                time.sleep(0.1)
                continue
            
            # Check for wake word
            activated, remaining_text = self.wake_word_detector.check(text)
            if not activated:
                continue
            
            # Parse intent from remaining text
            intent_data = self.intent_parser.parse(remaining_text)
            intent = intent_data["intent"]
            
            # Handle intent
            self.handle_voice_command(intent)
            
            # Reset wake word detector
            self.wake_word_detector.reset()
    
    def handle_voice_command(self, intent):
        """Handle a parsed voice command intent"""
        if intent == "query_tires":
            tire_life = (100 - self.state.tire_wear[0]) if self.state.tire_wear else 0
            response = f"Fronts are at {100 - self.state.tire_wear[0]:.0f} percent, Rears at {100 - self.state.tire_wear[2]:.0f} percent"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        elif intent == "query_fuel":
            fuel_remaining = self.state.fuel_remaining
            laps_remaining = fuel_remaining / self.fuel_strategy.avg_fuel_per_lap if self.fuel_strategy.avg_fuel_per_lap > 0 else 0
            response = f"You have {fuel_remaining:.1f} kilograms remaining for {laps_remaining:.0f} laps"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        elif intent == "query_gap_ahead":
            gap = self.race_context.gap_to_car_ahead
            if gap < 999:
                response = f"Gap to car ahead is {gap:.1f} seconds"
            else:
                response = "No car ahead"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        elif intent == "query_gap_behind":
            gap = self.race_context.gap_to_car_behind
            if gap < 999:
                response = f"Gap to car behind is {gap:.1f} seconds"
            else:
                response = "No car behind"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        elif intent == "query_position":
            position = self.race_context.player_position
            response = f"You are in position {position}"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        elif intent == "command_pit":
            response = "Copy, box this lap"
            self.audio_manager.speak(response, Priority.CRITICAL)
            logging.info("[VOICE] Driver commanded pit stop")
        
        elif intent == "query_pit_strategy":
            # Check if we should pit based on tire life
            tire_life = (100 - self.state.tire_wear[0]) if self.state.tire_wear else 100
            if tire_life < 30:
                response = "Yes, recommend pitting soon. Tire life is critical"
            else:
                response = f"No, tires are at {tire_life:.0f} percent. Stay out"
            self.audio_manager.speak(response, Priority.CRITICAL)
        
        else:
            logging.warning(f"[VOICE] Unknown intent: {intent}")

    # === Phase 8: Vision Processing ===
    def _process_vision_loop(self):
        """Process vision frames in background thread"""
        import time
        while True:
            if not self.vision_enabled:
                time.sleep(1)
                continue
                
            frame = self.screen_capture.get_frame()
            if frame is None:
                time.sleep(0.05) # Wait for next frame (approx 20fps check)
                continue

            # Detect Yellow Flags
            if self.hud_detector.detect_yellow_flag(frame):
                # Only alert if we haven't recently (simple debounce could be added here or in AudioManager)
                # For now, rely on AudioManager's cooldown
                logging.info("[VISION] Yellow Flag Detected!")
                self.audio_manager.speak("Visual yellow flag detected.", Priority.CRITICAL)
                # Debounce to avoid spamming
                time.sleep(2.0)

    def _check_opponent_prediction(self, car_index, car_lap, tire_age):
        """Run ML inference for an opponent"""
        # Only check top rivals (e.g., top 5)
        if car_lap.car_position > 5:
            return

        prob = self.pit_predictor.predict_pit_probability(
            lap_number=car_lap.current_lap_num,
            tire_age=tire_age,
            last_lap_time=car_lap.last_lap_time,
            position=car_lap.car_position,
            weather=self.state.weather_forecast[0].weather if self.state.weather_forecast else 0
        )
        
        if prob > 0.7:
            msg = f"Car {car_index} has {prob*100:.0f} percent chance of pitting. Push now."
            self.audio_manager.speak(msg, Priority.NORMAL)
            logging.info(f"[ML] {msg}")
