# code4future

![code4future infographic](infographics/code4future.svg)

**code4future** ist ein Bildungsprojekt für Kinder und Jugendliche aus nicht technikaffinen oder bildungsnahen Haushalten – darunter auch geflüchtete Kinder, wie im Artikel [Programmierangebote für geflüchtete Kinder und Jugendliche](https://code4future-stuttgart.de/gh/Programmierangebote%20fuer%20Kinder%20und%20Jugendliche.html) beschrieben.

Das Projekt möchte allen jungen Menschen – unabhängig von ihrer sozialen Herkunft – den Zugang zur Informatik erleichtern. Statt sie mit abstrakter Theorie zu überfordern, nutzt code4future spielerische Zugänge, sprechende Metaphern und vertraute Lernumgebungen wie Minecraft, um das Programmieren verständlich und motivierend zu gestalten. Ziel ist es, Kinder zu befähigen, digitale Kompetenzen selbstbewusst zu entwickeln und aktiv an der digitalen Gesellschaft teilzunehmen – als kreative Gestalter*innen ihrer Zukunft.

## Hinweis zu KI-generierten Beiträgen

Teile dieses Repositorys, insbesondere Texte und Quellcode, können mit Unterstützung von KI-Werkzeugen erstellt oder überarbeitet worden sein. KI-generierte Beiträge werden wie andere Änderungen fachlich, technisch und rechtlich geprüft; sie dürfen nicht ungeprüft für Lernangebote, produktive Systeme oder Sicherheitsfunktionen übernommen werden. Weitere Vorgaben für KI-Agenten stehen in [AGENTS.md](AGENTS.md).

## Inspiriert von

- [Code for Future](https://codeforfuture.eu)
- [Hacker School](https://hacker-school.de)
- [Adventures in Minecraft](https://adventuresinminecraft.github.io)
- [Minecraft Education](https://education.minecraft.net)
- [Code.org](https://code.org)

## Medium-Artikel synchronisieren

Die Markdown-Datei [`Programmierangebote fuer Kinder und Jugendliche.md`](Programmierangebote%20fuer%20Kinder%20und%20Jugendliche.md) auf GitHub `main` ist die führende Fassung. Änderungen daran starten den Workflow **Prepare Medium article sync**; er prüft Links und stellt ein Medium-Übernahmepaket als Actions-Artefakt bereit. Der Workflow erstellt oder veröffentlicht keinen Medium-Artikel und benötigt keine Medium-Zugangsdaten.

Übertrage das geprüfte Paket manuell in den bestehenden [Medium-Artikel](https://medium.com/@rytina/programmierangebote-f%C3%BCr-gefl%C3%BCchtete-kinder-und-jugendliche-in-stuttgart-db80e16d9d3d). Erst nach Sichtprüfung trägst du den im Paket genannten Artikel-Commit in [`medium-sync/last-synced-commit.txt`](medium-sync/last-synced-commit.txt) ein und übernimmst diese Statusänderung auf `main`. Das Paket zeigt den letzten bestätigten Stand sowie den noch ausstehenden Diff; bei Bedarf lässt es sich über **workflow_dispatch** erneut erzeugen.

---

## Phasen des Lehrplans

Die folgende Übersicht zeigt, wie der Jahreslehrplan von code4future strukturiert ist und welche Verbindung er zwischen spielerischem Lernen, praktischer Anwendung und den curricularen Zielen herstellt. Sie verdeutlicht zugleich, wie sich das Konzept an den didaktischen Prinzipien orientiert, die Kinder Schritt für Schritt vom spielerischen Einstieg bis zu komplexeren Projekten führen.

| Phase | Wochen | Inhalt und Schwerpunkte im code4future-Konzept |
|---|---:|---|
| **Phase 1** | 1–10 | **EduBlocks.org, MakeCode & Minecraft:**<br>• Einstieg in Programmierlogik mit EduBlocks.org & MakeCode<br>• Minecraft-Thema für Motivation (Figuren, Ressourcen sammeln)<br>• Erste Tippübungen |
| **Phase 2** | 11–20 | **Code.org Minecraft-Kurse, Python & CodeCombat:**<br>• Vertiefung der Logik mit Code.org Minecraft-Puzzles<br>• Einstieg in Python (Variablen, Schleifen, Bedingungen)<br>• CodeCombat für algorithmisches Denken<br>• Tippübungen für Sonderzeichen |
| **Phase 3** | 21–30 | **Hardware (micro:bit, Arduino/Raspberry Pi), Retro-Computing & Assembler:**<br>• micro:bit als Einstieg in physisches Computing<br>• Arduino/Raspberry Pi für erweiterte Sensorik/Ausgaben<br>• Retro-Computing (C64, BASIC) & optional Assembler<br>• Minecraft-Analogie mit Redstone-Schaltungen |
| **Phase 4** | 31–35 | **Daten & Gesellschaft:**<br>• Grundlagen zu Datenanalyse und Datenschutz<br>• Minecraft-Datenprojekte (z. B. Analyse von Ressourcen und Redstone-Netzwerken)<br>• Diskussion gesellschaftlicher Aspekte wie Datensicherheit<br>• Einführung in Datenvisualisierung |
| **Phase 5** | 36–40 | **Cloud Computing mit Minecraft-Fokus:**<br>• Minecraft CloudCraft & Microsoft Learning Challenge Cloud Games<br>• AWS Cloud Quest & Escape Room für Cloud-Dienste (Server, Skalierung)<br>• Eigenen Minecraft-Server in der Cloud hosten |
| **Abschluss** | 41–45 | **Großes Minecraft-Projekt & Reflexion:**<br>• Eigenes, frei gewähltes Projekt mit Minecraft-Bezug (z. B. Modding, Hardware-Interface, Retro-Game, Cloud-Anwendung)<br>• Präsentation und Feedbackrunde |

---

## Behaviour Packs für Minecraft Education

Im neuen Bereich [**Behaviour Packs**](behaviour-packs/) dokumentieren wir, wie eigene Minecraft-Education-Verhaltenspakete mit JavaScript erstellt, installiert und getestet werden. Das erste Beispiel ist [**EduGuard**](behaviour-packs/EduGuard/): ein Schulserver-Schutzpaket mit Gegenstandssperren und Explosionsschutz (Version 1.0.0; Abnahmetest unter Education 26.32 noch ausstehend).

---

## Fazit

**code4future** bietet einen klar strukturierten, phasenbasierten Plan, der – ähnlich wie [CSD von Code.org](https://studio.code.org/de/courses/csd-2026) – darauf abzielt, zentrale digitale Kompetenzen zu fördern, dabei jedoch konsequent *Minecraft* einsetzt, um Motivation und Lernerlebnis zu steigern.

Im Mittelpunkt steht die Förderung von **Programmier-, Medien- und Zukunftskompetenzen** durch spielerisches Lernen mit EduBlocks.org, MakeCode, Python und Hardware-Experimenten. Dabei werden Themen wie **Chancengleichheit, digitale Teilhabe und interkulturelles Lernen** praktisch erlebbar gemacht.

Ziel ist es, einen Lehrplan zur Verfügung zu stellen, der sowohl motiviert als auch umfassend auf die digitale Zukunft vorbereitet – mit *Minecraft* als Brücke zwischen spielerischer Motivation und nachhaltigem Lernen.

[Datenschutzhinweise zur Website](https://code4future-stuttgart.de/datenschutz.html)
