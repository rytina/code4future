# code4future Stuttgart · Redstone-Design

Statische Website ohne Build und ohne externe Schriftanfragen. Das Redstone-Raster und der Block sind SVGs. Das Würfellogo liegt als PNG vor. Die Pixel-Schrift Silkscreen ist lokal eingebunden; die Lizenz liegt bei.

## Aufbau
- `index.html`: Texte, Mitmachen-Link und sechs aufklappbare Lernmodule
- `assets/style.css`: Farben, Kachelraster, Typografie und Bildschirmgrößen
- `assets/workshop-*.webp`: optimierte, anonymisierte Originalfotos aus der Programmierwerkstatt
- `assets/languages.js`: Übersetzungen und Sprachwechsel für die Startseite
- `assets/*.svg`: zwei von ChatGPT erstellte SVG-Grafiken (Redstone-Raster und Block)
- `assets/silkscreen-*`: lokal eingebundene Schrift und Lizenz

Deutsch ist die Standardsprache. Die weiteren Sprachversionen sind über `?lang=ar`, `?lang=en`, `?lang=fr`, `?lang=pt`, `?lang=es` und `?lang=tr` direkt verlinkbar. Der Sprachwechsel benötigt JavaScript; ohne JavaScript wird die deutsche Seite angezeigt. Ratgeber und Datenschutz bleiben deutschsprachig.

Die Versionsparameter bei `assets/style.css` und `assets/languages.js` in der `index.html` verhindern, dass nach einem Deploy neues HTML mit zwischengespeicherten alten Assets kombiniert wird. Bei Änderungen an diesen Dateien muss der Parameter jeweils erhöht werden.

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

Der Workflow [website-preview.yml](../.github/workflows/website-preview.yml) baut für Pull Requests die Website und den Jekyll-Bereich zusammen wie beim Produktions-Deploy: `website/` liegt am Root, der Jekyll-Build unter `/gh/`. Änderungen an Website-Dateien, Markdown-Seiten und den Jekyll-Includes, der Konfiguration sowie den lokalen Inhalten starten den Build.

Das fertige Artefakt wird als Cloudflare-Pages-Preview für den Pull Request veröffentlicht. Nach jedem neuen Commit aktualisiert der Workflow einen Kommentar mit den vollständigen URLs zur Startseite und zum Beispielartikel unter `/gh/`. Vorschauen sind öffentlich, sofern der Pages-Zugriff nicht in Cloudflare eingeschränkt wird.

Für die Einrichtung einmalig ein Cloudflare-Pages-Projekt für Direct Upload anlegen und im GitHub-Repository konfigurieren:

- Repository-Secret `CLOUDFLARE_ACCOUNT_ID` mit der Cloudflare-Account-ID
- Repository-Secret `CLOUDFLARE_API_TOKEN` mit einem Token, das nur **Account → Cloudflare Pages → Edit** benötigt
- Repository-Variable `CLOUDFLARE_PAGES_PROJECT` mit dem Projektnamen

Pull Requests aus Forks werden nicht nach Cloudflare deployt, damit keine Secrets an externe Beiträge weitergegeben werden.
