import pyttsx3
from src.config import config
from src.audio.piper_provider import PiperTTSProvider

class TTSProvider:
    def __init__(self):
        self.fast_mode = config.fast_mode
        
        # Initialize Piper TTS for high quality offline Polish (native Polish TTS is poor)
        # We also prioritize it if not in fast mode
        self.use_high_quality = (not self.fast_mode) or (config.language == 'pl')
        
        if self.use_high_quality:
            try:
                self.piper = PiperTTSProvider()
                print("TTS Provider: Using Piper TTS (High Quality Offline)")
            except Exception as e:
                print(f"Warning: Piper TTS initialization failed ({e}). Fallback to system TTS.")
                self.use_high_quality = False

        # Initialize pyttsx3 as fallback or for fast mode (if language supported well)
        try:
            self.engine = pyttsx3.init()
            self.configure_engine()
        except:
            print("Warning: pyttsx3 initialization failed.")
            if not self.use_high_quality:
                 print("Critical: No TTS provider available.")

    def configure_engine(self):
        # Configuration for pyttsx3
        # We can list voices and pick a better one if available
        voices = self.engine.getProperty('voices')
        
        selected_voice = None
        target_lang = config.language.lower()
        
        for voice in voices:
            # Check if language matches
            if hasattr(voice, 'languages') and voice.languages:
                 if any(target_lang in lang.lower().replace('_', '-') for lang in voice.languages):
                     selected_voice = voice
                     break
            # Fallback: check name (e.g. 'Zosia' for PL)
            if target_lang == 'pl' and ('pol' in voice.name.lower() or 'pl' in voice.id.lower()):
                 selected_voice = voice
                 break
        
        if selected_voice:
            print(f"TTS Config (System Default): Using voice {selected_voice.name}")
            self.engine.setProperty('voice', selected_voice.id)
        else:
            print(f"TTS Config (System Default): No specific voice found for {target_lang}, using default.")

        self.engine.setProperty('rate', 175 if self.fast_mode else 150)
        self.engine.setProperty('volume', 1.0)
    
    def speak(self, text: str):
        if self.use_high_quality:
            try:
                self.piper.speak(text)
                return
            except Exception as e:
                print(f"Piper TTS failed ({e}), falling back to system TTS...")
        
        # Fallback / Offline System
        self.engine.say(text)
        self.engine.runAndWait()

    def list_voices(self):
        voices = self.engine.getProperty('voices')
        return [{"id": v.id, "name": v.name} for v in voices]
