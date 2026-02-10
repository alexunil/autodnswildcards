# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**autodns** is a Python API client for the AutoDNS/InterNetX Domain Robot API. It provides programmatic access to domain registration, DNS zone management, and related services.

## API Documentation

- **Official Documentation**: https://help.internetx.com/display/APIXMLDE/
- **JSON API Basics**: https://help.internetx.com/display/APIXMLEN/JSON+API+basics
- **Authentication**: https://help.internetx.com/display/APIXMLDE/Authentifizierung

## Setup

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure credentials
cp .env.example .env
# Edit .env with your autodns credentials
```

## Configuration

Environment variables in `.env`:

- `AUTODNS_USER`: API username (e.g., apiusergy)
- `AUTODNS_PASSWORD`: API password
- `AUTODNS_CONTEXT`: Context number (1 = Demo, 4 = Production)
- `AUTODNS_API_URL`: API endpoint URL

## Testing Connection

```bash
# Test API connection and authentication
python test_connection.py
```

## API Usage

```python
from autodns_api import AutoDNSAPI

# Initialize client (uses .env credentials by default)
api = AutoDNSAPI()

# Test connection
result = api.hello()

# Domain operations
domains = api.domain_list()
domain_info = api.domain_info('example.com')

# DNS zone operations
zones = api.zone_list()
zone_info = api.zone_info('example.com')
```

## API Architecture

### Authentication

- **Method**: HTTP Basic Auth + Context Header
- **Headers**:
  - `Authorization: Basic <base64(user:password)>`
  - `X-Domainrobot-Context: <context_number>`
  - `User-Agent: <client_identifier>` (mandatory)

### Endpoints

- **Live**: `https://api.autodns.com/v1`
- **Demo**: `https://api.demo.autodns.com/v1`

### Rate Limiting

- **Limit**: 3 requests per second per IP address
- Exceeding this limit will result in HTTP 429 errors

### Request Patterns

- **Create**: `POST /objecttype`
- **Read**: `GET /objecttype/{identifier}`
- **Update**: `PUT /objecttype/{identifier}`
- **Delete**: `DELETE /objecttype/{identifier}`
- **Search**: `POST /objecttype/_search`

### Response Format

All responses include:
- `status`: "S" (success), "E" (error), or "N" (notification/pending)
- `stid`: Unique transaction ID
- `object`: Request object type and identifier
- `data`: Array of result elements

## 2FA Considerations

**Important**: The JSON API does **NOT** support Two-Factor Authentication (2FA). Only the XML API supports 2FA.

- If 2FA is required, the XML API must be used instead
- **Recommendation**: Disable 2FA for API-only users
- API users typically don't need 2FA as they use programmatic authentication with secure passwords stored in `.env`

## Context Numbers

- **Context 1**: Demo/Test system (`https://api.demo.autodns.com/v1`)
- **Context 4**: Production/Live system (`https://api.autodns.com/v1`)

## Common Operations

### Domain Management
- Register domains
- Update domain settings (nameservers, contacts, etc.)
- Renew domains
- Transfer domains
- Delete/cancel domains

### DNS Zone Management
- Create DNS zones
- Update DNS records (A, AAAA, CNAME, MX, TXT, etc.)
- Delete zones
- Import/export zone files

## Certbot Integration (Wildcard Certificates)

This project includes certbot hooks for automated Let's Encrypt wildcard certificate generation via DNS-01 challenge.

### Quick Start

```bash
# Test with staging (recommended first)
sudo ./certbot_wildcard.sh example.com --staging

# Generate production certificate
sudo ./certbot_wildcard.sh example.com
```

### How It Works

1. **certbot_auth_hook.py**: Creates `_acme-challenge` TXT record during DNS-01 validation
2. **certbot_cleanup_hook.py**: Removes the TXT record after validation
3. **certbot_wildcard.sh**: Wrapper script that calls certbot with correct parameters

### Certificate Location

```
/etc/letsencrypt/live/<domain>/
├── fullchain.pem    # Full certificate chain (use in web server)
├── privkey.pem      # Private key (keep secret!)
├── cert.pem         # Certificate only
└── chain.pem        # Intermediate certificates
```

### Auto-Renewal

Certbot automatically sets up renewal. The hooks are reused during renewal:

```bash
# Test renewal
sudo certbot renew --dry-run

# Check renewal timer
sudo systemctl status certbot.timer
```

### Manual Hook Execution

For debugging or custom certbot commands:

```bash
certbot certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook /path/to/certbot_auth_hook.py \
    --manual-cleanup-hook /path/to/certbot_cleanup_hook.py \
    -d example.com \
    -d "*.example.com" \
    --agree-tos
```

**Important**: Hooks must run with activated venv and loaded `.env` credentials.

See `CERTBOT_GUIDE.md` for detailed documentation.

## Security Notes

- **Never commit `.env`** - it's in `.gitignore`
- Store credentials in `.env` file only
- Use context 1 (demo) for testing before production operations
- Be aware of rate limiting (3 req/s)
- **Private keys** in `/etc/letsencrypt/` must never be shared or committed
