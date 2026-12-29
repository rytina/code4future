# Sechs Minecraft-Strukturen mit MakeCode nachbauen

Mit [mcstructure6.py](mcstructure6.py) kannst du ein großes Bauwerk in eine andere Minecraft-Education-Welt übertragen. Python liest sechs `.mcstructure`-Dateien und erzeugt eine einzige TypeScript-Datei. In der Zielwelt baut der Code Builder daraus das ganze Bauwerk oder einzelne Abschnitte. Du brauchst kein Verhaltenspaket.

> **Sichere die Zielwelt vor dem ersten Bau.** Der Code überschreibt vorhandene Blöcke. Auch mitgespeicherte Luft kann Gebäude über dem Bauplatz entfernen. Beim See reicht der gespeicherte Bereich bis Y = 277.

## 1. Dateien vorbereiten

Du brauchst Python 3.10 oder neuer. Zusätzliche Pakete sind nicht nötig. Für das Beispiel legst du neben `mcstructure6.py` einen Ordner namens `structures` an. Kopiere die sechs zusammengehörigen Exporte dort hinein.

| Abschnitt | Oben | Unten |
| --- | --- | --- |
| Links | `see_lo.mcstructure` | `see_lu.mcstructure` |
| Mitte | `see_mo.mcstructure` | `see_mu.mcstructure` |
| Rechts | `see_ro.mcstructure` | `see_ru.mcstructure` |

Ersetze `see` bei allen sechs Dateien durch denselben Namen, zum Beispiel `mein_haus`. Die Kürzel `om`, `or` und `ur` funktionieren ebenfalls anstelle von `mo`, `ro` und `ru`.

Die Positionen stammen aus den in den Dateien gespeicherten Weltkoordinaten. Exportiere die Teile deshalb an ihren ursprünglichen Positionen und ohne Überschneidungen. Die Teile dürfen unterschiedlich groß sein. Lücken zwischen ihnen bleiben erhalten.

## 2. TypeScript erzeugen

Öffne PowerShell im Ordner mit `mcstructure6.py`. Prüfe zuerst die Python-Version und starte dann den Konverter.

```powershell
python --version
python mcstructure6.py .\structures see
```

Falls dein Python unter `py` oder `python3` erreichbar ist, ersetze `python` entsprechend. Nach erfolgreicher Prüfung findest du `see-CodeBuilder.ts` im aktuellen Ordner. Der Konverter verändert die Originaldateien nicht.

### An einer anderen Stelle bauen

Ohne weitere Angaben baut das Skript an den ursprünglichen Koordinaten. Mit dem folgenden Aufruf verschiebst du die linke untere Teilstruktur (LU) an die Position X = 100, Y = 30, Z = −40. Alle übrigen Teile bewegen sich um denselben Abstand mit.

```powershell
python mcstructure6.py .\structures mein_haus --start 100 30 -40 -o haus.ts
```

Der Bezugspunkt ist die gespeicherte Ecke von LU. Sie kann unter der sichtbaren Bodenfläche liegen. Kontrolliere die Bauhöhe vor dem Start.

## 3. In Minecraft Education bauen

1. Öffne eine Kopie der Zielwelt mit den nötigen Baurechten. Sorge dafür, dass der gesamte Bauplatz geladen ist. Für große Projekte kannst du eine temporäre Ticking-Area verwenden. Das Skript richtet sie nicht selbst ein.
2. Drücke **C**, öffne MakeCode und erstelle ein neues Projekt. Wechsle zu **JavaScript**.
3. Öffne die erzeugte `.ts`-Datei in einem Texteditor. Kopiere den gesamten Inhalt in das JavaScript-Fenster und ersetze dort den Beispielcode.
4. Kontrolliere `startX`, `startY` und `startZ` am Anfang des Skripts. Drücke den grünen Startknopf.
5. Öffne mit **T** den Chat und gib einen der folgenden Befehle **ohne Schrägstrich** ein.

| Ziel | Chatbefehl |
| --- | --- |
| Alle sechs Teile der Reihe nach bauen | `bauen_alle` |
| Einen Teil bauen oder wiederholen | `bauen_lo`, `bauen_lu`, `bauen_mu`, `bauen_mo`, `bauen_ro`, `bauen_ru` |

Für einen ersten Test kannst du mit `bauen_lu` beginnen. Wenn du danach `bauen_alle` eingibst, wird LU erneut gebaut.

Im geöffneten Chat siehst du nach dem ersten und danach nach jeweils fünf Füllbefehlen den Fortschritt. Bei `see_ru: 50/545 gesendet` wurden 50 von 545 Befehlen gesendet. Ein Befehl kann viele Blöcke verändern. **Warte auf „Fertig“**, bevor du die Blöcke prüfst. Kontrolliere anschließend die Übergänge zwischen den Teilen und besondere Blöcke. Entferne eine eigens eingerichtete Ticking-Area nach dem Test wieder.

## Wenn etwas nicht klappt

- **Fehlende oder doppelte Lage** – Prüfe die sechs Endungen. Verwende etwa `mo` oder `om` nur einmal für die obere Mitte.
- **Überlappung** – Prüfe die exportierten Bereiche in der Ausgangswelt. Umbenennen verändert die gespeicherten Positionen nicht.
- **Ausgabedatei existiert** – Wähle mit `-o` einen neuen Namen. Mit `--force` überschreibst du die bestehende Ausgabedatei.
- **Belegte zweite Blockschicht** – Der Konverter stoppt, damit keine Daten unbemerkt verloren gehen. Mit `--nur-hauptschicht` lässt du diese Schicht bewusst weg. Dadurch kann etwa Wasser in einem Block fehlen.
- **Ein Block fehlt trotz Fertigmeldung** – Prüfe die Fehlermeldungen im Chat. Weitere Materialien werden über Textbefehle gesetzt. Je nach Blockzustand kann Code Builder diese ablehnen. Auch Wasserfluss und Schwerkraft können das Ergebnis verändern.

Tiere, andere Entities und Zusatzdaten wie Truheninhalte oder Schildtexte werden nicht übertragen.

## Tests und Grenzen

Der Konverter spielt die Füllbefehle vor dem Schreiben lokal nach und vergleicht jede Position mit den Eingabedaten. Die Prüfung umfasst weder die Spielphysik noch die Ausführung in Minecraft.

Den automatisierten Test kannst du ohne Minecraft und ohne eigene Weltdateien aus diesem Ordner starten.

```powershell
python -m unittest -v
```

Beim See stimmte die Ausgabe für 4.575.552 Positionen und 3.242 Befehle bytegenau mit der getesteten Vorlage überein. In Minecraft Education wurden die sechs Abschnitte einzeln bzw. in Teilläufen gebaut und Wasser, Gras, Barriere, Seerosenblatt und Truhe stichprobenartig geprüft. Der erneute Test mit Fünferschritten umfasste RU. Ein durchgehender Lauf mit `bauen_alle` und dieser Version steht noch aus.

Wenn du die sechs Originalexporte und die Referenzdatei lokal hast, kannst du den Vergleich wiederholen. Die Weltdateien sind nicht im Repository enthalten.

```powershell
python mcstructure6.py .\structures see -o vergleich.ts --vergleich .\See-CodeBuilder.ts
```
