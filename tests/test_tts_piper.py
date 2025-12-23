import sys
import os

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.audio.piper_provider import PiperTTSProvider
from src.config import config
import argparse

def test_tts():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lang", type=str, default="pl")
    parser.add_argument("--text", type=str, default="Dzień dobry! To jest test polskiej mowy w trybie offline.")
    args = parser.parse_args()

    config.language = args.lang
    
    print(f"Initializing Piper for {args.lang}...")
    try:
        piper = PiperTTSProvider()
        print(f"Speaking: '{args.text}'")
        piper.speak(args.text)
        print("Success!")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    test_tts()
