import pyttsx3
from src.config import config

class TTSProvider:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.fast_mode = config.fast_mode
        self.configure_engine()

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
            print(f"TTS Config: Using voice {selected_voice.name}")
            self.engine.setProperty('voice', selected_voice.id)
        else:
            print(f"TTS Config: No specific voice found for {target_lang}, using default.")

        self.engine.setProperty('rate', 175 if self.fast_mode else 150)
        self.engine.setProperty('volume', 1.0)
    
    def speak(self, text: str):
        if self.fast_mode or True: # Currently only implementing pyttsx3 as fallback/fast
             self.engine.say(text)
             self.engine.runAndWait()
        else:
            # TODO: Implement High Quality TTS (e.g. Piper / Coqui)
            # For now fallback to pyttsx3
            self.engine.say(text)
            self.engine.runAndWait()

    def list_voices(self):
        voices = self.engine.getProperty('voices')
        return [{"id": v.id, "name": v.name} for v in voices]
