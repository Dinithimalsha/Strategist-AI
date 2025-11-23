import logging
from difflib import SequenceMatcher

class WakeWordDetector:
    """
    Detects wake words in recognized speech.
    Supports fuzzy matching to allow for variations.
    """
    def __init__(self, wake_words=None, threshold=0.7):
        """
        Args:
            wake_words: List of wake words (default: ["engineer", "strategist"])
            threshold: Similarity threshold for fuzzy matching (0.0 - 1.0)
        """
        self.wake_words = wake_words or ["engineer", "strategist"]
        self.threshold = threshold
        self.activated = False
    
    def check(self, text):
        """
        Check if text contains a wake word.
        
        Returns:
            tuple: (bool, str) - (activated, remaining_text)
                   activated: True if wake word detected
                   remaining_text: Text after the wake word
        """
        if not text:
            return False, ""
        
        text_lower = text.lower()
        words = text_lower.split()
        
        for i, word in enumerate(words):
            for wake_word in self.wake_words:
                similarity = self._similarity(word, wake_word)
                
                if similarity >= self.threshold:
                    # Wake word detected!
                    remaining_text = " ".join(words[i+1:])  # Get text after wake word
                    logging.info(f"[WAKE WORD] Detected '{wake_word}' (similarity: {similarity:.2f})")
                    self.activated = True
                    return True, remaining_text
        
        return False, text
    
    def reset(self):
        """Reset activation state"""
        self.activated = False
    
    def _similarity(self, a, b):
        """Calculate similarity between two strings (0.0 - 1.0)"""
        return SequenceMatcher(None, a, b).ratio()
