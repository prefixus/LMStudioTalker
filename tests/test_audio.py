import sys
import os
import time
import numpy as np

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.audio.recorder import AudioRecorder
from src.audio.stt import STTProvider
from src.audio.tts import TTSProvider

def main():
    print("Testing Audio Components...")
    
    # 1. Test TTS
    print("\n--- Testing TTS ---")
    try:
        tts = TTSProvider()
        print("Speaking: 'System check initiated.'")
        tts.speak("System check initiated.")
    except Exception as e:
        print(f"TTS Failed: {e}")

    # 2. Test Recorder & STT
    print("\n--- Testing Recorder & STT ---")
    try:
        recorder = AudioRecorder()
        stt = STTProvider()
        
        print("Recording 3 seconds of audio... please speak.")
        audio_data = recorder.record_fixed_duration(duration=3.0)
        print(f"Recorded {len(audio_data)} samples.")
        
        print("Transcribing...")
        text = stt.transcribe(audio_data)
        print(f"Transcription: '{text}'")
        
        print("Speaking back transcription...")
        tts.speak(f"You said: {text}")
        
    except Exception as e:
        print(f"Recorder/STT Failed: {e}")

if __name__ == "__main__":
    main()
