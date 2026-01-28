from typing import List, Dict, Any, Optional
import httpx
import json
import time

BASE_URL = "https://cloudcode-pa.googleapis.com"
API_VERSION = "v1internal"

class GeminiClient:
    def __init__(self, http_client: httpx.Client):
        self.http_client = http_client

    def load_code_assist(self) -> str:
        url = f"{BASE_URL}/{API_VERSION}:loadCodeAssist"
        payload = {
            "metadata": {
                "ideType": "GEMINI_CLI",
                "platform": "PLATFORM_UNSPECIFIED",
                "pluginType": "GEMINI",
            }
        }
        resp = self.http_client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("cloudaicompanionProject", "")

    def search(self, prompt: str, model: str = "gemini-2.0-flash", project_id: str = ""):
        url = f"{BASE_URL}/{API_VERSION}:generateContent"
        
        # In this specific internal API, the tool is often called 'google_search' 
        # but it must be wrapped in a specific way.
        # Let's try the Vertex AI style: {"google_search": {}}
        
        inner_request = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ],
            "tools": [{"google_search": {}}],
            "generationConfig": {
                "temperature": 1.0,
                "maxOutputTokens": 8192,
            }
        }

        payload = {
            "model": model,
            "project": project_id,
            "user_prompt_id": f"pysearch-{int(time.time())}",
            "request": inner_request
        }

        resp = self.http_client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def search_stream(self, prompt: str, model: str = "gemini-2.0-flash", project_id: str = ""):
        url = f"{BASE_URL}/{API_VERSION}:streamGenerateContent?alt=sse"
        
        inner_request = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ],
            "tools": [{"google_search": {}}],
            "generationConfig": {
                "temperature": 1.0,
                "maxOutputTokens": 8192,
            }
        }

        payload = {
            "model": model,
            "project": project_id,
            "user_prompt_id": f"pysearch-{int(time.time())}",
            "request": inner_request
        }

        with self.http_client.stream("POST", url, json=payload) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data_str = line[len("data: "):]
                    if data_str == "[DONE]":
                        break
                    yield json.loads(data_str)
