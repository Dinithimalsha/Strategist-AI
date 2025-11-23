import json
import pyaudio
from vosk import Model, KaldiRecognizer
import logging
import threading
import queue
import os

class SpeechRecognizer:
    """
    Offline speech recognition using Vosk.
    Runs in a separate thread to avoid blocking.
    """
    def __init__(self, model_path="voice/vosk-model-small-en-us-0.15", sample_rate=16000):
        self.model_path = model_path
        self.sample_rate = sample_rate
        self.running = False
        self.text_queue = queue.Queue()
        self.thread = None
        
        # Initialize Vosk model
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Vosk model not found at {model_path}. Please download it first.")
        
        logging.info(f"Loading Vosk model from {model_path}...")
        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, sample_rate)
        logging.info("Vosk model loaded successfully")
    
    def start(self):
        """Start listening for speech"""
        if self.running:
            logging.warning("Speech recognizer already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()
        logging.info("Speech recognizer started")
    
    def stop(self):
        """Stop listening"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        logging.info("Speech recognizer stopped")
    
    def get_text(self):
        """Get recognized text from queue (non-blocking)"""
        try:
            return self.text_queue.get_nowait()
        except queue.Empty:
            return None
    
    def _listen_loop(self):
        """Main listening loop (runs in separate thread)"""
        try:
            p = pyaudio.PyAudio()
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=4000
            )
            stream.start_stream()
            
            logging.info("Listening for speech...")
            
            while self.running:
                data = stream.read(4000, exception_on_overflow=False)
                
                if self.recognizer.AcceptWaveform(data):
                    result =json.loads(self.recognizer.Result())
                    text = result.get("text", "").strip()
                    if text:
                        logging.info(f"[SPEECH] Recognized: {text}")
                        self.text_queue.put(text)
                else:
                    # Partial result (still speaking)
                    partial = json.loads(self.recognizer.PartialResult())
                    partial_text = partial.get("partial", "")
                    if partial_text:
                        logging.debug(f"[SPEECH] Partial: {partial_text}")
            
            stream.stop_stream()
            stream.close()
            p.terminate()
            
        except Exception as e:
            logging.error(f"Speech recognition error: {e}", exc_info=True)
            self.running = False
