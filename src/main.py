import sys
import os

# Add parent directory to path to allow imports from src
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.config import config
from src.llm.client import LMStudioClient
from src.audio.recorder import AudioRecorder
from src.audio.stt import STTProvider
from src.audio.tts import TTSProvider
import colorama
from colorama import Fore, Style
from src.utils import ThinkingStripper

import argparse

def main():
    parser = argparse.ArgumentParser(description="LM Studio Talker")
    parser.add_argument("--language", type=str, default=None, help="Language code (e.g., 'en', 'pl')")
    parser.add_argument("--voice", type=str, default=None, help="Specific Piper voice name (e.g., 'pl_PL-maryla-medium')")
    parser.add_argument("--fast", action="store_true", help="Enable fast mode (performance over quality)")
    parser.add_argument("--quality", action="store_true", help="Enable quality mode (quality over performance)")
    args = parser.parse_args()

    # Update config from args
    if args.language:
        config.language = args.language
    if args.voice:
        config.tts_voice = args.voice
    if args.fast:
        config.fast_mode = True
    if args.quality:
        config.fast_mode = False

    colorama.init()
    print(Fore.CYAN + f"Initializing LM Studio Talker (Lang: {config.language}, Fast: {config.fast_mode})..." + Style.RESET_ALL)
    
    # Initialize Components
    try:
        llm = LMStudioClient()
        recorder = AudioRecorder()
        stt = STTProvider()
        tts = TTSProvider()
    except Exception as e:
        print(Fore.RED + f"Initialization failed: {e}" + Style.RESET_ALL)
        return

    # Select Model
    print(Fore.YELLOW + "Fetching models..." + Style.RESET_ALL)
    models = llm.list_models()
    if not models:
        print(Fore.RED + "No models found in LM Studio. Ensure it is running on port 1234." + Style.RESET_ALL)
        return

    print("Available Models:")
    for i, m in enumerate(models):
        print(f"{i}: {m['id']}")
    
    # Simple selection for now
    model_idx = 0
    # In a real TUI we'd ask user, for now default to 0 or environment variable
    print(Fore.GREEN + f"Selected model: {models[model_idx]['id']}" + Style.RESET_ALL)
    selected_model = models[model_idx]['id']

    system_prompt = "You are a helpful voice assistant. Keep answers concise."
    if config.language == 'pl':
        system_prompt = "Jesteś pomocnym asystentem głosowym. Odpowiadaj zwięźle i po polsku."

    history = [
        {"role": "system", "content": system_prompt}
    ]

    while True:
        try:
            # 1. Record
            print(Fore.CYAN + "\n[Recorder] Press Enter to record..." + Style.RESET_ALL)
            audio_data = recorder.record_manual()
            
            # 2. Transcribe
            print(Fore.YELLOW + "Transcribing..." + Style.RESET_ALL)
            user_text = stt.transcribe(audio_data)
            print(Fore.BLUE + f"User: {user_text}" + Style.RESET_ALL)
            
            if not user_text.strip():
                print("No speech detected.")
                continue
                
            history.append({"role": "user", "content": user_text})
            
            # 3. Chat
            print(Fore.MAGENTA + "Thinking..." + Style.RESET_ALL)
            # Use streaming for lower latency perception
            response_stream = llm.chat(selected_model, history, stream=True)
            
            full_response = ""
            print(Fore.GREEN + "AI: ", end="", flush=True)
            
            # We can buffer sentences for TTS to start speaking earlier (streaming TTS)
            # For simplicity in MVP, we might accumulate full response or large chunks.
            
            stripper = ThinkingStripper()
            for chunk in response_stream:
                content = chunk.choices[0].delta.content
                if content:
                    clean_content = stripper.process(content)
                    if clean_content:
                        print(clean_content, end="", flush=True)
                        full_response += clean_content
            
            # Post-process to remove potential orphaned thinking blocks
            full_response = ThinkingStripper.cleanup_orphaned_thoughts(full_response)
            
            print(Style.RESET_ALL)
            history.append({"role": "assistant", "content": full_response})
            
            # 4. Speak
            print(Fore.YELLOW + "Speaking..." + Style.RESET_ALL)
            tts.speak(full_response)
            
        except KeyboardInterrupt:
            print(Fore.RED + "\nExiting..." + Style.RESET_ALL)
            break
        except Exception as e:
            print(Fore.RED + f"\nError: {e}" + Style.RESET_ALL)

if __name__ == "__main__":
    main()
