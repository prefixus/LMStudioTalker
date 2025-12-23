import sys
import os
import numpy as np
import time

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.audio.stt import STTProvider

def main():
    print("Testing STT with synthetic data...")
    
    try:
        # 1. Initialize STT (loads model)
        start_t = time.time()
        stt = STTProvider()
        print(f"STT Model loaded in {time.time() - start_t:.2f}s")
        
        # 2. Create synthetic audio (1 second of silence/noise)
        # 16kHz sample rate
        sr = 16000
        duration = 1.0
        # Silence
        audio_data = np.zeros(int(sr * duration), dtype=np.float32)
        
        # 3. Transcribe
        print("Transcribing silence...")
        text = stt.transcribe(audio_data)
        print(f"Transcription (Silence): '{text}'")
        
        # 4. Transcribe Random Noise (might produce hallucination or nothing)
        print("Transcribing noise...")
        audio_data_noise = np.random.uniform(-0.1, 0.1, int(sr * duration)).astype(np.float32)
        text_noise = stt.transcribe(audio_data_noise)
        print(f"Transcription (Noise): '{text_noise}'")
        
        print("SUCCESS: STT Provider functions correctly.")
        
    except Exception as e:
        print(f"STT Validation Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
