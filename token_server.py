import os
import json
import time
import secrets
from typing import Dict, Optional, Tuple
from config import Config

class TokenManager:
    def __init__(self, token_file: str = Config.TOKEN_FILE):
        self.token_file = token_file
        self.tokens: Dict = {}
        self.load_tokens()

    def load_tokens(self) -> None:
        if os.path.exists(self.token_file):
            try:
                with open(self.token_file, 'r') as f:
                    self.tokens = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.tokens = {}
        else:
            self.tokens = {}

    def save_tokens(self) -> None:
        with open(self.token_file, 'w') as f:
            json.dump(self.tokens, f, indent=2)

    def generate_token(self, client_id: Optional[str] = None, expiry_hours: int = Config.TOKEN_EXPIRY_HOURS) -> Tuple[str, Dict]:
        token = secrets.token_urlsafe(32)
        expiry = time.time() + (expiry_hours * 3600)
        
        token_data = {
            "token": token,
            "client_id": client_id or f"client_{len(self.tokens) + 1}",
            "created_at": time.time(),
            "expires_at": expiry,
            "active": True
        }
        
        self.tokens[token] = token_data
        self.save_tokens()
        return token, token_data

    def validate_token(self, token: str) -> Tuple[bool, Dict]:
        if token not in self.tokens:
            return False, {"error": "Token not found"}
        
        token_data = self.tokens[token]
        
        if not token_data.get("active", True):
            return False, {"error": "Token is inactive"}
        
        if token_data["expires_at"] < time.time():
            return False, {"error": "Token has expired"}
        
        return True, token_data

    def revoke_token(self, token: str) -> bool:
        if token in self.tokens:
            self.tokens[token]["active"] = False
            self.save_tokens()
            return True
        return False

    def list_tokens(self) -> Dict:
        return {k: v for k, v in self.tokens.items() if v.get("active", True)}