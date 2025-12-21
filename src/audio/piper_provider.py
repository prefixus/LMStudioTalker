import os
import subprocess
import platform
import requests
import tarfile
import zipfile
from pathlib import Path
from src.config import config

class PiperTTSProvider:
    def __init__(self):
        self.base_dir = Path("piper_tts")
        self.base_dir.mkdir(exist_ok=True)
        self.bin_path = self.base_dir / "piper"
        
        # Voice Config
        # pl_PL-gosia-medium is a good candidate for Polish
        # en_US-lessac-medium for English
        self.voices = {
            "pl": "pl_PL-gosia-medium",
            "en": "en_US-lessac-medium"
        }
        
        self.current_lang = config.language
        self.voice_name = self.voices.get(self.current_lang, "en_US-lessac-medium")
        self.model_path = self.base_dir / f"{self.voice_name}.onnx"
        self.config_path = self.base_dir / f"{self.voice_name}.onnx.json"
        
        self._ensure_piper_binary()
        self._ensure_voice_model()

    def _ensure_piper_binary(self):
        if self.bin_path.exists():
            return

        print("Piper TTS: Binary not found. Downloading...")
        # Detect OS/Arch
        system = platform.system().lower()
        machine = platform.machine().lower()
        
        # URLs for Piper 1.2.0 (Stable)
        # https://github.com/rhasspy/piper/releases/tag/2023.11.14-2
        # Creating a robust mapping
        url = ""
        if system == "darwin":
            if "arm64" in machine:
                url = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_macos_aarch64.tar.gz"
            else:
                url = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_macos_x64.tar.gz"
        elif system == "linux":
            if "aarch64" in machine:
                url = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_aarch64.tar.gz"
            elif "x86_64" in machine:
                url = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_x86_64.tar.gz"
        
        if not url:
            raise Exception(f"Piper TTS: Platform {system}/{machine} not supported by auto-downloader.")
        
        print(f"Downloading Piper from {url}...")
        self._download_and_extract(url, self.base_dir)
        print("Piper TTS binary installed.")

    def _ensure_voice_model(self):
        if self.model_path.exists() and self.config_path.exists():
            return
            
        print(f"Piper TTS: Voice model {self.voice_name} not found. Downloading...")
        
        # Hugging Face links for models
        # https://huggingface.co/rhasspy/piper-voices/resolve/main/pl/pl_PL/gosia/medium/pl_PL-gosia-medium.onnx
        # https://huggingface.co/rhasspy/piper-voices/resolve/main/pl/pl_PL/gosia/medium/pl_PL-gosia-medium.onnx.json
        
        # Construct path parts
        # Namping convention: [lang]_[COUNTRY]-[name]-[quality]
        parts = self.voice_name.split('-')
        lang_code = parts[0] # pl_PL
        name = parts[1] # gosia
        quality = parts[2] # medium
        lang_short = lang_code.split('_')[0] # pl
        
        base_url = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang_short}/{lang_code}/{name}/{quality}/{self.voice_name}"
        
        self._download_file(f"{base_url}.onnx", self.model_path)
        self._download_file(f"{base_url}.onnx.json", self.config_path)
        print("Piper TTS voice model installed.")

    def _download_file(self, url, dest_path):
        import requests
        r = requests.get(url, stream=True)
        r.raise_for_status()
        with open(dest_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

    def _download_and_extract(self, url, dest_dir):
        import requests
        import io
        r = requests.get(url)
        r.raise_for_status()
        
        if url.endswith(".tar.gz"):
            with tarfile.open(fileobj=io.BytesIO(r.content), mode="r:gz") as tar:
                # Piper tarballs usually have a 'piper/' root dir. 
                # We want to extract contents of that into dest_dir
                tar.extractall(path=dest_dir) 
                # Adjust path if needed: usually extracts to piper_tts/piper/piper
                # Depending on how tar is structured.
                # The release tarballs have a root directory named 'piper'.
                pass
        
    def speak(self, text: str):
        # Determine player
        player = "afplay" if platform.system() == "Darwin" else "aplay"
        
        # Pipe: echo "text" | piper ... | player
        # Note: 'aplay' expects WAV on stdin. 'afplay' on Mac does NOT support stdin well usually.
        # Safer to write strict output file then play it.
        
        output_wav = "response.wav"
        
        cmd = [
            str(self.bin_path / "piper"),
            "--model", str(self.model_path),
            "--output_file", output_wav
        ]
        
        try:
            # Pass text via stdin
            process = subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True)
            process.communicate(input=text)
            
            if process.returncode == 0:
                 if platform.system() == "Darwin":
                     subprocess.run(["afplay", output_wav])
                 else:
                     subprocess.run(["aplay", output_wav]) # Linux
            else:
                print("Piper TTS generation failed.")
                
        except Exception as e:
            print(f"Piper TTS Error: {e}")
        finally:
            if os.path.exists(output_wav):
                os.remove(output_wav)
