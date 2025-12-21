from openai import OpenAI
from typing import List, Dict, Any
from src.config import config

class LMStudioClient:
    def __init__(self, base_url: str = config.lm_studio_base_url):
        self.client = OpenAI(base_url=base_url, api_key="lm-studio")

    def list_models(self) -> List[Dict[str, Any]]:
        try:
            models = self.client.models.list()
            return [{"id": m.id, "created": m.created, "owned_by": m.owned_by} for m in models.data]
        except Exception as e:
            print(f"Error listing models: {e}")
            return []

    def chat(self, model_id: str, messages: List[Dict[str, str]], stream: bool = True):
        try:
            return self.client.chat.completions.create(
                model=model_id,
                messages=messages,
                stream=stream,
                temperature=0.7,
            )
        except Exception as e:
            print(f"Error in chat completion: {e}")
            raise e
