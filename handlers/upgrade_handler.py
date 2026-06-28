import http
import http.server

class UpgradeHandler(http.server.BaseHTTPRequestHandler):
    def __init__(self, *args, https_port=8443, **kwargs):
        self.https_port = https_port
        super().__init__(*args, **kwargs)

    def do_HEAD(self) -> None:
        self._redirect_to_https()

    def do_GET(self) -> None:
        self._redirect_to_https()

    def _redirect_to_https(self) -> None:
        host = self.headers.get("Host", "localhost")
        # Remove port if present
        if ':' in host:
            host = host.split(':')[0]
        
        self.send_response(http.HTTPStatus.MOVED_PERMANENTLY)
        self.send_header("Location", f"https://{host}:{self.https_port}{self.path}")
        self.end_headers()
        
    def log_message(self, format: str, *args) -> None:
        # Suppress error logs for HTTPS handshake attempts on HTTP port
        if "Bad request" not in format:
            super().log_message(format, *args)