#!/usr/bin/env python3
"""
List all available domains and DNS zones in autodns account
"""
from autodns_api import AutoDNSAPI
import json


def main():
    api = AutoDNSAPI()

    print("=" * 60)
    print("AutoDNS Account Overview")
    print("=" * 60)

    # List domains
    print("\n1. Listing domains...")
    try:
        domain_response = api.domain_list()

        if domain_response.get('status', {}).get('type') == 'SUCCESS':
            domains = domain_response.get('data', [])
            print(f"✓ Found {len(domains)} domain(s)")

            if domains:
                print("\nDomains in your account:")
                for i, domain in enumerate(domains, 1):
                    name = domain.get('name', 'N/A')
                    status = domain.get('status', 'N/A')
                    print(f"  {i}. {name} (Status: {status})")
            else:
                print("  (no domains found)")
        else:
            print(f"✗ Error: {domain_response.get('status', {}).get('text')}")

    except Exception as e:
        print(f"✗ Error listing domains: {e}")

    # List DNS zones
    print("\n2. Listing DNS zones...")
    try:
        zone_response = api.zone_list()

        if zone_response.get('status', {}).get('type') == 'SUCCESS':
            zones = zone_response.get('data', [])
            print(f"✓ Found {len(zones)} DNS zone(s)")

            if zones:
                print("\nDNS Zones in your account:")
                for i, zone in enumerate(zones, 1):
                    origin = zone.get('origin', 'N/A')
                    records_count = len(zone.get('resourceRecords', []))
                    print(f"  {i}. {origin} ({records_count} records)")
            else:
                print("  (no zones found)")
        else:
            print(f"✗ Error: {zone_response.get('status', {}).get('text')}")

    except Exception as e:
        print(f"✗ Error listing zones: {e}")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
