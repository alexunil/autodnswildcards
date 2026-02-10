#!/usr/bin/env python3
"""
Certbot cleanup hook for autodns API

This script is called by certbot after DNS-01 challenge to remove the TXT record.

Environment variables set by certbot:
- CERTBOT_DOMAIN: Domain being authenticated
- CERTBOT_VALIDATION: Validation string for the TXT record
- CERTBOT_TOKEN: Unique token for this validation
"""
import os
import sys
from autodns_api import AutoDNSAPI


def main():
    # Get certbot environment variables
    domain = os.environ.get('CERTBOT_DOMAIN')
    validation = os.environ.get('CERTBOT_VALIDATION')
    token = os.environ.get('CERTBOT_TOKEN')

    print("=" * 70)
    print("🧹 Certbot AutoDNS Cleanup Hook")
    print("=" * 70)
    print(f"Domain: {domain}")
    print(f"Validation: {validation}")
    print(f"Token: {token}")

    if not domain:
        print("❌ ERROR: CERTBOT_DOMAIN not set")
        sys.exit(1)

    record_name = '_acme-challenge'
    full_domain = f"{record_name}.{domain}"

    print(f"\n🗑️  Removing TXT record: {full_domain}")

    try:
        api = AutoDNSAPI()

        # Step 1: Get current zone
        print("\n[1/2] Fetching current DNS zone...")
        zone_response = api.zone_info(domain)

        if zone_response.get('status', {}).get('type') != 'SUCCESS':
            print(f"❌ Failed to fetch zone: {zone_response.get('status', {}).get('text')}")
            sys.exit(1)

        zone_data = zone_response.get('data', [{}])[0]
        current_records = zone_data.get('resourceRecords', [])
        print(f"✅ Zone found with {len(current_records)} records")

        # Step 2: Remove _acme-challenge records
        print("\n[2/2] Removing _acme-challenge records...")
        filtered_records = [
            r for r in current_records
            if not (r.get('name') == record_name and r.get('type') == 'TXT')
        ]

        removed_count = len(current_records) - len(filtered_records)

        if removed_count == 0:
            print("ℹ️  No _acme-challenge records found (already cleaned up)")
            print("\n" + "=" * 70)
            print("✅ Cleanup hook completed")
            print("=" * 70)
            return

        zone_update = {
            'origin': domain,
            'resourceRecords': filtered_records
        }

        update_response = api.zone_update(domain, zone_update)

        if update_response.get('status', {}).get('type') != 'SUCCESS':
            print(f"❌ Failed to update zone: {update_response.get('status', {}).get('text')}")
            sys.exit(1)

        print(f"✅ Removed {removed_count} _acme-challenge record(s)")
        print(f"   Transaction ID: {update_response.get('stid')}")

        print("\n" + "=" * 70)
        print("✅ Cleanup hook completed successfully!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
