#!/usr/bin/env python3
"""
Example: Add a TXT record to a domain
Domain: example.com
Record: _hello-world TXT "Hello from AutoDNS API!"
"""
from autodns_api import AutoDNSAPI
import json


def main():
    # Initialize API client
    api = AutoDNSAPI()

    domain = 'example.com'
    print(f"Working with domain: {domain}")
    print("=" * 60)

    # Step 1: Get current zone information
    print("\n1. Fetching current zone configuration...")
    try:
        zone_response = api.zone_info(domain)

        if zone_response.get('status', {}).get('type') == 'SUCCESS':
            zone_data = zone_response.get('data', [{}])[0]
            current_records = zone_data.get('resourceRecords', [])

            print(f"✓ Zone found with {len(current_records)} records")
            print("\nCurrent TXT records:")
            txt_records = [r for r in current_records if r.get('type') == 'TXT']
            if txt_records:
                for record in txt_records:
                    print(f"  - {record.get('name', '@')} TXT \"{record.get('value')}\"")
            else:
                print("  (no TXT records found)")
        else:
            print(f"✗ Error fetching zone: {zone_response.get('status', {}).get('text')}")
            return

    except Exception as e:
        print(f"✗ Error: {e}")
        return

    # Step 2: Prepare new TXT record
    print("\n2. Preparing new TXT record...")
    new_txt_record = {
        'name': '_hello-world',  # Subdomain name (use '@' for root domain)
        'type': 'TXT',
        'value': 'Hello from AutoDNS API!',
        'ttl': 3600  # TTL in seconds (1 hour)
    }
    print(f"   Name: {new_txt_record['name']}.{domain}")
    print(f"   Type: {new_txt_record['type']}")
    print(f"   Value: \"{new_txt_record['value']}\"")
    print(f"   TTL: {new_txt_record['ttl']}s")

    # Step 3: Add new record to existing records
    print("\n3. Adding new record to zone...")
    updated_records = current_records + [new_txt_record]

    # Step 4: Prepare update payload
    zone_update = {
        'origin': domain,
        'resourceRecords': updated_records
    }

    # Step 5: Ask for confirmation
    print("\n" + "=" * 60)
    print("⚠️  READY TO UPDATE ZONE")
    print("=" * 60)
    print(f"This will add a TXT record to the LIVE domain: {domain}")
    print(f"New record: _hello-world.{domain} TXT \"Hello from AutoDNS API!\"")

    confirm = input("\nProceed with update? (yes/no): ").strip().lower()

    if confirm != 'yes':
        print("\n❌ Update cancelled.")
        return

    # Step 6: Update the zone
    print("\n4. Updating zone...")
    try:
        update_response = api.zone_update(domain, zone_update)

        if update_response.get('status', {}).get('type') == 'SUCCESS':
            print("✓ Zone updated successfully!")
            print(f"   Transaction ID: {update_response.get('stid')}")

            # Verify the change
            print("\n5. Verifying changes...")
            verify_response = api.zone_info(domain)
            if verify_response.get('status', {}).get('type') == 'SUCCESS':
                verify_data = verify_response.get('data', [{}])[0]
                verify_records = verify_data.get('resourceRecords', [])
                txt_records = [r for r in verify_records if r.get('type') == 'TXT']

                print(f"✓ Zone now has {len(verify_records)} total records")
                print("\nAll TXT records:")
                for record in txt_records:
                    print(f"  - {record.get('name', '@')} TXT \"{record.get('value')}\"")
        else:
            print(f"✗ Update failed: {update_response.get('status', {}).get('text')}")
            print(f"   Details: {json.dumps(update_response, indent=2)}")

    except Exception as e:
        print(f"✗ Error during update: {e}")
        return

    print("\n" + "=" * 60)
    print("✅ DONE!")
    print("=" * 60)
    print(f"\nYou can verify the TXT record with:")
    print(f"  dig _hello-world.{domain} TXT")
    print(f"  nslookup -type=TXT _hello-world.{domain}")
    print("\nNote: DNS propagation may take a few minutes.")


if __name__ == '__main__':
    main()
