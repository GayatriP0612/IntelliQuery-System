"""
Text-to-Speech (TTS) Processor using Google Text-to-Speech.

Converts text responses to audio for voice output.
"""

import logging
import base64
import tempfile
import os
from typing import Tuple, Optional
from gtts import gTTS

logger = logging.getLogger(__name__)


class TTSProcessor:
    """
    Text-to-Speech processor using gTTS.
    
    Converts text to MP3 audio and returns base64-encoded data.
    """
    
    def __init__(self, language: str = 'en', slow: bool = False):
        """
        Initialize TTS processor.
        
        Args:
            language: Language code (default: 'en' for English)
            slow: Whether to speak slowly (default: False)
        """
        self.language = language
        self.slow = slow
    
    def generate_speech(self, text: str, 
                       language: Optional[str] = None) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Convert text to speech audio.
        
        Args:
            text: Text to convert to speech
            language: Language code (overrides default if provided)
            
        Returns:
            Tuple of (success, base64_audio, error_message)
        """
        if not text or not text.strip():
            return False, None, "No text provided for speech generation"
        
        try:
            # Use provided language or default
            lang = language or self.language
            
            # Create gTTS object
            tts = gTTS(text=text, lang=lang, slow=self.slow)
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_path = temp_file.name
                tts.save(temp_path)
            
            # Read audio file and encode to base64
            with open(temp_path, 'rb') as audio_file:
                audio_data = audio_file.read()
                base64_audio = base64.b64encode(audio_data).decode('utf-8')
            
            # Clean up temporary file
            os.unlink(temp_path)
            
            logger.info(f"Generated speech for text: {text[:50]}...")
            return True, base64_audio, None
            
        except Exception as e:
            error_msg = f"TTS generation failed: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def generate_speech_file(self, text: str, output_path: str,
                            language: Optional[str] = None) -> Tuple[bool, Optional[str]]:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to convert
            output_path: Path to save audio file
            language: Language code (overrides default if provided)
            
        Returns:
            Tuple of (success, error_message)
        """
        if not text or not text.strip():
            return False, "No text provided for speech generation"
        
        try:
            lang = language or self.language
            tts = gTTS(text=text, lang=lang, slow=self.slow)
            tts.save(output_path)
            
            logger.info(f"Saved speech to file: {output_path}")
            return True, None
            
        except Exception as e:
            error_msg = f"TTS file generation failed: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
