import pyttsx3
import threading
import queue
import logging

class VoiceEngine:
    """
    Handles text-to-speech using pyttsx3 in a separate thread
    to avoid blocking the main telemetry loop.
    """
    def __init__(self):
        self.engine = None
        self.message_queue = queue.Queue()
        self.running = False
        self.thread = None
        
        # Initialize the engine in a separate thread
        self._initialize()
    
    def _initialize(self):
        """Initialize pyttsx3 engine with optimized settings."""
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice properties
            self.engine.setProperty('rate', 175)  # Speed of speech (default ~200)
            self.engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)
            
            # Try to set a better voice if available
            voices = self.engine.getProperty('voices')
            if len(voices) > 0:
                # Use first available voice (can be customized)
                self.engine.setProperty('voice', voices[0].id)
                
            logging.info("Voice engine initialized successfully")
        except Exception as e:
            logging.error(f"Failed to initialize voice engine: {e}")
    
    def start(self):
        """Start the voice engine thread."""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._process_queue, daemon=True)
            self.thread.start()
            logging.info("Voice engine thread started")
    
    def stop(self):
        """Stop the voice engine thread."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
            logging.info("Voice engine thread stopped")
    
    def speak(self, text):
        """
        Queue a message to be spoken.
        Non-blocking - returns immediately.
        """
        if text:
            self.message_queue.put(text)
    
    def _process_queue(self):
        """Process queued messages (runs in separate thread)."""
        while self.running:
            try:
                # Wait for a message with timeout
                text = self.message_queue.get(timeout=0.5)
                
                if text and self.engine:
                    logging.info(f"[VOICE] Speaking: {text}")
                    self.engine.say(text)
                    self.engine.runAndWait()
                    
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"Error speaking: {e}")
