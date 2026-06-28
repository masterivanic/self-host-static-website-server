import argparse
import http
import http.server
import threading
import ssl
import socket
from config import Config
from token_server import TokenManager
from handlers.file_handler import FileHandler
from handlers.upgrade_handler import UpgradeHandler
from utils.ssl_utils import setup_ssl_context, check_certificate_files

def start_upgrade_server(port: int, https_port: int) -> http.server.ThreadingHTTPServer:
    upgrade_server = http.server.ThreadingHTTPServer(
        ("0.0.0.0", port),
        lambda *args, **kwargs: UpgradeHandler(*args, https_port=https_port, **kwargs)
    )
    threading.Thread(target=upgrade_server.serve_forever, daemon=True).start()
    return upgrade_server

def create_handler(directory: str, token_manager: TokenManager):
    return lambda *args, **kwargs: FileHandler(
        *args,
        directory=directory,
        token_manager=token_manager,
        **kwargs
    )

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", default=Config.DEFAULT_DIRECTORY, help="Directory to serve")
    parser.add_argument("--http-port", type=int, default=Config.DEFAULT_HTTP_PORT, help="HTTP port (redirects to HTTPS)")
    parser.add_argument("--https-port", type=int, default=Config.DEFAULT_HTTPS_PORT, help="HTTPS port (secure)")
    parser.add_argument("--cert-file", default=Config.DEFAULT_CERT_FILE, help="SSL certificate file")
    parser.add_argument("--key-file", default=Config.DEFAULT_KEY_FILE, help="SSL private key file")
    parser.add_argument("--no-http", action="store_true", help="Disable HTTP redirect server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    args = parser.parse_args()

    token_manager = TokenManager()

    if not args.no_http:
        try:
            start_upgrade_server(args.http_port, args.https_port)
            print(f"HTTP redirect server running on http://{args.host}:{args.http_port}")
            print(f"  -> Redirects to https://{args.host}:{args.https_port}")
        except OSError as e:
            print(f"Warning: Could not start HTTP server on port {args.http_port}: {e}")
            print("  Make sure the port is not in use")

    if not check_certificate_files(args.cert_file, args.key_file):
        print(f"Error: Certificate files not found: {args.cert_file}, {args.key_file}")
        print("Please generate certificates first using: python generate_certs.py")
        return

    server = http.server.ThreadingHTTPServer(
        (args.host, args.https_port),
        create_handler(args.directory, token_manager)
    )

    try:
        context = setup_ssl_context(args.cert_file, args.key_file)
        server.socket = context.wrap_socket(server.socket, server_side=True)

        print(f"\n{'='*60}")
        print(f"Serving HTTPS on https://{args.host}:{args.https_port}")
        print(f"Serving directory: {args.directory}")
        print(f"Authentication required for all requests")
        print(f"Tokens stored in: {Config.TOKEN_FILE}")
        print(f"\nTo access the site:")
        if not args.no_http:
            print(f"  - Browser: http://localhost:{args.http_port} (redirects to HTTPS)")
            print(f"  - Browser: https://localhost:{args.https_port} (direct HTTPS)")
        else:
            print(f"  - Browser: https://localhost:{args.https_port}")
        print(f"\nTo generate a token:")
        print(f"  python generate_token.py")
        print(f"\nTo use the token with curl:")
        print(f"  curl -H 'Authorization: Bearer <token>' https://localhost:{args.https_port}/")
        print(f"{'='*60}\n")
        
        server.serve_forever()
        
    except ssl.SSLError as e:
        print(f"SSL Error: {e}")
        print("Make sure your certificates are valid")
    except socket.error as e:
        print(f"Socket Error: {e}")
        print(f"Port {args.https_port} might be in use or requires root privileges")
    except Exception as e:
        print(f"Error starting server: {e}")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()