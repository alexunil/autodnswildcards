# AutoDNS API-Benutzer Berechtigungen einrichten

Dieses Dokument erklärt, wie du dem API-Benutzer `my_api_user` Zugriff auf deine Domains gibst.

## 🎯 Ziel

Der API-Benutzer soll auf die Domain `example.com` (und ggf. andere Domains) zugreifen können, um DNS-Zonen zu verwalten.

## 📋 Schritt-für-Schritt Anleitung

### Option 1: Clone-Benutzer erstellen (Empfohlen) ✅

Clone-Benutzer haben **automatisch Zugriff auf alle Objekte des Parent-Benutzers**, ohne dass Domains einzeln zugewiesen werden müssen.

#### Schritte:

1. **Login**: Melde dich bei autodns.com an (mit deinem Haupt-Account)

2. **Navigation**: Gehe zu:
   ```
   Administration → Benutzerverwaltung → Benutzer
   ```

3. **Benutzer bearbeiten**: Finde den Benutzer `my_api_user`

4. **Substatus ändern**: Ändere den Substatus auf **"clone"**
   - Ein Clone-Benutzer arbeitet mit dem Objektbestand seines übergeordneten Benutzers
   - Alle Domains, Zonen, Kontakte des Parent-Users sind automatisch verfügbar
   - Neue Objekte gehören dem Parent-User

5. **Speichern**: Änderungen speichern

6. **Testen**: Führe aus:
   ```bash
   python list_domains_zones.py
   ```
   → Du solltest jetzt deine Domains sehen!

### Option 2: Berechtigungen direkt zuweisen

Falls du keinen Clone-Benutzer erstellen möchtest:

#### Variante A: Globale Berechtigungen

1. **Navigation**: Gehe zu:
   ```
   Administration → Benutzerverwaltung → Rechte
   ```

2. **Benutzer auswählen**: Wähle `my_api_user`

3. **Berechtigungen setzen**:
   - ✅ DNS-Verwaltung aktivieren
   - ✅ Domain-Verwaltung aktivieren
   - ✅ Zonen-Verwaltung aktivieren

4. **Zugriffsbereiche**: Setze "Zugriff auf alle Domains" oder ähnlich

5. **Speichern**

#### Variante B: Einzelne Domain zuweisen

1. **Navigation**: Gehe zu:
   ```
   Domains → Meine Domains
   ```

2. **Domain auswählen**: Finde `example.com`

3. **Domain-Einstellungen**: Klicke auf Einstellungen/Details

4. **Benutzer zuweisen**:
   - Suche nach einer Option wie "Zugewiesene Benutzer" oder "Berechtigungen"
   - Füge `my_api_user` hinzu

5. **DNS-Verwaltung erlauben**: Aktiviere die Berechtigung für DNS/Zonen-Verwaltung

6. **Speichern**

## 🔍 Überprüfung

Nach der Einrichtung:

```bash
# Virtual Environment aktivieren
source venv/bin/activate

# Verfügbare Domains prüfen
python list_domains_zones.py
```

Erwartetes Ergebnis:
```
✓ Found 1+ domain(s)
  1. example.com (Status: ...)

✓ Found 1+ DNS zone(s)
  1. example.com (... records)
```

## 🚀 Hello World ausführen

Wenn Domains sichtbar sind:

```bash
python example_hello_world.py example.com
```

Dies wird einen TXT-Record hinzufügen:
- Name: `_hello-world.example.com`
- Wert: `"Hello from AutoDNS API!"`
- TTL: 3600s (1 Stunde)

## 📚 Benutzer-Status Übersicht

| Status | Substatus | Beschreibung |
|--------|-----------|--------------|
| Master | - | Superuser, volle Kontrolle |
| Admin | +, *, normal | Verwaltung von Sub-Usern |
| Normal | +, *, normal | Standard-Benutzer |
| - | **clone** | **Arbeitet mit Parent-Objekten** ✅ |

**Empfehlung**: Verwende `my_api_user` als **Clone-Benutzer** deines Haupt-Accounts.

## ❓ Troubleshooting

### Problem: "No domains found"

**Ursache**: API-Benutzer hat keinen Zugriff

**Lösung**:
1. Prüfe, ob `my_api_user` als Clone-Benutzer eingerichtet ist
2. Oder prüfe die Berechtigungen unter "Administration → Benutzerverwaltung → Rechte"

### Problem: "404 Not Found" bei Zone-Zugriff

**Ursache**:
- Domain existiert nicht im Account
- Keine DNS-Zone für die Domain konfiguriert

**Lösung**:
1. Prüfe in `list_domains_zones.py`, ob die Domain aufgeführt ist
2. Falls nur Domain aber keine Zone: DNS-Zone muss erst erstellt werden

### Problem: Rate Limiting (429 Error)

**Ursache**: Mehr als 3 Requests/Sekunde

**Lösung**: Warte 1-2 Sekunden zwischen API-Calls

## 🔗 Weiterführende Links

- [Benutzerstatus Dokumentation](https://help.internetx.com/display/APIXMLDE/Benutzerstatus)
- [AutoDNS Changelog - User Management](https://de.autodns.com/changelog/changelog-detail/externe-domains-in-mailproxy-backupmx-access-control-listen-fuer-die-preisverwaltung-und-mehr/)
- [AutoDNS Pro Features](https://en.autodns.com/autodns-pro/)

## ✅ Checkliste

- [ ] Bei autodns.com eingeloggt
- [ ] API-Benutzer `my_api_user` gefunden
- [ ] Substatus auf "clone" gesetzt ODER Berechtigungen zugewiesen
- [ ] Änderungen gespeichert
- [ ] `list_domains_zones.py` ausgeführt
- [ ] Domains werden angezeigt
- [ ] `example_hello_world.py` erfolgreich ausgeführt
- [ ] TXT-Record mit `dig` verifiziert

---

**Nächster Schritt**: Sobald die Berechtigungen eingerichtet sind, kannst du mit dem Hello World Script loslegen! 🎉
