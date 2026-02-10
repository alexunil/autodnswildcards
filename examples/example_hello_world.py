#!/usr/bin/env python3
"""
Hello World Example: Add a TXT record to a domain

Usage:
    python example_hello_world.py example.com

This script will:
1. Fetch the current DNS zone
2. Add a TXT record: _hello-world TXT "Hello from AutoDNS API!"
3. Update the zone
4. Verify the change
"""
import sys
from autodns_api import AutoDNSAPI


def add_txt_record(domain, record_name='_hello-world', record_value='Hello from AutoDNS API!'):
    """
    Add a TXT record to a domain's DNS zone

    Args:
        domain: Domain name (e.g., 'example.com')
        record_name: Subdomain/record name (e.g., '_hello-world' or '@' for root)
        record_value: TXT record value
    """
    api = AutoDNSAPI()

    print(f"🌐 Domain: {domain}")
    print(f"📝 Adding TXT record: {record_name}.{domain}")
    print(f"💬 Value: \"{record_value}\"")
    print("=" * 60)

    # Step 1: Fetch current zone
    print("\n[1/4] Fetching current zone...")
    try:
        zone_response = api.zone_info(domain)

        if zone_response.get('status', {}).get('type') != 'SUCCESS':
            print(f"❌ Error: {zone_response.get('status', {}).get('text')}")
            print("\nPossible reasons:")
            print("  • Domain not found in your account")
            print("  • API user doesn't have access to this domain")
            print("  • Domain is not configured for DNS management")
            print("\n💡 Solution:")
            print("  1. Log into autodns web interface")
            print(f"  2. Assign domain '{domain}' to API user 'apiusergy'")
            print("  3. Or grant API user access to all domains")
            return False

        zone_data = zone_response.get('data', [{}])[0]
        current_records = zone_data.get('resourceRecords', [])
        print(f"✅ Zone found with {len(current_records)} existing records")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔍 Possible reasons:")
        print("  • Domain not found in your account")
        print("  • API user doesn't have access to this domain")
        print("  • Domain is not configured for DNS management")
        print("\n💡 Solution:")
        print("  1. Log into autodns web interface")
        print(f"  2. Assign domain '{domain}' to API user")
        print("  3. Or grant API user access to all domains")
        print("\n📋 To check available domains, run:")
        print("     python list_domains_zones.py")
        return False

    # Step 2: Check if record already exists
    print("\n[2/4] Checking for existing record...")
    existing_txt = [r for r in current_records
                    if r.get('name') == record_name and r.get('type') == 'TXT']

    if existing_txt:
        print(f"⚠️  Record already exists with value: \"{existing_txt[0].get('value')}\"")
        overwrite = input("   Overwrite? (yes/no): ").strip().lower()
        if overwrite != 'yes':
            print("❌ Cancelled")
            return False
        # Remove old record
        current_records = [r for r in current_records
                          if not (r.get('name') == record_name and r.get('type') == 'TXT')]
    else:
        print("✅ No conflicts found")

    # Step 3: Add new TXT record
    print("\n[3/4] Preparing update...")
    new_record = {
        'name': record_name,
        'type': 'TXT',
        'value': record_value,
        'ttl': 3600
    }

    updated_records = current_records + [new_record]

    zone_update = {
        'origin': domain,
        'resourceRecords': updated_records
    }

    print(f"   Will add: {record_name}.{domain} TXT \"{record_value}\" (TTL: 3600s)")

    # Confirmation
    print("\n" + "=" * 60)
    print("⚠️  READY TO UPDATE DNS ZONE")
    print("=" * 60)
    confirm = input("Proceed? (yes/no): ").strip().lower()

    if confirm != 'yes':
        print("❌ Cancelled")
        return False

    # Step 4: Update zone
    print("\n[4/4] Updating DNS zone...")
    try:
        update_response = api.zone_update(domain, zone_update)

        if update_response.get('status', {}).get('type') == 'SUCCESS':
            print("✅ DNS zone updated successfully!")
            print(f"   Transaction ID: {update_response.get('stid')}")

            # Verify
            print("\n🔍 Verifying change...")
            verify = api.zone_info(domain)
            if verify.get('status', {}).get('type') == 'SUCCESS':
                verify_records = verify.get('data', [{}])[0].get('resourceRecords', [])
                added = [r for r in verify_records
                        if r.get('name') == record_name and r.get('type') == 'TXT']
                if added:
                    print(f"✅ Verified: {record_name}.{domain} = \"{added[0].get('value')}\"")

            print("\n" + "=" * 60)
            print("🎉 SUCCESS!")
            print("=" * 60)
            print(f"\n💡 Test the DNS record with:")
            print(f"   dig {record_name}.{domain} TXT")
            print(f"   nslookup -type=TXT {record_name}.{domain}")
            print("\n⏱  Note: DNS propagation may take 1-5 minutes")

            return True
        else:
            print(f"❌ Update failed: {update_response.get('status', {}).get('text')}")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python example_hello_world.py <domain>")
        print("Example: python example_hello_world.py example.com")
        sys.exit(1)

    domain = sys.argv[1]
    add_txt_record(domain)


if __name__ == '__main__':
    main()
