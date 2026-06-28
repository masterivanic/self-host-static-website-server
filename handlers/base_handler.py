from token_server import TokenManager

class BaseHandler:
    def __init__(self, token_manager: TokenManager):
        self.token_manager = token_manager
        self.token_data = None

    def require_authentication(self, headers: dict) -> tuple[bool, str | None]:
        auth_header = headers.get("Authorization")
        
        if not auth_header:
            return False, "Missing authentication token"
        
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
        else:
            token = auth_header
        
        valid, result = self.token_manager.validate_token(token)
        
        if not valid:
            return False, result.get("error", "Invalid token")
        
        self.token_data = result
        return True, None

    def get_client_id(self) -> str:
        return self.token_data.get("client_id", "unknown") if self.token_data else "unauth"