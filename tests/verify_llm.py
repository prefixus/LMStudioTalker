import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.llm.client import LMStudioClient

def main():
    print("Initializing LM Studio Client...")
    client = LMStudioClient()
    
    print("Listing models...")
    models = client.list_models()
    if not models:
        print("No models found or error connecting to LM Studio.")
        return

    print(f"Found {len(models)} models.")
    for m in models:
        print(f" - {m['id']}")
    
    selected_model = models[0]['id']
    print(f"\nTesting chat completion with model: {selected_model}")
    
    messages = [{"role": "user", "content": "Hello! say 'connection successful' if you can hear me."}]
    
    try:
        response = client.chat(selected_model, messages, stream=False)
        print("Response received:")
        print(response.choices[0].message.content)
    except Exception as e:
        print(f"Chat failed: {e}")

if __name__ == "__main__":
    main()
