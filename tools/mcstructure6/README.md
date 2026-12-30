# Minecraft-Strukturen mit MakeCode nachbauen

## Warum gibt es diesen Konverter?

Bei code4future möchten wir Bauwerke der Kinder in weiteren Projekten wiederverwenden. Stell dir vor, deine Gruppe hat in einer lokalen Welt eine Burg gebaut. Für eine gemeinsame Schatzsuche wollt ihr die Burg auf euren gemeinsamen Minecraft Education Dedicated Server übertragen und alle anderen Bauwerke in der Serverwelt behalten.

Innerhalb derselben Welt kannst du Strukturen speichern und wieder laden. Wie aber kommt die Burg aus einer anderen Welt auf den Server? Für den direkten Import einzelner `.mcstructure`-Dateien haben wir bisher keine dokumentierte Anleitung für Minecraft Education Dedicated Server gefunden.

Deshalb haben wir den [Python-Konverter](mcstructure6.py) entwickelt. Du exportierst die Burg in bis zu sechs Teilen. Der Konverter erstellt daraus eine einzige Bauanleitung für MakeCode. Der Code Builder führt sie in der Serverwelt aus und baut die Burg an der gewählten Stelle nach.

Im Forumsbeitrag [Native .mcstructure file import for Minecraft Education Dedicated Servers](https://edusupport.minecraft.net/hc/en-us/community/posts/57106930639252-Native-mcstructure-file-import-for-Minecraft-Education-Dedicated-Servers) schlägt code4future eine gemeinsame Bibliothek für Bauwerke auf dem Server vor. Lehrkräfte und Serveradministratoren mit den nötigen Rechten sollen einzelne Dateien direkt importieren und die Bauwerke per Strukturblock oder `/structure load` platzieren können. So ließe sich etwa die Burg hinzufügen, ohne die ganze Serverwelt auszutauschen.

> **Arbeite mit einer Kopie der Ausgangswelt und sichere die Zielwelt vor dem Bau.** Auch Luft wird übertragen. Ein zu hoher Auswahlrahmen kann Gebäude über dem Bauplatz entfernen.

## 1. Das Bauwerk mit einem Strukturblock exportieren

### Den Bezugspunkt finden

Stell dir den Grundriss wie ein Blatt mit sechs Feldern vor. Die Spalten heißen **links, Mitte, rechts**, die Reihen **oben und unten**. „Oben“ meint hier die obere Reihe auf dem Plan. Alle Teile beginnen auf derselben Höhe.

| Reihe | Links | Mitte | Rechts |
| --- | --- | --- | --- |
| Oben | `burg_lo.mcstructure` | `burg_mo.mcstructure` | `burg_ro.mcstructure` |
| Unten | `burg_lu.mcstructure` | `burg_mu.mcstructure` | `burg_ru.mcstructure` |

**Der Referenzblock ist dein Messpunkt.** Dafür verwendest du den Strukturblock selbst. Er bleibt bei allen Exporten an derselben Stelle. Im Menü gibst du jeweils an, wie viele Blöcke von dort entfernt die Auswahl beginnen soll. Diesen Abstand nennt Minecraft **Versatz** oder **Offset**.

- **X** und **Z** beschreiben die beiden Richtungen auf dem Boden. Im Beispiel wächst X von der unteren zur oberen Reihe und Z von links nach rechts.
- **Y** ist die Höhe. Mit Y-Versatz `0` beginnt die Auswahl auf Höhe des Strukturblocks. Bei `-2` beginnt sie zwei Blöcke tiefer.
- **Größe** bestimmt, wie viele Blöcke der Rahmen in jeder Richtung umfasst. Ein Versatz von `1` und eine Größe von `10` erfassen die Blöcke 1 bis 10. Das nächste Feld beginnt bei 11.

### Den ersten Teil auswählen und speichern

1. Lege auf deinem Rechner neben `mcstructure6.py` einen Ordner namens `structures` an. Hier sammelst du die benötigten Dateien (ein bis sechs).
2. Öffne die **lokale Kopie** im Kreativmodus. Aktiviere Cheats und die Koordinatenanzeige in den Welteinstellungen. Öffne mit **T** den Chat und gib `/give @s structure_block` ein.
3. Suche die Ecke des Bauwerks mit den kleinsten X- und Z-Werten. Geh ein paar Schritte und beobachte, wie sich die angezeigten Zahlen ändern. Plane auch das Fundament der Burg ein.
4. Setze den Strukturblock **einen Block vor diese Ecke in Richtung kleinerer X-Werte**. Lass Y und Z gleich. Liegt die erste gewünschte Ecke bei `100, 64, 200`, setzt du den Strukturblock bei `99, 64, 200`. So bleibt er außerhalb der Auswahl.
5. Öffne ihn per Rechtsklick. Wähle **Speichern** (Save) und trage als Namen `burg_lu` ein. Stelle für das Beispiel die Größe auf **X = 10, Y = 6, Z = 10** und den Versatz auf **X = 1, Y = 0, Z = 0**.
6. Prüfe den sichtbaren Rahmen. Er soll die erste Ecke, den Boden und die volle Höhe dieses Teils einschließen. Passe die Werte an dein Bauwerk an, bevor du exportierst.
7. Klicke im Speichermodus auf **Exportieren** und speichere `burg_lu.mcstructure` im Ordner `structures`. Prüfe, ob die Datei dort liegt. Der Modus **3D-Export** erzeugt ein Modell im Format `.glb`, das der Konverter nicht lesen kann.

### Die benötigten übrigen Teile exportieren

Die Beispielburg hat eine Grundfläche von **20 Blöcken in X-Richtung und 30 Blöcken in Z-Richtung**. Vom Fundament bis zu den Zinnen ist sie **6 Blöcke hoch**. Für dein Bauwerk wählst du die passenden Maße.

Öffne nach jedem Export denselben Strukturblock. Ändere den Namen und den Versatz gemäß der nächsten Zeile, kontrolliere den Rahmen und exportiere erneut. Die Größe bleibt in diesem Beispiel immer `10, 6, 10`.

| Name | Versatz X | Versatz Y | Versatz Z |
| --- | ---: | ---: | ---: |
| `burg_lu` | 1 | 0 | 0 |
| `burg_mu` | 1 | 0 | 10 |
| `burg_ru` | 1 | 0 | 20 |
| `burg_lo` | 11 | 0 | 0 |
| `burg_mo` | 11 | 0 | 10 |
| `burg_ro` | 11 | 0 | 20 |

**Für andere Bauwerke** ersetzt du `burg` in allen Namen durch denselben Namen, etwa `mein_haus`. Die Kürzel `om`, `or` und `ur` sind ebenfalls zulässig anstelle von `mo`, `ro` und `ru`. Verwende jede benötigte Lage höchstens einmal. Es müssen nicht alle sechs Lagen exportiert werden.

Die Teile dürfen verschieden groß sein. Addiere für den nächsten Versatz die Größe des vorherigen Feldes in der jeweiligen Richtung. Der Konverter liest die gespeicherten Weltkoordinaten aus den Dateien. Lücken bleiben erhalten, Überschneidungen führen zum Abbruch.

### Beispiel: eine lange Brücke

Belegt die Brücke nur die untere Reihe, exportierst du lediglich `bridge_lu.mcstructure`, `bridge_mu.mcstructure` und `bridge_ru.mcstructure`. LO, MO und RO werden nicht benötigt. Der Konverter überspringt diese nicht vorhandenen Lagen; er sendet für sie keine Befehle zum Setzen oder Löschen von Blöcken. Die Positionen der vorhandenen Teile bleiben relativ zueinander erhalten.

**Wichtig für den späteren Bau** ist die erste ausgewählte Ecke von LU. Sie liegt im Burgbeispiel bei `100, 64, 200`. Genau diese Ecke verschiebst du mit `--start`. Der Strukturblock bei `99, 64, 200` bleibt in der Ausgangswelt. Fehlt LU, verwendet der Konverter die erste vorhandene Lage in der festen Reihenfolge LO, LU, MU, MO, RO, RU und meldet den gewählten Bezugspunkt.

[Weitere Informationen zum Strukturblock bei Microsoft Learn](https://learn.microsoft.com/en-us/minecraft/creator/documents/structures/introductiontostructureblocks)

## 2. TypeScript erzeugen

Du brauchst Python 3.10 oder neuer. Zusätzliche Pakete sind nicht nötig.

Öffne PowerShell im Ordner mit `mcstructure6.py`. Prüfe zuerst die Python-Version und starte dann den Konverter.

```powershell
python --version
python mcstructure6.py .\structures burg
```

Falls dein Python unter `py` oder `python3` erreichbar ist, ersetze `python` entsprechend. Nach erfolgreicher Prüfung findest du `burg-CodeBuilder.ts` im aktuellen Ordner. Der Konverter verändert die Originaldateien nicht. Er meldet, welche Lagen fehlen und übersprungen werden. Kontrolliere diese Liste, damit keine versehentlich fehlende Datei unbemerkt bleibt.

Für die Brücke aus drei Teilen genügt:

```powershell
python mcstructure6.py .\structures bridge
```

Das Ergebnis ist `bridge-CodeBuilder.ts`.

### An einer anderen Stelle bauen

Ohne weitere Angaben baut das Skript an den ursprünglichen Koordinaten. Mit dem folgenden Aufruf verschiebst du die linke untere Teilstruktur (LU) an die Position X = 100, Y = 30, Z = −40. Alle übrigen Teile bewegen sich um denselben Abstand mit.

```powershell
python mcstructure6.py .\structures burg --start 100 30 -40 -o burg-versetzt.ts
```

Der Bezugspunkt ist die gespeicherte Ecke von LU oder, wenn LU fehlt, die oben beschriebene erste vorhandene Lage. Sie kann unter der sichtbaren Bodenfläche liegen. Kontrolliere die Bauhöhe vor dem Start.

## 3. In Minecraft Education bauen

1. Öffne eine Kopie der Zielwelt mit den nötigen Baurechten. Sorge dafür, dass der gesamte Bauplatz geladen ist. Für große Projekte kannst du eine temporäre Ticking-Area verwenden. Das Skript richtet sie nicht selbst ein.
2. Drücke **C**, öffne MakeCode und erstelle ein neues Projekt. Wechsle zu **JavaScript**.
3. Öffne die erzeugte `.ts`-Datei in einem Texteditor. Kopiere den gesamten Inhalt in das JavaScript-Fenster und ersetze dort den Beispielcode.
4. Kontrolliere `startX`, `startY` und `startZ` am Anfang des Skripts. Drücke den grünen Startknopf.
5. Öffne mit **T** den Chat und gib einen der folgenden Befehle **ohne Schrägstrich** ein.

| Ziel | Chatbefehl |
| --- | --- |
| Alle vorhandenen Teile der Reihe nach bauen | `bauen_alle` |
| Einen vorhandenen Teil bauen oder wiederholen | `bauen_lo`, `bauen_lu`, `bauen_mu`, `bauen_mo`, `bauen_ro`, `bauen_ru` (nur für exportierte Lagen) |

Für einen ersten Test kannst du mit `bauen_lu` beginnen, sofern LU vorhanden ist. Wenn du danach `bauen_alle` eingibst, wird LU erneut gebaut. Bei der Brücke gibt es nur `bauen_lu`, `bauen_mu`, `bauen_ru` und `bauen_alle` (bei Barriereblöcken zusätzlich den Reparaturbefehl); der Gesamtfortschritt zählt drei Teile.

Im geöffneten Chat siehst du nach dem ersten und danach nach jeweils fünf Füllbefehlen den Fortschritt. Bei `burg_ru: 50/545 gesendet` wurden 50 von 545 Befehlen gesendet. Ein Befehl kann viele Blöcke verändern. **Warte auf „Fertig“**, bevor du die Blöcke prüfst. Kontrolliere anschließend die Übergänge zwischen den Teilen und besondere Blöcke. Entferne eine eigens eingerichtete Ticking-Area nach dem Test wieder.

## Wenn etwas nicht klappt

- **Keine passende Datei oder doppelte Lage** – Mindestens eine Datei mit gültiger Endung muss vorhanden sein. Verwende etwa `mo` oder `om` nur einmal für die obere Mitte. Eine beschädigte vorhandene Datei führt zum Abbruch, nicht zum Überspringen.
- **Überlappung** – Prüfe die exportierten Bereiche in der Ausgangswelt. Umbenennen verändert die gespeicherten Positionen nicht.
- **Ausgabedatei existiert** – Wähle mit `-o` einen neuen Namen. Mit `--force` überschreibst du die bestehende Ausgabedatei.
- **Belegte zweite Blockschicht** – Der Konverter stoppt, damit keine Daten unbemerkt verloren gehen. Mit `--nur-hauptschicht` lässt du diese Schicht bewusst weg. Dadurch kann etwa Wasser in einem Block fehlen.
- **Syntaxfehler „Unerwartetes =“ bei Mauern oder anderen Blockzuständen** - Code Builder kann die ältere Bedrock-Befehlssyntax erwarten, z.B. `minecraft:stone_brick_wall ["wall_post_bit":true]`. Der Konverter verwendet standardmäßig Doppelpunkte. Falls die Zielumgebung stattdessen die neuere Syntax mit Gleichheitszeichen verlangt, erzeuge die Datei mit `--block-state-separator equals` neu. Die Zustandswerte bleiben in beiden Fällen erhalten. Ein erfolgreich gesendeter Befehl ist noch keine Bestätigung der Platzierung.
- **Ein Block fehlt trotz Fertigmeldung** – Prüfe die Fehlermeldungen im Chat. Weitere Materialien werden über Textbefehle gesetzt. Je nach Blockzustand kann Code Builder diese ablehnen. Auch Wasserfluss und Schwerkraft können das Ergebnis verändern.

Tiere, andere Entities und Zusatzdaten wie Truheninhalte oder Schildtexte werden nicht übertragen.

## Tests und Grenzen

Der Konverter spielt die Füllbefehle vor dem Schreiben lokal nach und vergleicht jede Position mit den Eingabedaten. Die Prüfung umfasst weder die Spielphysik noch die Ausführung in Minecraft. Gespeicherte Luft überschreibt Blöcke innerhalb exportierter Bereiche. Für ausgelassene Bereiche werden keine direkten Schreibbefehle erzeugt; Wasserfluss, Schwerkraft und andere Spielphysik können angrenzende Bereiche trotzdem verändern.

Den automatisierten Test kannst du ohne Minecraft und ohne eigene Weltdateien aus diesem Ordner starten.

```powershell
python -m unittest -v
```


### Automatisierter Test der generierten Chatbefehle

Mit Node.js 24 zusätzlich zu Python führt `python -m unittest -v` die erzeugten TypeScript-Skripte in einem kleinen MakeCode-Weltmodell aus. Ohne eine geeignete Node.js-Version werden diese Modelltests ausdrücklich als übersprungen gemeldet. Die eigentliche Konvertierung benötigt weiterhin nur Python.

Das Modell füllt die Zielumgebung mit Kontrollblöcken und prüft jeden Schreibzugriff von `blocks.fill`, den Text-Füllbefehlen und `setblock`. Es prüft Einzelbau, Gesamtbau, Wiederholung, Barriere-Reparatur, explizite Luft gegenüber nicht exportierten Blöcken bzw. Struktur-Lücken sowie verschobene Koordinaten (auch ohne LU). Blockzustände in Textbefehlen werden im Modell mit der älteren Doppelpunkt-Grammatik geprüft; ein Gleichheitszeichen wird dabei abgelehnt. Minecraft-Physik, echte Hintergrundaufgaben und Serverantworten werden nicht simuliert.

### Spieltest auf einem Dedicated Server (noch offen)

Führe den folgenden Test ausschließlich in einer gesicherten, separaten Testwelt durch:

1. Exportiere drei kleine Teilbereiche einer Testbrücke als `bridge_lu.mcstructure`, `bridge_mu.mcstructure`, `bridge_ru.mcstructure`. Lass LO, MO und RO weg. Lege in den vorhandenen Teilen normale Blöcke, gespeicherte Luft und optional einzelne Barrieren an.
2. Erzeuge das Skript mit `python mcstructure6.py .\structures bridge --start 100 30 -40`. Wähle eine freie, geladene Zielstelle; falls du andere Zielkoordinaten brauchst, passe den Startpunkt an.
3. Setze vorher deutlich erkennbare Kontrollblöcke in den ausgelassenen Bereichen, in vorhandenen Teilen (auch an Stellen mit gespeicherter Luft) und außerhalb des Bauplatzes. Dokumentiere ihre Koordinaten. Vermeide bei diesem Kontrolltest fließendes Wasser und fallende Blöcke.
4. Lade den Code in MakeCode und führe zuerst `bauen_mu` aus. Warte auf die Fertigmeldung und prüfe: Nur MU enthält die erwarteten Änderungen; gespeicherte Luft ersetzt Kontrollblöcke innerhalb MU, LU/RU und die ausgelassenen Bereiche bleiben unverändert.
5. Führe `bauen_alle` aus. Nach der Fertigmeldung (3/3) und nach vollständiger Verarbeitung der Befehle im Spiel müssen LU, MU und RU am verschobenen Zielort liegen; alle Kontrollblöcke außerhalb dieser Bereiche bleiben unverändert. Kontrolliere die ursprünglichen Abstände. Falls Barrieren enthalten sind, teste den Reparaturbefehl nach gezielter Entfernung einzelner Barrieren in der Testwelt.
6. Wiederhole mit nur MO und RU und einem neuen `--start`. Prüfe, dass der Konverter MO als Bezugspunkt meldet und RU im ursprünglichen relativen Abstand baut.

7. Exportiere einen Abschnitt mit einer Steinziegelmauer (unterschiedliche Verbindungen und Pfosten). Baue ihn mit der Standardoption, kontrolliere die Chatmeldungen und die tatsächlichen Mauerblöcke. Der gemeldete Fehler mit `=` ist Anlass für diese Prüfung; die Annahme der Doppelpunkt-Grammatik im realen Code Builder muss noch bestätigt werden.

Erst nach diesen Prüfungen in Minecraft kann der reale Server-Spieltest als bestanden gelten.
