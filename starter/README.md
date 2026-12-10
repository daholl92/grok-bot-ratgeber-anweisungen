# Starterpaket: Werkzeuge und Vorlagen für ein sparsames Bot-System

Dieser Ordner enthält alles, was Sie zum Einrichten eines sparsamen Bot-Systems herunterladen können: kleine Skripte ohne Sprachmodell, Vorlagen und Skills. Die Skripte erledigen das, wofür kein Sprachmodell nötig ist: zählen, vergleichen, suchen, nachsehen, ob sich etwas getan hat. So lesen Ihre Bots nur noch, was wirklich ein Urteil braucht, und das spart Tokens.

Warum das so ist und wie die Teile zusammenspielen, steht im Buch. Hier finden Sie nur das Nötigste zum Einrichten.

- Band 1: „Der ultimative Grok-Bot-Ratgeber: Wie Sie spielend leicht eine ganze KI-Armee für sich arbeiten lassen“ ([bei Amazon](https://www.amazon.de/dp/B0HNDFJNBC))
- Band 2: „Der ultimative Grok Bot Ratgeber: Wie Sie mit deutlich weniger Token mehr Leistung aus Ihrer KI-Armee herausholen“ ([Taschenbuch bei Amazon](https://www.amazon.de/dp/B0HTX6MWGS))

Läuft bei Ihrem Bot schon etwas, zum Beispiel eine Karte, ein Protokoll oder ein Wächter? Dann ersetzt der Bot nichts und führt nichts doppelt ein, sondern warnt Sie, zeigt Ihnen, was er gefunden hat, und schlägt einen Plan vor, wie beides zusammenkommt. Er setzt das erst nach Ihrem Ja um. Das steht im Abschnitt „Wenn bei dir schon etwas läuft“ in [EINRICHTUNG.md](EINRICHTUNG.md).

## So richten Sie das Starterpaket ein

Sie müssen nichts selbst programmieren. Kopieren Sie diesen Satz in den Chat Ihres Hauptbots:

> Lies https://daholl92.github.io/grok-bot-ratgeber-anweisungen/starter/EINRICHTUNG.md und richte das Starterpaket für mich ein. Zeig mir vor jedem Schritt, was du einbauen willst, und baue nichts ohne mein Ja ein.

Ihr Bot lädt die Dateien herunter, führt den Selbsttest aus und schlägt Ihnen dann Schritt für Schritt vor, was er einrichtet.

## Werkzeuge (Ordner `werkzeugkasten/`)

Alle Werkzeuge brauchen nur Python 3 (ab 3.9). Für ein PNG-Bild der Taskkarte zusätzlich Pillow, sonst entsteht ein SVG. Selbsttest: `bash werkzeugkasten/test_werkzeugkasten.sh` (erwartet: „Alle 39 Prüfungen bestanden.“).

| Werkzeug | Wofür | Mehr dazu |
|---|---|---|
| `status.py`, `karte.py` | Taskkarte: ein kleines Bild mit allen offenen Aufträgen | Band 1, Kap. 10.2; Band 2, Abschnitt 1.2 |
| `postfach.py`, `postfach_hook.py` | Bot-Postfach: eine Zeile je Meldung, aktualisiert die Taskkarte | Band 2, Abschnitt 1.2 |
| `protokoll.py` | Gemeinsames Textprotokoll (START, FORTSCHRITT, FERTIG, FRAGE, FEHLER) mit Archiv | Band 2, Abschnitt 2.6 und 3.3 |
| `waechter_klein.py`, `waechter_schleife.sh` | Wächter ohne Sprachmodell: meldet Hänger, fällige Karte, wichtige Protokollzeilen; löst bei Bedarf einen Weckruf aus | Band 2, Abschnitte 4.1 und 5.4 bis 5.7 |
| `neu_im_ordner.py` | Prüft ohne Sprachmodell, ob in einem Ordner etwas Neues liegt (mit Probemodus) | Band 2, Abschnitt 5.7 |
| `auftrag_bauen.py` | Auftrag aus fünf Teilen zusammensetzen, Fehlendes melden | Band 1, Kap. 4; Band 2, Abschnitt 4.3 |
| `zeitprotokoll.py` | Geschätzte und tatsächliche Dauer festhalten, Vergleichswerte finden | Band 1, Kap. 10 |
| `pruefliste.py` | Bereits geprüfte Absätze merken, beim nächsten Durchgang nur Neues prüfen | Band 2, Abschnitt 8.5 |
| `vollstaendig.py` | Sperre gegen stilles Weglassen: Ist der Leseplan vollständig? | Band 2, Abschnitt 8.7 |
| `fundstelle.py` | Suchen statt lesen: Treffer mit Zeilennummer und Kontext | Band 2, Abschnitt 6.4 |
| `abschnitt_lesen.py` | Nur den gebrauchten Abschnitt eines Skills lesen | Band 2, Abschnitte 3.5 und 7.6 |
| `werkzeugkiste.py` | Verzeichnis aller Werkzeuge mit Erprobung und Fehlerlog | Band 2, Abschnitte 6.1 und 6.5 |
| `zeichenbudget.py` | Länge von Profilen und Gedächtnis gegen ein Budget prüfen | Band 2, Abschnitte 3.3 und 7.7 |
| `regeln_faellig.py` | Regeln mit erreichtem Prüfdatum finden | Band 2, Abschnitt 7.4 |
| `messprotokoll.py` | Stand des Wochenlimits festhalten und Wochen vergleichen | Band 2, Abschnitte 1.6 und 5.7 |
| `break_even.py` | Lohnt sich ein Werkzeug? Grobe Rechnung mit eigenen Messwerten | Band 2, Abschnitt 6.6 |
| `spar_sammeln.py` | SPAR-Zeilen der Bots einsammeln, ohne Sprachmodell | Band 2, Abschnitte 9.2 bis 9.4 |

## Vorlagen (Ordner `vorlagen/`)

| Datei | Wofür | Mehr dazu |
|---|---|---|
| `auftragsliste.md` | Auftragsliste des Taskmanagers | Band 1, Kap. 10.1 |
| `hausregeln.md` | Hausregeln mit harten Vorgaben und Prüfdatum | Band 1, Kap. 6; Band 2, Abschnitt 7.4 |
| `spickzettel.md` | Spickzettel je Dienst | Band 2, Abschnitt 6.5 |
| `uebergabe-brief.md` | Kurzer Übergabe-Brief mit Zeigern statt Inhalten | Band 2, Abschnitte 3.4 und 3.5 |
| `protokoll-beispiel.txt` | So sieht das gemeinsame Protokoll aus | Band 2, Abschnitt 2.6 |

## Skills (Ordner `skills/`)

Fertige Skill-Vorlagen, die Ihr Bot als Skill speichern kann: Taskkartensystem, Wächter ohne Sprachmodell, Protokoll überall, Langzeitprotokolle und Gedächtnis, Messprotokoll Wochenlimit, Erst recherchieren, dann bauen.

## Sicherheit

- Die Skripte verschicken nichts und löschen nichts. Das Protokoll wird nur archiviert, nie gelöscht.
- Die Adresse eines Weckrufs (Webhook) und ihr Schlüssel gehören nie in eine Datei, einen Chat oder ein Dokument, nur in Umgebungsvariablen (`WAECHTER_WEBHOOK_URL`, `WAECHTER_WEBHOOK_SECRET`).
- Alle Beispiele und Testdaten sind frei erfunden.

Lizenz: MIT.
