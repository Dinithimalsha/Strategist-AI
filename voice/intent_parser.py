import re
import logging

class IntentParser:
    """
    Parses driver voice commands into structured intents.
    """
    
    # Intent patterns (regex patterns -> intent mapping)
    PATTERNS = {
        # Tire queries
        r"(how are|check|what about).*(tire|tyre)s?": "query_tires",
        r"tire.*status": "query_tires",
        
        # Fuel queries
        r"(how much|what.*left).*(fuel|gas)": "query_fuel",
        r"fuel.*status": "query_fuel",
        r"laps.*remaining": "query_fuel",
        
        # Gap queries
        r"gap.*(ahead|front|car ahead)": "query_gap_ahead",
        r"gap.*(behind|back)": "query_gap_behind",
        r"(who|what).*(ahead|in front)": "query_gap_ahead",
        r"(who|what).*(behind|back)": "query_gap_behind",
        
        # Pit commands
        r"(box|pit|come in).*(this lap|now)": "command_pit",
        r"(should i|can i).*(pit|box)": "query_pit_strategy",
        
        # Position query
        r"(what|where).*(position|place)": "query_position",
        r"where am i": "query_position",
    }
    
    def parse(self, text):
        """
        Parse text into an intent.
        
        Returns:
            dict: {"intent": str, "params": dict, "confidence": float}
        """
        if not text:
            return {"intent": "unknown", "params": {}, "confidence": 0.0}
        
        text_lower = text.lower().strip()
        
        # Try to match against patterns
        for pattern, intent in self.PATTERNS.items():
            match = re.search(pattern, text_lower)
            if match:
                logging.info(f"[INTENT] Matched intent '{intent}' from text: '{text}'")
                return {
                    "intent": intent,
                    "params": {},
                    "confidence": 1.0
                }
        
        # No match found
        logging.warning(f"[INTENT] No intent matched for text: '{text}'")
        return {"intent": "unknown", "params": {}, "confidence": 0.0}
