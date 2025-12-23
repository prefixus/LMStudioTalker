import os
import numpy as np
import platform
import subprocess
import sounddevice as sd
from pathlib import Path
from piper.voice import PiperVoice
from src.config import config

class PiperTTSProvider:
    def __init__(self):
        self.base_dir = Path("piper_tts")
        self.base_dir.mkdir(exist_ok=True)
        
        # Voice Config
        self.voices = {
            "pl": "pl_PL-gosia-medium",
            "en": "en_US-lessac-medium"
        }
        
        self.current_lang = config.language
        if config.tts_voice:
            self.voice_name = config.tts_voice
        else:
            self.voice_name = self.voices.get(self.current_lang, "en_US-lessac-medium")
        
        self.model_path = self.base_dir / f"{self.voice_name}.onnx"
        self.config_path = self.base_dir / f"{self.voice_name}.onnx.json"
        
        self._ensure_voice_model()
        
        # Load voice
        print(f"Piper TTS: Loading voice {self.voice_name}...")
        self.voice = PiperVoice.load(str(self.model_path), config_path=str(self.config_path))
        print("Piper TTS: Voice loaded successfully.")

    def _ensure_voice_model(self):
        if self.model_path.exists() and self.config_path.exists():
            return
            
        print(f"Piper TTS: Voice model {self.voice_name} not found. Downloading...")
        
        parts = self.voice_name.split('-')
        lang_code = parts[0] # pl_PL
        name = parts[1] # gosia
        quality = parts[2] # medium
        lang_short = lang_code.split('_')[0] # pl
        
        base_url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang_short}/{lang_code}/{name}/{quality}/{self.voice_name}"
        
        try:
            self._download_file(f"{base_url}.onnx", self.model_path)
            self._download_file(f"{base_url}.onnx.json", self.config_path)
            print("Piper TTS voice model installed.")
        except Exception as e:
            print(f"Warning: Piper TTS download failed for {self.voice_name}. This voice might not exist in the official repository.")
            if self.current_lang == "pl":
                print("Available Polish voices: pl_PL-gosia-medium, pl_PL-darkman-medium, pl_PL-mc_speech-medium, pl_PL-mls_6892-low")
            elif self.current_lang == "en":
                print("Available English voices: en_US-lessac-medium, en_US-amy-medium, en_US-ryan-medium, en_GB-jenny_dioco-medium")
            raise e

    def _download_file(self, url, dest_path):
        import requests
        r = requests.get(url, stream=True)
        r.raise_for_status()
        with open(dest_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

    def speak(self, text: str):
        try:
            # Piper synthesize returns an iterator of AudioChunk objects
            audio_buffer = []
            for chunk in self.voice.synthesize(text):
                # Access the numpy array directly from the chunk
                audio_buffer.append(chunk.audio_int16_array)
            
            if not audio_buffer:
                print("Piper TTS: No audio generated.")
                return
                
            audio_data = np.concatenate(audio_buffer)
            
            # Normalize to float32 for sounddevice
            audio_float = audio_data.astype(np.float32) / 32768.0
            
            # Play using sounddevice
            print(f"Piper TTS: Playing {len(audio_float)/self.voice.config.sample_rate:.2f}s of audio...")
            sd.play(audio_float, self.voice.config.sample_rate)
            sd.wait() # Wait until finished
                
        except Exception as e:
            print(f"Piper TTS Error: {e}")
            import traceback
            traceback.print_exc()

