#!/usr/bin/env python3
import argparse
from token_server import TokenManager

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-id", help="Client identifier")
    parser.add_argument("--expiry-hours", type=int, default=24, help="Token expiry in hours")
    args = parser.parse_args()

    token_manager = TokenManager()
    token, token_data = token_manager.generate_token(args.client_id, args.expiry_hours)
    
    print(f"Token generated successfully!")
    print(f"Token: {token}")
    print(f"Client ID: {token_data['client_id']}")
    print(f"Expires at: {token_data['expires_at']}")

if __name__ == "__main__":
    main()