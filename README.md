# David Hollmer – Grok-Bot-Ratgeber: Anweisungen und Optimierungspakete

Von David Hollmer. Diese Sammlung gehört zu den beiden Büchern „Der ultimative Grok-Bot-Ratgeber“ (Band 1) und „Der ultimative Grok-Bot-Ratgeber, Band 2“ (Tokens sparen). Sie enthält alle kopierbaren Anweisungen aus beiden Büchern und drei Optimierungspakete, mit denen Ihr Grok Bot sich selbst heraussucht, was Ihnen nützt.

Webseite zum Kopieren: https://daholl92.github.io/grok-bot-ratgeber-anweisungen/

## Die Bücher

- Band 1: „Der ultimative Grok-Bot-Ratgeber – Wie Sie spielend leicht eine ganze KI-Armee für sich arbeiten lassen“: [bei Amazon ansehen](https://www.amazon.de/dp/B0HNDFJNBC)
- Band 2: „Der ultimative Grok-Bot-Ratgeber, Band 2 – Wie Sie mit deutlich weniger Tokens mehr Leistung aus Ihrer KI-Armee herausholen“: erscheint in Kürze, der Link folgt hier, sobald das Buch veröffentlicht ist.
<!-- Platzhalter Band 2: Amazon-Link hier einsetzen, sobald das Buch veröffentlicht ist, zum Beispiel: [bei Amazon ansehen](https://www.amazon.de/dp/…) -->

## Schnellstart: Ihr Bot macht die Auswahl

Sagen Sie Ihrem Bot einen dieser Sätze:

> Lies https://daholl92.github.io/grok-bot-ratgeber-anweisungen/BOT-START.md und bearbeite für mich das Paket Schlank. Prüfe zuerst, was mein System schon hat, wähle selbst aus, was mir etwas bringt, und mach mir dann der Reihe nach gut erklärte Vorschlagskarten. Baue nichts ohne mein Ja ein.

Wenn Ihr Bot Webseiten suchen kann, genügt auch dieser Satz, ganz ohne Adresse:

> Suche auf GitHub nach dem Repository „grok-bot-ratgeber-anweisungen“ von David Hollmer (Benutzer daholl92, Grok-Bot-Ratgeber), lies dort die Datei BOT-START.md und integriere bei uns das Paket Schlank. Prüfe zuerst, was mein System schon hat, mach mir der Reihe nach gut erklärte Vorschlagskarten und baue nichts ohne mein Ja ein.

Ersetzen Sie „Schlank“ durch „Mittel“ oder „Vollumfänglich“, wenn Sie ein anderes Paket möchten. Der Bot prüft zuerst sein eigenes System, wählt aus, was ihm davon etwas bringt, und macht Ihnen der Reihe nach gut erklärte Vorschlagskarten mit „Ja“, „Nein“ oder „Später“. Ohne Ihre Zustimmung baut er nichts ein.

## Die drei Pakete

| Paket | Inhalt | Bausteine |
|---|---|---|
| [Schlank](pakete/schlank.md) | nur das Wichtigste: Grundregeln für Sicherheit und die wichtigsten Sparregeln sowie wenige weitere Bausteine mit großem Nutzen und kleinem Risiko | bis zu 10 |
| [Mittel](pakete/mittel.md) | ziemlich gründliche Optimierung, enthält Schlank | bis zu 36 |
| [Vollumfänglich](pakete/vollumfaenglich.md) | alles Sinnvolle, enthält Mittel und Schlank, danach weitere Vorschläge | bis zu 79 |

Der Bot schlägt nur vor, was zu Ihrem System passt. Zusätzlich gibt es 26 Beispiele, Gegenbeispiele und Übungen aus den Büchern, die in keinem Paket stehen und nur zum Verstehen da sind.

## Trotzdem das Buch lesen

Auch mit einem Paket lohnt es sich, jeweils das Buch zu lesen. Das Paket nimmt Ihnen die Arbeit ab, das Verstehen aber nicht: Die Bücher erklären, warum eine Regel hilft, wo sie nicht passt und wie Sie Aufwand und Nutzen abwägen.

So treffen Sie bei jeder Vorschlagskarte eine bessere Entscheidung, jetzt und später, wenn sich Ihr System ändert und neue Fragen zu Sparsamkeit, Effizienz und Qualität auftauchen. Wer nur „Ja“ sagt, ohne zu wissen wozu, kann seine Optimierung später kaum pflegen. Jede Karte nennt deshalb die Stelle im Buch, an der Sie die Hintergründe finden.

## Aufbau dieses Repositorys

| Pfad | Inhalt |
|---|---|
| [BOT-START.md](BOT-START.md) | Einstieg für Bots: Ablauf, Kartenformat, Sicherheitsregeln |
| [pakete/](pakete/README.md) | die drei Paketlisten |
| [bausteine/](bausteine/README.md) | jeder Baustein als eigene Datei, nach Kategorien geordnet |
| [bausteine.json](bausteine.json) | alle Bausteine mit Paket, Nutzen, Aufwand, Risiko und Voraussetzungen, maschinenlesbar |
| index.html | die Webseite zum Kopieren mit allen Anweisungen aus Band 1 und Band 2 |

Jeder Baustein hat eine feste ID (zum Beispiel `b2-k3-4`). Mit dieser ID erreichen Sie ihn auch auf der Webseite: `https://daholl92.github.io/grok-bot-ratgeber-anweisungen/#b2-k3-4`.

## Hinweise

- Die Einteilung in Pakete ist ein Vorschlag. Sie ist nicht vollständig auf jedes System zugeschnitten, deshalb prüft der Bot zuerst den Bestand.
- Bitte nicht die ganze Webseite auf einmal in einen Chat kopieren. Das kostet viele Tokens, und die meisten Anweisungen passen nur zu einer bestimmten Situation.
- Verlag: Der letzte Schliff, [Impressum](https://www.derletzteschliff.de/impressum/). Diese Seite verwendet keine Cookies, kein Tracking und keine externen Dienste.
