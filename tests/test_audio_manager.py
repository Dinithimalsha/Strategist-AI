import unittest
import time
from audio_manager import AudioManager, Priority
from unittest.mock import Mock

class TestAudioManager(unittest.TestCase):
    def setUp(self):
        # Mock voice engine
        self.mock_voice_engine = Mock()
        self.audio_manager = AudioManager(self.mock_voice_engine, cooldown_seconds=2.0)
    
    def test_cooldown_respected(self):
        """Test that cooldown prevents rapid messages."""
        # First message should go through
        result1 = self.audio_manager.speak("Message 1", Priority.NORMAL)
        self.assertTrue(result1)
        
        # Second message immediately after should be blocked
        result2 = self.audio_manager.speak("Message 2", Priority.NORMAL)
        self.assertFalse(result2)
        
        # After cooldown, should work again
        time.sleep(2.1)
        result3 = self.audio_manager.speak("Message 3", Priority.NORMAL)
        self.assertTrue(result3)
    
    def test_critical_priority_override(self):
        """Test that CRITICAL messages override cooldown."""
        # First message
        self.audio_manager.speak("Message 1", Priority.NORMAL)
        
        # Critical message should override cooldown
        result = self.audio_manager.speak("Critical!", Priority.CRITICAL)
        self.assertTrue(result)
    
    def test_stress_level_queuing(self):
        """Test that high stress queues non-critical messages."""
        with unittest.mock.patch('time.time') as mock_time:
            mock_time.return_value = 100.0
            self.audio_manager.last_speech_time = 0
            
            self.audio_manager.set_stress_level(True) # High stress
            
            # Normal message should be queued
            result1 = self.audio_manager.speak("Normal message", Priority.NORMAL)
            self.assertTrue(result1)
            self.mock_voice_engine.say.assert_not_called()
            
            # Critical message should go through
            mock_time.return_value = 101.0
            result2 = self.audio_manager.speak("Critical!", Priority.CRITICAL)
            self.assertTrue(result2)
            self.mock_voice_engine.say.assert_called_with("Critical!")
            
            # Advance time past cooldown (3s default)
            mock_time.return_value = 105.0
            
            # Clear stress -> Queue should flush
            self.mock_voice_engine.say.reset_mock()
            self.audio_manager.set_stress_level(False)
            
            # Should have spoken the queued message
            self.mock_voice_engine.say.assert_called_with("Normal message")

if __name__ == '__main__':
    unittest.main()
