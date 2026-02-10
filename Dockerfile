FROM certbot/certbot:latest

# Install dig (bind-tools) for DNS propagation checks
RUN apk add --no-cache bind-tools

# Install Python dependencies for autodns API
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Fix permissions for non-root user
RUN mkdir -p /etc/letsencrypt /var/log/letsencrypt /var/lib/letsencrypt && \
    chmod -R 777 /etc/letsencrypt /var/log/letsencrypt /var/lib/letsencrypt

# Copy autodns API client and hooks
COPY autodns_api.py /opt/certbot/
COPY certbot_auth_hook.py /opt/certbot/
COPY certbot_cleanup_hook.py /opt/certbot/

# Make hooks executable
RUN chmod +x /opt/certbot/certbot_auth_hook.py \
    && chmod +x /opt/certbot/certbot_cleanup_hook.py

# Set working directory
WORKDIR /opt/certbot

# Default command (can be overridden)
ENTRYPOINT ["certbot"]
CMD ["--help"]
