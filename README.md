# AutoDNS Wildcard Certificate Generator

🔐 Docker-basiertes Tool zum automatischen Erstellen von Let's Encrypt Wildcard-Zertifikaten via AutoDNS (InternetX / Schlund Technologies) DNS-01 Challenge.

## ✨ Features

- 🐳 **Docker-basiert** - keine systemweite Installation nötig
- 🌐 **Wildcard-Zertifikate** für `*.example.com`
- 🤖 **Vollautomatisch** - DNS-Records werden automatisch erstellt und gelöscht
- ⚡ **Schnell** - DNS-Propagierungs-Checks mit `dig`
- 👤 **Non-root** - Zertifikate gehören deinem User (keine sudo-Probleme)
- 🔄 **Auto-Renewal ready** - via Cron/Systemd

## 🚀 Quick Start

### 1. Setup (einmalig)

```bash
# Repository klonen
git clone <repo-url>
cd autodns

# Konfiguration
cp .env.example .env
nano .env  # Trage deine AutoDNS Zugangsdaten ein

# Docker Image bauen
docker compose build
```

### 2. AutoDNS konfigurieren

**Wichtig:** Der API-User braucht Zugriff auf DNS-Zonen!

👉 **[Siehe SETUP_PERMISSIONS.md](SETUP_PERMISSIONS.md)** für die detaillierte Anleitung

**Kurz:**
1. Erstelle einen API-User im AutoDNS Web-Interface
2. Konfiguriere ihn als **Clone-User** (hat automatisch Zugriff auf alle Zonen) **ODER**
3. Weise ihm die DNS-Zonen einzeln zu

### 3. Zertifikat erstellen

```bash
# Test mit Staging (empfohlen!)
./docker-certbot.sh example.com --staging

# Produktions-Zertifikat
./docker-certbot.sh example.com
```

**Fertig!** Dein Wildcard-Zertifikat liegt in:
```
./letsencrypt/live/example.com/
├── fullchain.pem    ← Für Webserver
└── privkey.pem      ← Private Key
```

## 📋 Konfiguration

### `.env` Datei

```bash
AUTODNS_USER=dein_api_user
AUTODNS_PASSWORD=dein_passwort
AUTODNS_CONTEXT=4          # 1 = Demo, 4 = Production
AUTODNS_API_URL=https://api.autodns.com/v1
```

### AutoDNS Web-Interface

Der API-User muss Zugriff auf DNS-Zonen haben:

- **Empfohlen:** User als **Clone-User** einrichten → automatischer Zugriff auf alle Zonen
- **Alternative:** DNS-Zonen einzeln dem User zuweisen

👉 **[Vollständige Anleitung in SETUP_PERMISSIONS.md](SETUP_PERMISSIONS.md)**

## 🌐 Webserver einbinden

### Nginx

```nginx
server {
    listen 443 ssl http2;
    server_name example.com *.example.com;

    ssl_certificate /pfad/zu/autodns/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /pfad/zu/autodns/letsencrypt/live/example.com/privkey.pem;

    # ... weitere Konfiguration
}
```

Dann: `sudo nginx -t && sudo systemctl reload nginx`

### Apache

```apache
<VirtualHost *:443>
    ServerName example.com
    ServerAlias *.example.com

    SSLEngine on
    SSLCertificateFile /pfad/zu/autodns/letsencrypt/live/example.com/cert.pem
    SSLCertificateKeyFile /pfad/zu/autodns/letsencrypt/live/example.com/privkey.pem
    SSLCertificateChainFile /pfad/zu/autodns/letsencrypt/live/example.com/chain.pem
</VirtualHost>
```

Dann: `sudo apachectl configtest && sudo systemctl reload apache2`

## 🔄 Automatische Erneuerung

### Mit Cron

```bash
# Crontab bearbeiten
crontab -e

# Täglich um 3 Uhr prüfen und erneuern
0 3 * * * cd /pfad/zu/autodns && ./docker-certbot.sh example.com >> /var/log/certbot-renewal.log 2>&1
```

### Mit Systemd Timer

```bash
# Service erstellen
sudo nano /etc/systemd/system/certbot-autodns@.service
```

```ini
[Unit]
Description=Renew Let's Encrypt certificate for %i via AutoDNS
After=docker.service

[Service]
Type=oneshot
WorkingDirectory=/pfad/zu/autodns
ExecStart=/pfad/zu/autodns/docker-certbot.sh %i
```

```bash
# Timer erstellen
sudo nano /etc/systemd/system/certbot-autodns@.timer
```

