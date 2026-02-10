#!/usr/bin/env python3
"""
Test script for autodns API connection
"""
import os
import base64
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

AUTODNS_USER = os.getenv('AUTODNS_USER')
AUTODNS_PASSWORD = os.getenv('AUTODNS_PASSWORD')
AUTODNS_CONTEXT = os.getenv('AUTODNS_CONTEXT', '4')
AUTODNS_API_URL = os.getenv('AUTODNS_API_URL', 'https://api.autodns.com/v1')


def get_auth_headers():
    """Generate authentication headers for autodns API"""
    # Create Basic Auth credentials
    credentials = f"{AUTODNS_USER}:{AUTODNS_PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        'Authorization': f'Basic {encoded_credentials}',
        'X-Domainrobot-Context': AUTODNS_CONTEXT,
        'User-Agent': 'autodns-api-test/1.0',
        'Content-Type': 'application/json'
    }

    return headers


def test_connection():
    """Test connection to autodns API"""
    print(f"Testing connection to: {AUTODNS_API_URL}")
    print(f"User: {AUTODNS_USER}")
    print(f"Context: {AUTODNS_CONTEXT}")

    # Test hello endpoint
    url = f"{AUTODNS_API_URL}/hello"
    headers = get_auth_headers()

    try:
        response = requests.get(url, headers=headers, timeout=10)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 200:
            print("\n✓ Connection successful!")
            return True
        elif response.status_code == 401:
            print("\n✗ Authentication failed!")
            print("Possible reasons:")
            print("  - Incorrect username or password")
            print("  - Wrong context number")
            return False
        else:
            print(f"\n✗ Unexpected status code: {response.status_code}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"\n✗ Connection error: {e}")
        return False


if __name__ == '__main__':
    print("=" * 50)
    print("AutoDNS API Connection Test")
    print("=" * 50)

    if not all([AUTODNS_USER, AUTODNS_PASSWORD]):
        print("ERROR: Missing credentials in .env file")
        exit(1)

    test_connection()

    print("\n" + "=" * 50)
