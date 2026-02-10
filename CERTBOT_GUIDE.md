# Certbot Wildcard Zertifikate mit AutoDNS

Dieses Guide erklärt, wie du Let's Encrypt Wildcard-Zertifikate mit der autodns API erstellen kannst.

## 🎯 Was ist ein Wildcard-Zertifikat?

Ein Wildcard-Zertifikat gilt für eine Domain **und alle Subdomains**:

```
Zertifikat für: *.example.com
Gültig für:
  ✅ example.com
  ✅ www.example.com
  ✅ api.example.com
  ✅ blog.example.com
  ✅ jede-subdomain.example.com
```

## 📋 Voraussetzungen

1. **certbot installiert**:
   ```bash
   sudo apt install certbot      # Debian/Ubuntu
   sudo snap install certbot --classic  # Alternative
   ```

2. **autodns API konfiguriert** (bereits erledigt ✅):
   - `.env` mit Zugangsdaten
   - Python Virtual Environment mit Dependencies

3. **DNS-Zone Zugriff** auf die Domain (bereits erledigt ✅)

## 🚀 Schnellstart

### Test mit Staging (empfohlen für ersten Versuch)

```bash
# Erstmal im Test-Modus (keine Rate Limits)
sudo ./certbot_wildcard.sh example.com --staging
```

### Produktions-Zertifikat erstellen

```bash
# Echtes Zertifikat erstellen
sudo ./certbot_wildcard.sh example.com
```

Das Script führt automatisch aus:
1. ✅ DNS-01 Challenge mit autodns API
2. ✅ TXT-Record `_acme-challenge.example.com` erstellen
3. ✅ Warten auf DNS-Propagierung
4. ✅ Let's Encrypt validiert den Record
5. ✅ Zertifikat wird erstellt
6. ✅ TXT-Record wird wieder gelöscht

## 📄 Zertifikat-Speicherort

Nach erfolgreicher Erstellung:

```
/etc/letsencrypt/live/example.com/
├── fullchain.pem    # Vollständige Zertifikatskette (für Webserver)
├── privkey.pem      # Private Key (geheim halten!)
├── cert.pem         # Nur das Zertifikat
└── chain.pem        # Intermediate-Zertifikate
```

## 🔧 Webserver-Konfiguration

### Nginx

```nginx
server {
    listen 443 ssl http2;
    server_name example.com *.example.com;

    ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;

    # ... weitere Konfiguration
}
```

### Apache

```apache
<VirtualHost *:443>
    ServerName example.com
    ServerAlias *.example.com

    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/example.com/cert.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/example.com/privkey.pem
    SSLCertificateChainFile /etc/letsencrypt/live/example.com/chain.pem

    # ... weitere Konfiguration
</VirtualHost>
```

Nach der Konfiguration:
```bash
# Nginx
sudo nginx -t && sudo systemctl reload nginx

# Apache
sudo apachectl configtest && sudo systemctl reload apache2
```

## 🔄 Automatische Erneuerung

Certbot richtet automatisch einen systemd-Timer oder Cron-Job ein:

```bash
# Status prüfen
sudo systemctl status certbot.timer

# Manuelle Erneuerung testen (Dry-Run)
sudo certbot renew --dry-run

# Manuelle Erneuerung erzwingen
sudo certbot renew --force-renewal
```

Die Hooks (`certbot_auth_hook.py` und `certbot_cleanup_hook.py`) werden bei der Erneuerung automatisch wiederverwendet!

## 🔍 Troubleshooting

### Problem: "certbot: command not found"

**Lösung**: Installiere certbot
```bash
sudo apt install certbot
# oder
sudo snap install certbot --classic
```

### Problem: "Failed to fetch zone"

**Ursache**: API-Benutzer hat keinen Zugriff auf die Domain

**Lösung**:
```bash
# Prüfe Zugriff
python list_domains_zones.py

# Stelle sicher, dass die Domain aufgelistet wird
```

### Problem: "DNS propagation timeout"

**Ursache**: DNS-Propagierung dauert länger als erwartet

**Lösung**:
- Script wartet standardmäßig 120 Sekunden
- Bei langsamen DNS-Servern kannst du die Wartezeit in `certbot_auth_hook.py` erhöhen:
  ```python
  wait_for_dns_propagation(full_domain, validation, max_wait=180)  # 3 Minuten
  ```

### Problem: Rate Limiting (autodns API)

**Ursache**: Mehr als 3 Requests/Sekunde

**Lösung**: Die Scripts haben bereits Delays eingebaut. Bei Problemen warte 1-2 Minuten und versuche es erneut.

### Problem: Let's Encrypt Rate Limiting

**Ursache**: Zu viele Zertifikats-Anfragen

**Limits**:
- 5 identische Zertifikate pro Woche
- 50 Zertifikate pro registrierter Domain pro Woche

**Lösung**: Verwende `--staging` für Tests!

## 📊 Manuelle Ausführung (für Debugging)

Falls du die Hooks manuell testen willst:

```bash
# Auth Hook testen
CERTBOT_DOMAIN="example.com" \
CERTBOT_VALIDATION="test-validation-string" \
CERTBOT_TOKEN="test-token" \
./certbot_auth_hook.py

# Cleanup Hook testen
CERTBOT_DOMAIN="example.com" \
./certbot_cleanup_hook.py
```

## 🔒 Sicherheit

- ⚠️ **Private Keys** niemals teilen oder committen
- ⚠️ **Root-Rechte** erforderlich (certbot schreibt nach /etc/letsencrypt)
- ✅ `.env` Datei ist in `.gitignore` und wird nicht committet
- ✅ Hooks laufen mit aktiviertem venv und geladenen `.env` Credentials

## 📚 Weitere Optionen

### Nur Haupt-Domain (kein Wildcard)

```bash
certbot certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook ./certbot_auth_hook.py \
    --manual-cleanup-hook ./certbot_cleanup_hook.py \
    -d example.com \
    --agree-tos
```

### Mehrere Domains in einem Zertifikat

```bash
certbot certonly \
    --manual \
    --preferred-challenges dns \
    --manual-auth-hook ./certbot_auth_hook.py \
    --manual-cleanup-hook ./certbot_cleanup_hook.py \
    -d example.com \
    -d www.example.com \
    -d api.example.com \
    --agree-tos
```

### E-Mail für Ablauf-Benachrichtigungen

```bash
sudo ./certbot_wildcard.sh example.com --email your@email.com
```

## ✅ Checkliste

- [ ] certbot installiert (`which certbot`)
- [ ] Python venv aktiviert (`source venv/bin/activate`)
- [ ] autodns API getestet (`python list_domains_zones.py`)
- [ ] Hooks sind ausführbar (`ls -l certbot_*.py`)
- [ ] Test mit `--staging` erfolgreich
- [ ] Produktions-Zertifikat erstellt
- [ ] Webserver konfiguriert
- [ ] HTTPS funktioniert
- [ ] Auto-Renewal getestet (`sudo certbot renew --dry-run`)

## 🎉 Fertig!

Dein Wildcard-Zertifikat ist jetzt einsatzbereit und erneuert sich automatisch alle 60 Tage!

---

**Hinweis**: Let's Encrypt Zertifikate sind **90 Tage** gültig. Certbot erneuert sie automatisch nach **60 Tagen**.
