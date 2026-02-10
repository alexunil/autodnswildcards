# Certbot mit Docker für AutoDNS

Diese Anleitung erklärt, wie du certbot in Docker verwendest, um Wildcard-Zertifikate über die autodns API zu erstellen.

## 🎯 Vorteile der Docker-Lösung

- ✅ Keine systemweite certbot-Installation nötig
- ✅ Isolierte Umgebung mit allen Dependencies
- ✅ Einfacher zu deployen und zu warten
- ✅ Portabel zwischen verschiedenen Systemen
- ✅ Keine Konflikte mit anderen Python-Projekten

## 📋 Voraussetzungen

```bash
# Docker und Docker Compose müssen installiert sein
docker --version
docker compose version
```

## 🚀 Schnellstart

### 1. Docker Image bauen

```bash
# Automatisch beim ersten Aufruf, oder manuell:
docker compose build
```

### 2. Wildcard-Zertifikat erstellen

```bash
# Test mit Staging (empfohlen!)
./docker-certbot.sh example.com --staging

# Produktions-Zertifikat
./docker-certbot.sh example.com
```

### 3. Zertifikat verwenden

Die Zertifikate werden im lokalen Verzeichnis gespeichert:

```bash
./letsencrypt/live/example.com/
├── fullchain.pem    # Vollständiges Zertifikat
├── privkey.pem      # Private Key
├── cert.pem         # Nur Zertifikat
└── chain.pem        # Intermediate Zertifikate
```

## 📁 Projektstruktur

```
autodns/
├── Dockerfile                   # Baut certbot-Image mit autodns-Support
├── docker-compose.yml          # Service-Definition
├── docker-certbot.sh           # Wrapper-Script
├── autodns_api.py              # API-Client (wird ins Image kopiert)
├── certbot_auth_hook.py        # Auth-Hook (wird ins Image kopiert)
├── certbot_cleanup_hook.py     # Cleanup-Hook (wird ins Image kopiert)
├── .env                        # AutoDNS Credentials (nicht committen!)
├── letsencrypt/                # Zertifikate (wird gemountet)
└── letsencrypt-log/            # Logs (wird gemountet)
```

## 🔧 Manuelle Docker-Befehle

### Image bauen

```bash
docker compose build
```

### Zertifikat erstellen

```bash
docker compose run --rm certbot \
    certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook /opt/certbot/certbot_auth_hook.py \
    --manual-cleanup-hook /opt/certbot/certbot_cleanup_hook.py \
    -d example.com \
    -d "*.example.com" \
    --agree-tos \
    --manual-public-ip-logging-ok
```

### Zertifikat erneuern

```bash
docker compose run --rm certbot renew
```

### Nur eine Domain (kein Wildcard)

```bash
docker compose run --rm certbot \
    certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook /opt/certbot/certbot_auth_hook.py \
    --manual-cleanup-hook /opt/certbot/certbot_cleanup_hook.py \
    -d example.com \
    --agree-tos
```

### Interaktive Shell im Container

```bash
docker compose run --rm --entrypoint /bin/sh certbot
```

## 🔄 Automatische Erneuerung mit Cron

### Cron-Job einrichten (auf dem Host)

```bash
# Crontab bearbeiten
crontab -e

# Füge hinzu (prüft täglich um 3:00 Uhr morgens):
0 3 * * * cd /home/alex/autodns && ./docker-certbot.sh example.com >> /var/log/certbot-renewal.log 2>&1
```

### Systemd Timer (Alternative)

Erstelle `/etc/systemd/system/certbot-autodns.service`:

```ini
[Unit]
Description=Renew Let's Encrypt certificates via autodns
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
WorkingDirectory=/home/alex/autodns
ExecStart=/home/alex/autodns/docker-certbot.sh example.com
User=root
```

Erstelle `/etc/systemd/system/certbot-autodns.timer`:

```ini
[Unit]
Description=Timer for certbot autodns renewal

[Timer]
OnCalendar=daily
RandomizedDelaySec=1h
Persistent=true

[Install]
WantedBy=timers.target
```

Aktivieren:

