# code4future Stuttgart · Redstone-Design

Statische Website ohne Build, ohne JavaScript und ohne externe Schriftanfragen. Das Redstone-Raster und der Block sind SVGs. Das Würfellogo liegt als PNG vor. Die Pixel-Schrift Silkscreen ist lokal eingebunden; die Lizenz liegt bei.

## Lokal öffnen
ZIP entpacken und `index.html` öffnen. Die Lernkarten funktionieren auch ohne Server. GitHub-Links benötigen Internet. „Teilnahme anfragen“ öffnet das lokale E-Mail-Programm; die Website verschickt selbst nichts.

## In das bestehende Repository übernehmen
1. Einen neuen Branch im Repository `rytina/code4future` erstellen.
2. `index.html` und `assets/` in die aktuell konfigurierte GitHub-Pages-Quelle kopieren (Repository-Wurzel oder `docs/`). Bei einem bestehenden `assets/`-Ordner zuerst auf gleichnamige Dateien prüfen. Vorhandene Inhalte, vorhandene Unterseiten und `CNAME` nicht entfernen.
3. Vor einem öffentlichen Start Kontaktadresse, Altersgrenze, Partnerschaftstext sowie die für euren Betreiber nötigen Impressums- und Datenschutzhinweise prüfen bzw. verlinken.
4. Über einen Pull Request übernehmen und nach dem GitHub-Pages-Build Startseite und bisherige Unterseiten prüfen.

## Aufbau
- `index.html`: Texte, Mitmachen-Link und sechs aufklappbare Lernmodule
- `assets/style.css`: Farben, Kachelraster, Typografie und Bildschirmgrößen
- `assets/*.svg`: zwei von ChatGPT erstellte SVG-Grafiken (Redstone-Raster und Block)
- `assets/silkscreen-*`: lokal eingebundene Schrift und Lizenz
