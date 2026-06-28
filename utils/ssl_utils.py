import os
import ssl
from typing import Tuple

def setup_ssl_context(cert_file: str, key_file: str) -> ssl.SSLContext:
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(cert_file, key_file)
    # Set modern TLS settings
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.set_ciphers('ECDHE+AESGCM:ECDHE+CHACHA20:DHE+AESGCM:DHE+CHACHA20:!aNULL:!MD5:!DSS')
    return context

def check_certificate_files(cert_file: str, key_file: str) -> bool:
    if not os.path.exists(cert_file):
        print(f"Certificate file not found: {cert_file}")
        return False
    if not os.path.exists(key_file):
        print(f"Private key file not found: {key_file}")
        return False
    return True