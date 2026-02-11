#!/bin/bash
#
# Docker-based Certbot Wildcard Certificate Generator for AutoDNS
#
# Usage:
#   ./docker-certbot.sh example.com
#   ./docker-certbot.sh example.com --staging
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Export USER_ID and GROUP_ID for docker-compose
export USER_ID=$(id -u)
export GROUP_ID=$(id -g)

# Check if domain is provided
if [ -z "$1" ]; then
    echo "Usage: $0 <domain> [--staging]"
    echo ""
    echo "Examples:"
    echo "  $0 example.com"
    echo "  $0 example.com --staging"
    echo ""
    exit 1
fi

DOMAIN="$1"
STAGING_FLAG=""

# Check for staging flag
if [ "$2" == "--staging" ]; then
    STAGING_FLAG="--staging"
    echo "🧪 Using Let's Encrypt STAGING server (for testing)"
fi

echo "========================================================================"
echo "🔐 Docker Certbot Wildcard Certificate Generator"
echo "========================================================================"
echo "Domain: $DOMAIN"
echo "Wildcard: *.$DOMAIN"
echo "========================================================================"
echo ""

# Check if .env exists
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "❌ ERROR: .env file not found"
    echo "   Please create .env with your autodns credentials"
    exit 1
fi

# Build Docker image if it doesn't exist
if ! docker images | grep -q "autodns-certbot"; then
    echo "🔨 Building Docker image..."
    docker compose build
    echo ""
fi

# Create directories for certificates (must exist before Docker mounts them)
# If Docker creates them, they'll be owned by root and cause permission errors
mkdir -p "$SCRIPT_DIR/letsencrypt"
mkdir -p "$SCRIPT_DIR/letsencrypt-log"
mkdir -p "$SCRIPT_DIR/letsencrypt-lib"

# Check if directories are owned by root (common issue after first Docker run)
if ! [ -O "$SCRIPT_DIR/letsencrypt" ] || ! [ -O "$SCRIPT_DIR/letsencrypt-log" ] || ! [ -O "$SCRIPT_DIR/letsencrypt-lib" ]; then
    echo "⚠️  WARNING: Permission issue detected!"
    echo "   Some directories are not owned by your user (likely owned by root)."
    echo "   Run this command to fix:"
    echo ""
    echo "   sudo chown -R \$(id -u):\$(id -g) letsencrypt letsencrypt-log letsencrypt-lib"
    echo ""
    read -p "Press Enter to continue anyway, or Ctrl+C to abort and fix permissions first..."
fi

echo "🚀 Running certbot in Docker container..."
echo ""

# Run certbot
docker compose run --rm certbot \
    certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook /opt/certbot/certbot_auth_hook.py \
    --manual-cleanup-hook /opt/certbot/certbot_cleanup_hook.py \
    -d "$DOMAIN" \
    -d "*.$DOMAIN" \
    --agree-tos \
    --register-unsafely-without-email \
    $STAGING_FLAG

EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "========================================================================"
    echo "✅ SUCCESS! Certificate generated"
    echo "========================================================================"
    echo ""
    echo "📄 Certificate files location:"
    echo "   Host: $SCRIPT_DIR/letsencrypt/live/$DOMAIN/"
    echo "   Container: /etc/letsencrypt/live/$DOMAIN/"
    echo ""
    echo "📄 Files:"
    echo "   Certificate: ./letsencrypt/live/$DOMAIN/fullchain.pem"
    echo "   Private Key: ./letsencrypt/live/$DOMAIN/privkey.pem"
    echo ""
    echo "🔄 Auto-renewal:"
    echo "   Use the same command to renew (certbot will detect existing cert)"
    echo "   Or set up a cron job to run this script periodically"
    echo ""
    echo "💡 Test the certificate:"
    echo "   ls -la ./letsencrypt/live/$DOMAIN/"
    echo ""
else
    echo ""
    echo "========================================================================"
    echo "❌ Certificate generation failed (exit code: $EXIT_CODE)"
    echo "========================================================================"
    exit $EXIT_CODE
fi
