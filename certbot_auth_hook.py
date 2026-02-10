#!/usr/bin/env python3
"""
Certbot authentication hook for autodns API

This script is called by certbot during DNS-01 challenge to create the TXT record.

Environment variables set by certbot:
- CERTBOT_DOMAIN: Domain being authenticated
- CERTBOT_VALIDATION: Validation string for the TXT record
- CERTBOT_TOKEN: Unique token for this validation
"""
import os
import sys
import time
import subprocess
from autodns_api import AutoDNSAPI


def wait_for_dns_propagation(domain, expected_value, max_wait=120):
    """
    Wait for DNS record to propagate

    Args:
        domain: Full domain name (e.g., _acme-challenge.example.com)
        expected_value: Expected TXT record value
        max_wait: Maximum seconds to wait
    """
    print(f"⏳ Waiting for DNS propagation of {domain}...")

    start_time = time.time()
    while time.time() - start_time < max_wait:
        try:
            result = subprocess.run(
                ['dig', '+short', domain, 'TXT'],
                capture_output=True,
                text=True,
                timeout=10
            )

            # Remove quotes from dig output
            current_value = result.stdout.strip().strip('"')

            if current_value == expected_value:
                elapsed = int(time.time() - start_time)
                print(f"✅ DNS propagated successfully after {elapsed}s")
                return True

            time.sleep(5)

        except Exception as e:
            print(f"⚠️  DNS check failed: {e}")
            time.sleep(5)

    print(f"⚠️  DNS propagation timeout after {max_wait}s")
    return False


def main():
    # Get certbot environment variables
    domain = os.environ.get('CERTBOT_DOMAIN')
    validation = os.environ.get('CERTBOT_VALIDATION')
    token = os.environ.get('CERTBOT_TOKEN')

    if not all([domain, validation]):
        print("❌ ERROR: Missing required environment variables")
        print("   CERTBOT_DOMAIN:", domain)
        print("   CERTBOT_VALIDATION:", validation)
        sys.exit(1)

    print("=" * 70)
    print("🔐 Certbot AutoDNS Authentication Hook")
    print("=" * 70)
    print(f"Domain: {domain}")
    print(f"Validation: {validation}")
    print(f"Token: {token}")

    # DNS-01 challenge requires _acme-challenge subdomain
    record_name = '_acme-challenge'
    full_domain = f"{record_name}.{domain}"

    print(f"\n📝 Creating TXT record: {full_domain}")
    print(f"   Value: {validation}")

    try:
        api = AutoDNSAPI()

        # Step 1: Get current zone
        print("\n[1/3] Fetching current DNS zone...")
        zone_response = api.zone_info(domain)

        if zone_response.get('status', {}).get('type') != 'SUCCESS':
            print(f"❌ Failed to fetch zone: {zone_response.get('status', {}).get('text')}")
            sys.exit(1)

        zone_data = zone_response.get('data', [{}])[0]
        current_records = zone_data.get('resourceRecords', [])
        print(f"✅ Zone found with {len(current_records)} records")

        # Step 2: Remove any existing _acme-challenge records
        print("\n[2/3] Removing old _acme-challenge records...")
        filtered_records = [
            r for r in current_records
            if not (r.get('name') == record_name and r.get('type') == 'TXT')
        ]
        removed_count = len(current_records) - len(filtered_records)
        if removed_count > 0:
            print(f"✅ Removed {removed_count} old record(s)")
        else:
            print("✅ No old records found")

        # Step 3: Add new TXT record
        print("\n[3/3] Adding new TXT record...")
        new_record = {
            'name': record_name,
            'type': 'TXT',
            'value': validation,
            'ttl': 300  # 5 minutes - short TTL for quick updates
        }

        updated_records = filtered_records + [new_record]

        zone_update = {
            'origin': domain,
            'resourceRecords': updated_records
        }

        update_response = api.zone_update(domain, zone_update)

        if update_response.get('status', {}).get('type') != 'SUCCESS':
            print(f"❌ Failed to update zone: {update_response.get('status', {}).get('text')}")
            sys.exit(1)

        print(f"✅ TXT record added successfully")
        print(f"   Transaction ID: {update_response.get('stid')}")

        # Step 4: Wait for DNS propagation
        print("\n[4/4] Waiting for DNS propagation...")
        wait_for_dns_propagation(full_domain, validation, max_wait=120)

        # Additional safety wait
        print("⏳ Additional 10s safety wait...")
        time.sleep(10)

        print("\n" + "=" * 70)
        print("✅ Authentication hook completed successfully!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
