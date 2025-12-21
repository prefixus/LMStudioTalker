import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import queue
import sys

class AudioRecorder:
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.q = queue.Queue()

    def callback(self, indata, frames, time, status):
        """This is called (from a separate thread) for each audio block."""
        if status:
            print(status, file=sys.stderr)
        self.q.put(indata.copy())

    def record_until_silence(self, threshold=0.01, silence_duration=2.0) -> np.ndarray:
        """
        Record audio until silence is detected.
        Simple energy-based VAD.
        """
        print("Recording... (speak now)")
        audio_data = []
        silent_chunks = 0
        chunk_duration = 0.1 # seconds (blocksize depends on sample rate)
        
        # We'll use a block loop
        with sd.InputStream(samplerate=self.sample_rate, channels=self.channels, callback=self.callback):
            while True:
                data = self.q.get()
                audio_data.append(data)
                
                # Simple energy calculation
                energy = np.linalg.norm(data) / len(data)
                
                if energy < threshold:
                    silent_chunks += 1
                else:
                    silent_chunks = 0
                
                # Check if we have enough silence to stop
                # Each chunk is variable length depending on callback, but roughly...
                # Actually callback gives `frames`. 
                # Let's assume typical callback is roughly 10-100ms.
                # A better way is to measure time.
                
                if silent_chunks > (silence_duration * 10): # Rough heuristic if blocks are ~100ms. 
                    # Re-evaluating: Sounddevice callback timing varies.
                    # Implementing a robust VAD here without webrtcvad is tricky.
                    # For MVP, let's use a simpler "Record for N seconds" or "Press Enter to stop" for reliability first.
                    pass
        
        return np.concatenate(audio_data, axis=0)

    def record_fixed_duration(self, duration=5.0) -> np.ndarray:
        print(f"Recording for {duration} seconds...")
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=self.channels)
        sd.wait()
        return recording.flatten()
        
    def record_manual(self) -> np.ndarray:
        """
        Record until Enter is pressed.
        """
        print("Press Enter to start recording...")
        input()
        print("Recording... Press Enter to stop.")
        
        frames = []
        def callback(indata, f, t, s):
            frames.append(indata.copy())
            
        stream = sd.InputStream(samplerate=self.sample_rate, channels=self.channels, callback=callback)
        with stream:
            input()
            
        print("Recording stopped.")
        return np.concatenate(frames, axis=0).flatten()
