#!/usr/bin/env python3
"""
AutoDNS API Client

Official documentation: https://help.internetx.com/display/APIXMLDE/
"""
import os
import base64
import requests
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AutoDNSAPI:
    """Client for autodns JSON API"""

    def __init__(
        self,
        user: Optional[str] = None,
        password: Optional[str] = None,
        context: Optional[str] = None,
        api_url: Optional[str] = None
    ):
        """
        Initialize autodns API client

        Args:
            user: AutoDNS username (default: from AUTODNS_USER env var)
            password: AutoDNS password (default: from AUTODNS_PASSWORD env var)
            context: Context number - 1 for demo, 4 for production (default: from AUTODNS_CONTEXT)
            api_url: API base URL (default: from AUTODNS_API_URL or production URL)
        """
        self.user = user or os.getenv('AUTODNS_USER')
        self.password = password or os.getenv('AUTODNS_PASSWORD')
        self.context = context or os.getenv('AUTODNS_CONTEXT', '4')
        self.api_url = api_url or os.getenv('AUTODNS_API_URL', 'https://api.autodns.com/v1')

        if not self.user or not self.password:
            raise ValueError("AutoDNS credentials not provided")

        self.session = requests.Session()
        self.session.headers.update(self._get_headers())

    def _get_headers(self) -> Dict[str, str]:
        """Generate authentication headers"""
        credentials = f"{self.user}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()

        return {
            'Authorization': f'Basic {encoded_credentials}',
            'X-Domainrobot-Context': self.context,
            'User-Agent': 'autodns-api-client/1.0',
            'Content-Type': 'application/json'
        }

    def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make API request

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint (e.g., '/domain')
            data: Request body data
            params: URL query parameters

        Returns:
            API response as dictionary

        Raises:
            requests.exceptions.RequestException: On network errors
        """
        url = f"{self.api_url}{endpoint}"

        response = self.session.request(
            method=method,
            url=url,
            json=data,
            params=params,
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    def hello(self) -> Dict[str, Any]:
        """Test API connection"""
        return self._request('GET', '/hello')

    # Domain operations
    def domain_info(self, domain: str) -> Dict[str, Any]:
        """Get domain information"""
        return self._request('GET', f'/domain/{domain}')

    def domain_list(self, search_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search/list domains"""
        return self._request('POST', '/domain/_search', data=search_params or {})

    def domain_create(self, domain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create/register a domain"""
        return self._request('POST', '/domain', data=domain_data)

    def domain_update(self, domain: str, domain_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update domain settings"""
        return self._request('PUT', f'/domain/{domain}', data=domain_data)

    def domain_delete(self, domain: str) -> Dict[str, Any]:
        """Delete/cancel a domain"""
        return self._request('DELETE', f'/domain/{domain}')

    # DNS zone operations
    def zone_info(self, zone: str) -> Dict[str, Any]:
        """Get DNS zone information"""
        return self._request('GET', f'/zone/{zone}')

    def zone_list(self, search_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Search/list DNS zones"""
        return self._request('POST', '/zone/_search', data=search_params or {})

    def zone_create(self, zone_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a DNS zone"""
        return self._request('POST', '/zone', data=zone_data)

    def zone_update(self, zone: str, zone_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update DNS zone records"""
        return self._request('PUT', f'/zone/{zone}', data=zone_data)

    def zone_delete(self, zone: str) -> Dict[str, Any]:
        """Delete a DNS zone"""
        return self._request('DELETE', f'/zone/{zone}')


if __name__ == '__main__':
    # Quick test
    api = AutoDNSAPI()
    try:
        result = api.hello()
        print("Connection successful!")
        print(f"Response: {result}")
    except Exception as e:
        print(f"Connection failed: {e}")
