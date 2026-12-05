# Hinweise für KI-Agenten

Dieses Repository ist kein klassisches Build-Monorepo. Es bündelt Lehrmaterialien, Grafiken, Minecraft-Behaviour-Packs und eine statische Website ohne gemeinsames Paket- oder Buildsystem.

## Struktur

- `website/`: Hauptwebsite, die bei GitHub Pages unter dem Domain-Root von `https://code4future-stuttgart.de/` liegt. Sie ist reines HTML und CSS mit lokalen Assets und benötigt keinen Build-Schritt.
- `behaviour-packs/`: Minecraft-Education-/Bedrock-Behaviour-Packs. Jedes Pack enthält mindestens `manifest.json` und seine Skripte sowie eine lokale Dokumentation.
- `lessons/` und `abschlussprojekte/`: Lehr- und Projektmaterialien.
- `images/` und `infographics/`: wiederverwendbare Bilder und Infografiken.
- `.github/workflows/`: Vorschau und Veröffentlichung für GitHub Pages.
- Root-Inhalte: Projektübersicht und bisherige Repository-Seite. Der Deploy-Workflow rendert diese Inhalte mit Jekyll und veröffentlicht sie unter `/gh/`.

Lies die README-Datei des betroffenen Bereichs, bevor du dort Änderungen vornimmst.

## Veröffentlichung

Der Workflow `.github/workflows/deploy-pages.yml` hält folgende URL-Zuordnung fest:

- `website/` wird zum Inhalt von `/`.
- Der Jekyll-Build des Repository-Roots wird zum Inhalt von `/gh/`.
- `CNAME` bleibt im Repository-Root und enthält die Custom Domain.

Ändere dieses Layout nur zusammen mit Workflow und Dokumentation. GitHub Pages muss den Quelltyp **GitHub Actions** verwenden.

## Regeln

- Halte Änderungen klein und fachlich auf den betroffenen Bereich begrenzt.
- Es gibt keine zentrale Dependency-Installation und kein gemeinsames Testkommando. Installiere daher keine Pakete, sofern eine Änderung sie nicht ausdrücklich erfordert.
- Verwende bestehende Sprache, Dateiformate, Benennungen und relative Links; ändere keine unverwandten Inhalte.
- Die Website benötigt weiterhin weder JavaScript-Build noch externe Schrift- oder Bildanfragen. Neue Website-Assets lokal und unter `website/assets/` ablegen.
- Prüfe bei Website-Änderungen relative Pfade ausgehend von `website/index.html` sowie die Darstellung auf kleinen und großen Bildschirmen.
- Verwende für neue Minecraft-Behaviour-Packs neue UUIDs. UUIDs aus EduGuard dürfen nicht wiederverwendet werden.
- Aktualisiere bei Behaviour-Pack-Änderungen Manifest, Skripte, Versionsangaben und Dokumentation gemeinsam, falls die Änderung dies erfordert.
- Behandle Minecraft-API-Kompatibilität nicht als durch Syntaxtests bewiesen. Erforderliche Abnahmetests und ihren Status dokumentieren.
- Keine Server-Zugangsdaten, Weltdaten, Sitzungen oder andere sensiblen Serverdaten einchecken.
- Bestehende Dateien nicht nur wegen Formatierung umschreiben.

## Prüfungen

Mindestens die für die Änderung passende Prüfung ausführen:

```bash
git diff --check
```

Für ein Behaviour Pack im jeweiligen Pack-Ordner:

```bash
python3 -m json.tool manifest.json >/dev/null
node --check scripts/main.js
```

Zusätzliche JavaScript-Dateien einzeln mit `node --check` prüfen. Diese Prüfungen stellen keine Minecraft-API-Kompatibilität fest.

Für Website-Änderungen prüfen, dass `website/index.html` ohne Build auskommt, alle referenzierten lokalen Dateien vorhanden sind und der Seiten-Workflow die erwarteten Verzeichnisse `/` und `/gh/` erzeugt.
