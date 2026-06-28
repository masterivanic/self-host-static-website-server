import http
import http.server
import os
import io
import tarfile
import shutil
import typing
from urllib.parse import urlparse
from handlers.base_handler import BaseHandler
from token_server import TokenManager

class FileHandler(http.server.SimpleHTTPRequestHandler, BaseHandler):
    def __init__(self, *args, directory=None, token_manager=None, **kwargs):
        self.token_manager = token_manager or TokenManager()
        self.token_data = None
        self.directory = directory or os.getcwd()
        super().__init__(*args, directory=self.directory, **kwargs)

    def list_directory(self, *_: typing.Any, **__: typing.Any) -> None:
        self.send_error(http.HTTPStatus.NOT_FOUND, "File not found")

    def do_GET(self) -> None:
        if not self._authenticate():
            return
        super().do_GET()

    def do_PUT(self) -> None:
        if not self._authenticate():
            return
        
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length == 0:
                self.send_error(http.HTTPStatus.BAD_REQUEST, "Empty request body")
                return
            
            file_bytes = io.BytesIO(self.rfile.read(content_length))
            
            with tarfile.open(fileobj=file_bytes) as tar_file:
                if os.path.exists(self.directory):
                    shutil.rmtree(self.directory)
                os.makedirs(self.directory, exist_ok=True)
                tar_file.extractall(self.directory, filter="data")
            
            self.send_response(http.HTTPStatus.CREATED, "Page updated")
            self.end_headers()
            
        except tarfile.TarError as e:
            self.send_error(http.HTTPStatus.BAD_REQUEST, f"Invalid tar file: {str(e)}")
        except Exception as e:
            self.send_error(http.HTTPStatus.INTERNAL_SERVER_ERROR, f"Error: {str(e)}")

    def translate_path(self, path: str) -> str:
        sys_path = super().translate_path(path)
        if os.path.basename(sys_path).startswith("."):
            return ""
        return sys_path

    def _authenticate(self) -> bool:
        auth_header = self.headers.get("Authorization")
        
        if not auth_header:
            self.send_error(http.HTTPStatus.UNAUTHORIZED, "Missing authentication token")
            return False
        
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
        else:
            token = auth_header
        
        valid, result = self.token_manager.validate_token(token)
        
        if not valid:
            error_msg = result.get("error", "Invalid token")
            self.send_error(http.HTTPStatus.UNAUTHORIZED, error_msg)
            return False
        
        self.token_data = result
        return True

    def log_message(self, format: str, *args) -> None:
        client_id = self.get_client_id()
        super().log_message(f"[{client_id}] {format}", *args)

    def get_client_id(self) -> str:
        return self.token_data.get("client_id", "unknown") if self.token_data else "unauth"