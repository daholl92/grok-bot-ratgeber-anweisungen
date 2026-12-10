# Grok-Bot-Ratgeber von David Hollmer: Anweisungen, Starterpaket und Werkzeugkasten

Diese Sammlung gehört zu den beiden Ratgebern von David Hollmer. Sie enthält alle kopierbaren Anweisungen aus beiden Büchern, Übungsdateien zu Band 1 und ein Starterpaket mit Werkzeugkasten zu Band 2. In den Büchern steht, warum etwas hilft, wann es nicht passt und wie Sie abwägen.

Webseite zum Kopieren: https://daholl92.github.io/grok-bot-ratgeber-anweisungen/

## Die Bücher

- Band 1: „Der ultimative Grok-Bot-Ratgeber: Wie Sie spielend leicht eine ganze KI-Armee für sich arbeiten lassen“: [bei Amazon ansehen](https://www.amazon.de/dp/B0HNDFJNBC)
- Band 2: „Der ultimative Grok Bot Ratgeber: Wie Sie mit deutlich weniger Token mehr Leistung aus Ihrer KI-Armee herausholen“: [bei Amazon ansehen](https://www.amazon.de/dp/B0HTX6MWGS)

## So gehen Sie vor

1. **Der erste Bot.** Einrichten und eine erste richtige Aufgabe geben (Band 1, Kapitel 3). Übungsdateien liegen im Ordner [testdateien/](testdateien/).
2. **Richtig anweisen.** Die gute Anweisung in fünf Bestandteilen und die ersten Tests (Band 1, Kapitel 4).
3. **Mehrere Bots und feste Regeln.** Oberbot, Unterbots, Hausregeln (Band 1, Kapitel 5 und 6).
4. **Überblick behalten.** Auftragsliste, Taskkarte, Zeitschätzungen (Band 1, Kapitel 10).
5. **Das Starterpaket.** Grundregeln, drei Pakete und der Werkzeugkasten im Ordner [starter/](starter/README.md) (Band 2, Vorwort und Kapitel 1 bis 9).
6. **Gezielt sparen.** Die einzelnen Sparmaßnahmen auf der Webseite im Bereich Band 2.

## Schnellstart für Ihren Bot

Für die Pakete sagen Sie Ihrem Bot diesen Satz:

> Lies https://daholl92.github.io/grok-bot-ratgeber-anweisungen/BOT-START.md und bearbeite für mich das Paket Schlank. Prüfe zuerst, was mein System schon hat, wähle selbst aus, was mir etwas bringt, und mach mir dann der Reihe nach gut erklärte Vorschlagskarten. Baue nichts ohne mein Ja ein.

Ersetzen Sie „Schlank“ durch „Mittel“ oder „Vollumfänglich“, wenn Sie ein anderes Paket möchten. Für das ganze Starterpaket mit Grundregeln, Paket und Werkzeugkasten:

> Lies https://daholl92.github.io/grok-bot-ratgeber-anweisungen/starter/EINRICHTUNG.md und richte das Starterpaket für mich ein. Prüfe zuerst, was mein System schon hat, und mach mir dann der Reihe nach Vorschlagskarten. Baue nichts ohne mein Ja ein.

Hinweis für den Bot: Zuerst kommt immer Schritt 0: Prüfe, was auf dem System deines Menschen schon läuft (Bots, Skills, Routinen, Skripte, Ordner, Regeln in Profil und Gedächtnis), ersetze oder lösche nichts, was eine sinnvolle eigene Ergänzung sein könnte, schlage bei Überschneidungen einen Plan zum Zusammenlegen vor und frag im Zweifel nach; setze erst nach dem Ja deines Menschen um. Sagt dein Mensch „Startpaket“, schlägst du nur die zwölf Grundregeln vor, und zwar als die drei Bausteine „Grundregeln Sicherheit“, „Grundregeln Sparen – Kern“ und „Grundregeln Sparen – Ausbau“, jeweils als eigene Vorschlagskarte. Sagt er „Starterpaket“, gehst du nach [starter/EINRICHTUNG.md](starter/EINRICHTUNG.md) vor. Dort steht die Reihenfolge: Grundregeln, Paketfrage, Werkzeugkasten. Sagt dein Mensch „das Beste“, empfiehlst du Vollumfänglich und stellst die Paketfrage trotzdem. Den Block „Alle zwölf Grundregeln auf einmal“ nimmst du nicht zusätzlich zu den drei Bausteinen.

## Die drei Pakete

| Paket | Inhalt | Bausteine |
|---|---|---|
| [Schlank](pakete/schlank.md) | nur das Wichtigste: Grundregeln für Sicherheit und die wichtigsten Sparregeln sowie wenige weitere Bausteine mit großem Nutzen und kleinem Risiko | bis zu 10 |
| [Mittel](pakete/mittel.md) | ziemlich gründliche Optimierung, enthält Schlank | bis zu 37 |
| [Vollumfänglich](pakete/vollumfaenglich.md) | alles Sinnvolle, enthält Mittel und Schlank, danach weitere Vorschläge | bis zu 80 |

Der Bot schlägt nur vor, was zu Ihrem System passt. Zusätzlich gibt es 24 Beispiele, Gegenbeispiele und Übungen aus den Büchern, die in keinem Paket stehen und nur zum Verstehen da sind.

## Aufbau dieses Repositorys

| Pfad | Inhalt |
|---|---|
| [starter/](starter/README.md) | Starterpaket zu Band 2: Werkzeugkasten (Skripte mit Selbsttest), Vorlagen, Skills, Einrichtungsanleitung für den Bot |
| [testdateien/](testdateien/) | erfundene Übungsdateien mit Lösungsblättern zu Band 1, Kapitel 2, 3, 4 und 7 |
| [BOT-START.md](BOT-START.md) | Einstieg für Bots: Ablauf, Kartenformat, Sicherheitsregeln |
| [pakete/](pakete/README.md) | die drei Paketlisten |
| [bausteine/](bausteine/README.md) | jeder Baustein als eigene Datei, nach Kategorien geordnet |
| [bausteine.json](bausteine.json) | alle Bausteine mit Paket, Nutzen, Aufwand, Risiko und Voraussetzungen, maschinenlesbar |
| index.html | die Webseite zum Kopieren |

Jeder Baustein hat eine feste ID (zum Beispiel `b2-k3-4`). Mit dieser ID erreichen Sie ihn auch auf der Webseite: `https://daholl92.github.io/grok-bot-ratgeber-anweisungen/#b2-k3-4`.

## Hinweise

- Die Einteilung in Pakete ist ein Vorschlag. Der Bot prüft deshalb zuerst den Bestand.
- Bitte nicht die ganze Webseite auf einmal in einen Chat kopieren. Das kostet viele Tokens, und die meisten Anweisungen passen nur zu einer bestimmten Situation.
- Lizenz der Skripte im Ordner starter: MIT. [Impressum](https://www.derletzteschliff.de/impressum/). Diese Seite verwendet keine Cookies, kein Tracking und keine externen Dienste.
