from faster_whisper import WhisperModel
import numpy as np
from src.config import config
import os

class STTProvider:
    def __init__(self):
        # Select model size based on config
        # 'tiny', 'base', 'small', 'medium', 'large-v3'
        if config.fast_mode:
            model_size = "base.en" if config.language == "en" else "base"
            compute_type = "int8"
        else:
            model_size = "medium.en" if config.language == "en" else "medium"
            compute_type = "float16" # M1 supports float16
        
        print(f"Loading STT Model: {model_size} ({compute_type}) for language: {config.language}...")
        # device="cpu" or "cuda". For M1 Mac, faster-whisper often defaults to CPU with CTranslate2 optimization.
        # Ideally we want 'auto' or explicit device.
        # On Mac, CTranslate2 supports 'cpu' mostly.
        self.model = WhisperModel(model_size, device="cpu", compute_type=compute_type)
        print("STT Model loaded.")

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """
        Transcribe audio data (numpy array).
        """
        # audio_data should be float32, mono 16kHz
        segments, info = self.model.transcribe(audio_data, beam_size=5, language=config.language)
        
        text = ""
        for segment in segments:
            text += segment.text + " "
        return text.strip()