```bash
sudo systemctl enable certbot-autodns.timer
sudo systemctl start certbot-autodns.timer
sudo systemctl status certbot-autodns.timer
```

## 🔍 Troubleshooting

### Problem: "Cannot connect to the Docker daemon"

**Lösung**: Docker-Service starten
```bash
sudo systemctl start docker
```

### Problem: "Permission denied" beim Zugriff auf .env

**Ursache**: Docker kann .env nicht lesen

**Lösung**: Berechtigungen prüfen
```bash
chmod 600 .env
```

### Problem: Image nicht gefunden

**Lösung**: Image neu bauen
```bash
docker compose build --no-cache
```

### Problem: Hooks schlagen fehl

**Debug**: Container interaktiv starten
```bash
docker compose run --rm --entrypoint /bin/sh certbot

# Im Container:
cd /opt/certbot
python certbot_auth_hook.py  # Testen
```

### Problem: Zertifikate nicht sichtbar auf Host

**Ursache**: Volume-Mount funktioniert nicht

**Lösung**: Prüfe docker-compose.yml volumes-Sektion
```bash
ls -la ./letsencrypt/
```

## 🌐 Zertifikat in Webserver verwenden

### Nginx (auf dem Host oder in anderem Container)

```nginx
server {
    listen 443 ssl http2;
    server_name example.com *.example.com;

    ssl_certificate /home/alex/autodns/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /home/alex/autodns/letsencrypt/live/example.com/privkey.pem;

    # ... weitere Konfiguration
}
```

### Mit Docker Compose (Nginx + Certbot)

Erweitere `docker-compose.yml`:

```yaml
services:
  certbot:
    # ... wie oben

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./letsencrypt:/etc/letsencrypt:ro  # Zertifikate lesen
    depends_on:
      - certbot
```

## 📊 Vergleich: Docker vs. Native

| Feature | Docker | Native |
|---------|--------|--------|
| Installation | `docker compose build` | `apt install certbot python3-venv` |
| Dependencies | Im Image isoliert | System-weit oder venv |
| Root-Rechte | Nur für Docker | Für certbot + /etc/letsencrypt |
| Portabilität | ✅ Hoch | ⚠️ System-abhängig |
| Updates | `docker compose build` | `apt update && apt upgrade` |
| Zertifikat-Pfad | `./letsencrypt/` | `/etc/letsencrypt/` |

## 🔐 Sicherheit

- ✅ `.env` wird nur als volume gemountet, nicht ins Image kopiert
- ✅ `.dockerignore` verhindert Kopieren sensibler Dateien
- ✅ Hooks laufen mit geringsten nötigen Rechten
- ⚠️ Private Keys in `./letsencrypt/` schützen (chmod 600)
- ⚠️ Docker muss mit Root laufen (oder User in docker-Gruppe)

## 💡 Tipps

1. **Immer erst mit `--staging` testen!**
   - Let's Encrypt hat Rate Limits (5 Zertifikate/Woche)
   - Staging hat höhere Limits

2. **Image nach Änderungen neu bauen**
   ```bash
   docker compose build --no-cache
   ```

3. **Logs prüfen**
   ```bash
   ls -la ./letsencrypt-log/
   cat ./letsencrypt-log/letsencrypt.log
   ```

4. **Zertifikat-Gültigkeit prüfen**
   ```bash
   docker compose run --rm certbot certificates
   ```

5. **Alte Container aufräumen**
   ```bash
   docker compose down
   docker system prune -f
   ```

## ✅ Checkliste

- [ ] Docker und Docker Compose installiert
- [ ] `.env` Datei mit autodns Credentials erstellt
- [ ] Docker Image gebaut (`docker compose build`)
- [ ] Test mit `--staging` erfolgreich
- [ ] Produktions-Zertifikat erstellt
- [ ] Zertifikat in Webserver eingebunden
- [ ] Auto-Renewal eingerichtet (Cron/Systemd)
- [ ] Backup der `./letsencrypt/` Verzeichnis eingerichtet

## 🎉 Fertig!

Deine Docker-basierte certbot-Lösung ist einsatzbereit!

---

**Hinweis**: Zertifikate werden lokal in `./letsencrypt/` gespeichert und sind nach Container-Neustarts persistent.
