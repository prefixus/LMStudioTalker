import os
from pydantic import BaseModel, Field

class AppConfig(BaseModel):
    lm_studio_base_url: str = Field(default="http://127.0.0.1:1234/v1", env="LM_STUDIO_BASE_URL")
    
    # Audio Settings
    input_device_id: int | None = None
    output_device_id: int | None = None
    
    # Performance Mode
    # If True, use quantization/smaller models. If False, prioritize quality.
    fast_mode: bool = True 

    # Language Settings
    language: str = Field(default="en", env="LANGUAGE")
    tts_voice: str = Field(default=None, env="TTS_VOICE")

config = AppConfig()