```ini
[Unit]
Description=Daily renewal check for %i

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
# Aktivieren für deine Domain
sudo systemctl enable --now certbot-autodns@example.com.timer
sudo systemctl status certbot-autodns@example.com.timer
```

## 🧪 API-Test-Scripts (Optional)

Im `examples/` Ordner findest du Scripts zum Testen der AutoDNS API:

```bash
# Python Virtual Environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# API-Verbindung testen
python examples/test_connection.py

# Verfügbare Domains/Zonen anzeigen
python examples/list_domains_zones.py

# Hello World: TXT-Record erstellen
python examples/example_hello_world.py example.com
```

## 📚 Dokumentation

- **[SETUP_PERMISSIONS.md](SETUP_PERMISSIONS.md)** - AutoDNS Web-Interface Anleitung ⭐
- **[DOCKER_CERTBOT_GUIDE.md](DOCKER_CERTBOT_GUIDE.md)** - Ausführliche Docker-Dokumentation
- **[CERTBOT_GUIDE.md](CERTBOT_GUIDE.md)** - Certbot-Optionen und Troubleshooting
- **[CLAUDE.md](CLAUDE.md)** - Technische Projektdokumentation

## ⚠️ Wichtige Hinweise

### 2FA wird NICHT unterstützt

Die AutoDNS JSON API unterstützt **kein 2FA**. Deaktiviere 2FA für API-only User.

### Rate Limits

- **AutoDNS API:** Max. 3 Requests/Sekunde
- **Let's Encrypt:** 5 identische Zertifikate/Woche
- **Tipp:** Nutze `--staging` für Tests!

### DNS-Propagierung dauert

Die Erstellung dauert **2-3 Minuten** wegen DNS-Propagierung:
1. TXT-Record erstellen (~10s)
2. **DNS-Propagierung** (~30-120s) ← längster Teil
3. Let's Encrypt Validierung (~30s)
4. Cleanup (~5s)

### Erster Versuch schlägt manchmal fehl

Wegen DNS-Caching bei Let's Encrypt kann der erste Versuch fehlschlagen.
→ **Lösung:** 30 Sekunden warten und nochmal probieren

## 🔧 Troubleshooting

### "Zone not found"

→ Der API-User hat keinen Zugriff auf die DNS-Zone
→ Siehe [SETUP_PERMISSIONS.md](SETUP_PERMISSIONS.md)

### "Incorrect TXT record" / "Some challenges have failed"

→ DNS-Caching bei Let's Encrypt
→ **Lösung:** 30 Sekunden warten und nochmal versuchen

### "Permission denied" bei Zertifikaten

**Symptom:** Docker kann nicht in `letsencrypt*` Verzeichnisse schreiben

**Ursache:** Die Verzeichnisse gehören root (passiert, wenn Docker die Verzeichnisse erstellt)

**Lösung:**
```bash
# Berechtigungen auf deinen User setzen
sudo chown -R $(id -u):$(id -g) letsencrypt letsencrypt-log letsencrypt-lib
```

**Vorbeugung:** Nutze das neueste `docker-certbot.sh` - es erstellt die Verzeichnisse vor Docker-Start mit korrekten Berechtigungen

### Zertifikat zu langsam

→ Normal! DNS-Propagierung dauert 30-120 Sekunden
→ Das ist eine DNS-Limitation, kein Bug

## 🏗️ Wie es funktioniert

1. **certbot** startet DNS-01 Challenge
2. **Auth Hook** (`certbot_auth_hook.py`) erstellt `_acme-challenge.example.com` TXT-Record via AutoDNS API
3. **Script wartet** bis der Record via `dig` sichtbar ist
4. **Let's Encrypt** validiert den Record von mehreren Standorten weltweit
5. **Cleanup Hook** (`certbot_cleanup_hook.py`) löscht den TXT-Record wieder
6. **Zertifikat** wird gespeichert in `./letsencrypt/live/example.com/`

## 🌍 Kompatibilität

Funktioniert mit:
- ✅ **AutoDNS** (InternetX)
- ✅ **Schlund Technologies** (gleiche API wie AutoDNS)
- ✅ Allen Providern, die die AutoDNS/InternetX JSON API nutzen

## 📄 Lizenz

Privates Projekt. Bei Verwendung bitte erwähnen.

## 🔗 Links

- [AutoDNS](https://en.autodns.com/)
- [AutoDNS API Dokumentation](https://help.internetx.com/display/APIXMLDE/)
- [Let's Encrypt](https://letsencrypt.org/)
- [Certbot](https://certbot.eff.org/)

## 🎉 Credits

Erstellt für einfache Wildcard-Zertifikate via AutoDNS DNS-01 Challenge.
