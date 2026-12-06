# code4future Stuttgart · Redstone-Design

Statische Website ohne Build, ohne JavaScript und ohne externe Schriftanfragen. Das Redstone-Raster und der Block sind SVGs. Das Würfellogo liegt als PNG vor. Die Pixel-Schrift Silkscreen ist lokal eingebunden; die Lizenz liegt bei.

## Aufbau
- `index.html`: Texte, Mitmachen-Link und sechs aufklappbare Lernmodule
- `assets/style.css`: Farben, Kachelraster, Typografie und Bildschirmgrößen
- `assets/*.svg`: zwei von ChatGPT erstellte SVG-Grafiken (Redstone-Raster und Block)
- `assets/silkscreen-*`: lokal eingebundene Schrift und Lizenz

## Veröffentlichung

Der Workflow [deploy-pages.yml](../.github/workflows/deploy-pages.yml) veröffentlicht die Dateien aus diesem Verzeichnis am Root der GitHub-Pages-Domain. Die bisherige Repository-Seite wird zusätzlich unter `/gh/` veröffentlicht und weiterhin mit Jekyll gebaut.

GitHub Pages muss im Repository unter **Settings → Pages → Build and deployment** auf **GitHub Actions** eingestellt sein.

### Jekyll-Konfiguration für `/gh/`

Die [_config.yml](../_config.yml) im Repository-Root konfiguriert ausschließlich den unter `/gh/` veröffentlichten Jekyll-Teil:

- `url` ist die öffentliche Domain.
- `baseurl` ist der Unterpfad `/gh`.

Jekyll verwendet diese Werte, damit Stylesheets, Bilder, SVG-Dateien und interne Links auf `/gh/...` statt auf den Domain-Root zeigen. Der Wert `baseurl` muss mit dem Zielverzeichnis des Deploy-Workflows übereinstimmen.

Das [_includes/head-custom.html](../_includes/head-custom.html)-Include übernimmt für `/gh/` das dunkle Kachelraster der Startseite. Das Raster wird aus `website/assets/board.svg` geladen, das der Workflow am Domain-Root bereitstellt.

## Website-Vorschau für Pull Requests

Der Workflow [website-preview.yml](../.github/workflows/website-preview.yml) erstellt für Pull Requests mit Änderungen unter `website/` einen Kommentar mit einem Link zur gerenderten Vorschau.

Der Workflow startet beim Öffnen, Wiederöffnen und Aktualisieren eines Pull Requests. Die Vorschau verweist auf den jeweiligen Commit des PR-Branches unter RawGitHack und zeigt damit die Website direkt aus diesem Stand an.

Bei Pull Requests aus Forks wird kein Kommentar erstellt, weil das vom Workflow bereitgestellte `GITHUB_TOKEN` dort nur lesenden Zugriff hat. Bei jedem neuen Commit ergänzt der Workflow einen neuen Kommentar; ältere Links bleiben auf den jeweils verlinkten Commit festgelegt.
