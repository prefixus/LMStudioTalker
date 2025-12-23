import sys
import os
import numpy as np
import scipy.io.wavfile as wav
import pyttsx3

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.audio.stt import STTProvider

def main():
    print("Testing Audio Pipeline (No Mic)...")
    
    # 1. Generate audio file using pyttsx3 (if possible) or just create a dummy wav with known speech if we had one.
    # Since pyttsx3 save_to_file is reliable:
    print("Generating audio via TTS...")
    engine = pyttsx3.init()
    output_file = "test_audio.wav"
    text_to_speak = "This is a test of the emergency broadcast system."
    engine.save_to_file(text_to_speak, output_file)
    engine.runAndWait()
    
    if not os.path.exists(output_file):
        print(f"Failed to create {output_file}")
        return

    print(f"Audio file created: {output_file}")
    
    # 2. Read audio file
    # faster-whisper expects path or binary or numpy
    # We'll pass the path directly to be simple, or read it to numpy to match our STT class interface if needed.
    # Our STTProvider.transcribe expects np.ndarray.
    
    fs, data = wav.read(output_file)
    print(f"Read wav: rate={fs}, shape={data.shape}")
    
    # Normalize to float32 -1..1
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32768.0
    
    # Convert to mono if stereo
    if len(data.shape) > 1:
        data = data.mean(axis=1)
        
    # Resample if needed. Whisper handles resampling usually, but our code passes numpy.
    # faster-whisper model.transcribe handles resampling if we pass a file path, but if we pass array
    # we must ensure it matches what it expects (16k).
    # Let's try passing the file path to STTProvider if we modify it, OR just resample.
    # For simplicity, let's modify STTProvider to accept file path optionally or just trust faster-whisper resampling if we bypass our wrapper for a second to verify model load.
    # Actually, let's just stick to our wrapper.
    # We will assume 16k for now or very close. Pyttsx3 usually exports 22k or 16k or 44k.
    # We'll just run it. If it fails, we know we need resampling code.
    
    print("Transcribing...")
    try:
        stt = STTProvider()
        # Create a float32 copy
        transcription = stt.transcribe(data)
        print(f"Transcription: {transcription}")
        
        if "test" in transcription.lower() or "broadcast" in transcription.lower():
            print("SUCCESS: Transcription matched expected content.")
        else:
            print("WARNING: Transcription might be inaccurate (could be sample rate mismatch).")
            
    except Exception as e:
        print(f"STT Failed: {e}")
    
    # Clean up
    if os.path.exists(output_file):
        os.remove(output_file)

if __name__ == "__main__":
    main()
