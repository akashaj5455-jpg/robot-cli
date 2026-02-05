import os
import requests
import json
from typing import Optional

class LLMClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.model = model or os.getenv("OPENROUTER_MODEL") or "google/gemini-2.0-flash-lite-preview-02-05:free"
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

    def chat_completion(self, messages: list, tools: Optional[list] = None) -> str:
        if not self.api_key:
            raise ValueError("OpenRouter API Key is missing. Please set OPENROUTER_API_KEY environment variable.")
            
        key = self.api_key.strip()
        print(f"DEBUG: Hitting URL: '{self.api_url}' with model '{self.model}'")
        
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/robot-cli", 
            "X-Title": "Robot CLI"
        }

        data = {
            "model": self.model,
            "messages": messages,
        }
        
        # Note: OpenRouter supports tool use for some models, but simple code generation is often more robust for free models.
        # We will focus on code generation prompt engineering.

        try:
            response = requests.post(self.api_url, headers=headers, json=data)
            
            if response.status_code == 401:
                raise PermissionError("Invalid OpenRouter API Key (401 Unauthorized)")
                
            response.raise_for_status()
            result = response.json()
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                return "Error: No response from LLM."
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                 raise PermissionError("Invalid OpenRouter API Key (401 Unauthorized)") from e
            return f"Error communicating with OpenRouter: {e}\nResponse Body: {response.text}"
        except requests.exceptions.RequestException as e:
            return f"Error communicating with OpenRouter: {e}"
