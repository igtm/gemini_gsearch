import json
import os
import time
from pathlib import Path
from typing import Optional, Dict, Any
import httpx

CLIENT_ID = "681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j.apps.googleusercontent.com"
CLIENT_SECRET = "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"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"

class AuthManager:
    def __init__(self):
        self.gemini_dir = Path.home() / ".gemini"
        self.oauth_file = self.gemini_dir / "oauth_creds.json"

    def load_credentials(self) -> Dict[str, Any]:
        if not self.oauth_file.exists():
            raise FileNotFoundError("Credentials not found: run 'gemini' to authenticate first")
        
        with open(self.oauth_file, "r") as f:
            return json.load(f)

    def is_expired(self, creds: Dict[str, Any]) -> bool:
        expiry = creds.get("expiry_date")
        if not expiry:
            return False
        # expiry_date is in milliseconds
        return (time.time() * 1000 + 300000) > expiry

    def refresh_token(self, creds: Dict[str, Any]) -> Dict[str, Any]:
        refresh_token = creds.get("refresh_token")
        if not refresh_token:
            raise ValueError("No refresh token available: run 'gemini' to re-authenticate")

        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        }

        resp = httpx.post(TOKEN_ENDPOINT, data=data)
        if resp.status_code != 200:
            raise Exception(f"Token refresh failed ({resp.status_code}): {resp.text}")

        new_data = resp.json()
        new_creds = {
            "access_token": new_data["access_token"],
            "refresh_token": refresh_token,
            "token_type": new_data.get("token_type", "Bearer"),
            "expiry_date": int(time.time() * 1000 + new_data["expires_in"] * 1000)
        }
        
        # Optionally save back to file if you want to persist the refresh across Python runs
        # For now, we'll just return it
        return new_creds

    def get_authenticated_client(self) -> httpx.Client:
        creds = self.load_credentials()
        if self.is_expired(creds):
            creds = self.refresh_token(creds)
            # Save the refreshed token back to the file
            with open(self.oauth_file, "w") as f:
                json.dump(creds, f)

        headers = {
            "Authorization": f"Bearer {creds['access_token']}",
            "Content-Type": "application/json",
        }
        return httpx.Client(headers=headers, timeout=60.0)
