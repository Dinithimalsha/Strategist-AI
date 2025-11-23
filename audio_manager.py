import time
import logging
from enum import Enum

class Priority(Enum):
    LOW = 1
    NORMAL = 2
    CRITICAL = 3

class AudioManager:
    """
    Manages when audio messages are spoken to prevent spam
    and ensure the driver isn't overwhelmed.
    Supports stress-based message queuing.
    """
    def __init__(self, voice_engine, cooldown_seconds=3.0):
        self.voice_engine = voice_engine
        self.cooldown_seconds = cooldown_seconds
        self.last_speech_time = 0
        self.message_queue = [] # Queue for delayed messages (text, priority)
        self.is_high_stress = False

    def set_stress_level(self, is_high_stress):
        """Update driver stress level. If stress drops, play queued messages."""
        was_high = self.is_high_stress
        self.is_high_stress = is_high_stress
        
        # If stress dropped, process queue
        if was_high and not is_high_stress:
            self._process_queue()

    def _process_queue(self):
        """Play queued messages if any"""
        if not self.message_queue:
            return
            
        logging.info(f"Processing {len(self.message_queue)} queued messages after stress drop")
        # Play all queued messages (FIFO)
        while self.message_queue:
            text, priority = self.message_queue.pop(0)
            self.speak(text, priority, ignore_stress=True)

    def speak(self, text, priority=Priority.NORMAL, ignore_stress=False):
        """
        Request TTS output.
        Returns True if spoken (or queued), False if ignored/cooldown.
        """
        current_time = time.time()
        
        # 1. Check Priority & Stress
        if priority == Priority.NORMAL and self.is_high_stress and not ignore_stress:
            logging.info(f"Queuing message due to HIGH STRESS: '{text}'")
            self.message_queue.append((text, priority))
            return True # Considered "handled" (queued)

        # 2. Check Cooldown (Critical messages bypass cooldown)
        if priority == Priority.NORMAL:
            if current_time - self.last_speech_time < self.cooldown_seconds:
                logging.debug(f"Skipping message due to cooldown: '{text}'")
                return False
        
        # 3. Speak
        logging.info(f"Speaking ({priority.name}): {text}")
        self.voice_engine.speak(text)
        self.last_speech_time = current_time
        return True
