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
        # Simple heuristic: try to find a high quality voice if possible, though pyttsx3 is limited by system voices.
        # On macOS, usually 'Samantha' or 'Daniel' or 'Fred'.
        # We'll just stick to default for now or allow user config later.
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
