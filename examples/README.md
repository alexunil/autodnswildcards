# AutoDNS API Examples

Diese Scripts demonstrieren die direkte Nutzung der AutoDNS API (ohne certbot).

## Setup

```bash
# Virtual Environment erstellen (im Hauptverzeichnis)
cd ..
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Scripts

### `test_connection.py`

Testet die API-Verbindung zu AutoDNS.

```bash
python examples/test_connection.py
```

**Output:**
```
✓ Connection successful!
```

---

### `list_domains_zones.py`

Zeigt alle verfügbaren Domains und DNS-Zonen an.

```bash
python examples/list_domains_zones.py
```

**Output:**
```
Domains in your account:
  1. example.com (Status: ACTIVE)

DNS Zones in your account:
  1. example.com (5 records)
```

---

### `example_hello_world.py`

Erstellt einen TXT-Record in einer DNS-Zone.

```bash
python examples/example_hello_world.py example.com
```

**Was es macht:**
1. Lädt die aktuelle DNS-Zone
2. Fügt einen TXT-Record `_hello-world.example.com` hinzu
3. Aktualisiert die Zone
4. Verifiziert die Änderung

**Output:**
```
🎉 SUCCESS!
```

**Prüfen:**
```bash
dig _hello-world.example.com TXT +short
```

---

### `example_add_txt_record.py`

Ähnlich wie `example_hello_world.py`, aber mit mehr Details und Interaktion.

```bash
python examples/example_add_txt_record.py
```

## Direkter API-Zugriff

```python
from autodns_api import AutoDNSAPI

# Client initialisieren
api = AutoDNSAPI()

# DNS-Zonen auflisten
zones = api.zone_list()
print(zones)

# Zone abrufen
zone = api.zone_info('example.com')
print(zone)

# Records hinzufügen
records = zone['data'][0]['resourceRecords']
records.append({
    'name': 'test',
    'type': 'TXT',
    'value': 'Hello World',
    'ttl': 3600
})

# Zone aktualisieren
api.zone_update('example.com', {
    'origin': 'example.com',
    'resourceRecords': records
})
```

## Wichtig

Diese Scripts sind **nur für Tests und Experimente**.

Für Produktions-Zertifikate nutze das Haupt-Script:
```bash
./docker-certbot.sh example.com
```
