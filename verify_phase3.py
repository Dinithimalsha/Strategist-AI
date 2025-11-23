"""
End-to-end verification of Phase 3 Voice Interface.
This will actually speak the messages using pyttsx3.
"""
from voice_engine import VoiceEngine
from audio_manager import AudioManager, Priority
import time

def main():
    print("=== Phase 3 Voice Interface Verification ===\n")
    print("Starting voice engine (you should hear audio)...\n")
    
    # Initialize
    voice_engine = VoiceEngine()
    voice_engine.start()
    audio_manager = AudioManager(voice_engine, cooldown_seconds=3.0)
    
    # Test 1: Normal message
    print("Test 1: Normal message")
    audio_manager.speak("Race Engineer online. All systems operational.", Priority.NORMAL)
    time.sleep(4)
    
    # Test 2: Cooldown test
    print("Test 2: Cooldown test (2nd message should be suppressed)")
    audio_manager.speak("This should play.", Priority.NORMAL)
    result = audio_manager.speak("This should be suppressed by cooldown.", Priority.NORMAL)
    print(f"Second message suppressed: {not result}")
    time.sleep(4)
    
    # Test 3: Critical override
    print("Test 3: Critical priority override")
    audio_manager.speak("Normal message.", Priority.NORMAL)
    time.sleep(0.5)
    audio_manager.speak("Critical fuel warning! Box this lap!", Priority.CRITICAL)
    time.sleep(4)
    
    # Test 4: Busy state
    print("Test 4: Busy state suppression")
    audio_manager.set_busy_state(True)
    result = audio_manager.speak("This should be suppressed. Driver is busy.", Priority.NORMAL)
    print(f"Message suppressed while busy: {not result}")
    
    audio_manager.set_busy_state(False)
    time.sleep(3)
    audio_manager.speak("Busy state cleared. Message should play.", Priority.NORMAL)
    time.sleep(4)
    
    # Cleanup
    voice_engine.stop()
    print("\n=== Verification Complete ===")

if __name__ == "__main__":
    main()
