import os

class Config:
    DEFAULT_DIRECTORY = os.getcwd()
    DEFAULT_HTTP_PORT = 8000
    DEFAULT_HTTPS_PORT = 8443
    DEFAULT_CERT_FILE = "server.crt"
    DEFAULT_KEY_FILE = "server.key"
    TOKEN_FILE = "tokens.json"
    TOKEN_EXPIRY_HOURS = 24