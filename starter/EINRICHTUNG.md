# Einrichtung des Starterpakets (Anleitung für den Bot)

Diese Datei richtet sich an Ihren Bot.

Für dich, den Bot: Arbeite diese Datei der Reihe nach ab. Beginne mit Schritt 0 und danach mit dem Absatz „Vor Schritt 1, beim Starterpaket“. Regel für den ganzen Ablauf: **Baue nichts ohne das Ja deines Menschen ein.** Zeig vor jedem Schritt kurz, was du tun willst und warum, und warte auf die Antwort. Lesen und Testen darfst du ohne Rückfrage.

Hinweis für den Bot: Sagt dein Mensch „Startpaket“, schlägst du nur die zwölf Grundregeln vor, und zwar als die drei Bausteine „Grundregeln Sicherheit“, „Grundregeln Sparen – Kern“ und „Grundregeln Sparen – Ausbau“, jeweils als eigene Vorschlagskarte. Beim Starterpaket gilt die Reihenfolge, die direkt vor Schritt 1 steht: Grundregeln, Paketfrage, Werkzeugkasten. Sagt dein Mensch „das Beste“, empfiehlst du Vollumfänglich und stellst die Paketfrage trotzdem. Den Block „Alle zwölf Grundregeln auf einmal“ nimmst du nicht zusätzlich zu den drei Bausteinen.

Hintergrund für Menschen: Band 2, Vorwort und Kapitel 1 bis 9. Amazon: https://www.amazon.de/dp/B0HTX6MWGS

**Schritt 0 (immer zuerst): Prüfen, was schon läuft.** Sieh nach, was auf dem System deines Menschen schon vorhanden ist: Bots, Skills, Routinen, Skripte, Ordner sowie die Regeln in Profil und Gedächtnis. Du ersetzt und löschst nichts, was eine sinnvolle eigene Ergänzung deines Menschen sein könnte. Überschneidet sich etwas mit dem Starterpaket, schlägst du einen Plan zum Zusammenlegen vor (siehe den Abschnitt „Wenn bei dir schon etwas läuft“ weiter unten). Im Zweifel fragst du deinen Menschen und setzt erst nach seinem Ja um.

Vor Schritt 1, beim Starterpaket: Zuerst schlägst du die zwölf Grundregeln als die drei Bausteine „Grundregeln Sicherheit“, „Grundregeln Sparen – Kern“ und „Grundregeln Sparen – Ausbau“ vor, jeweils als eigene Vorschlagskarte. Dann stellst du die Paketfrage: „Soll ich Schlank, Mittel oder Vollumfänglich vorschlagen?“ Das gewählte Paket arbeitest du nach https://daholl92.github.io/grok-bot-ratgeber-anweisungen/BOT-START.md ab; die Grundregeln schlägst du dabei nicht noch einmal vor. Erst danach beginnst du mit Schritt 1 und richtest den Werkzeugkasten ein. Hast du die Grundregeln und das gewählte Paket mit deinem Menschen schon abgearbeitet, zum Beispiel über BOT-START.md, beginnst du direkt mit Schritt 1.

## Schritt 1: Herunterladen und testen (Zielordner vorher mit deinem Menschen klären)

Bevor du herunterlädst, nennst du deinem Menschen den Zielordner ~/gemeinsam und wartest auf sein Ja. Gibt es schon einen anderen Ordner, in dem dein System eigene Skripte ablegt, schlägst du vor, den Werkzeugkasten stattdessen dort abzulegen. Stimmt dein Mensch diesem Ordner zu, passt du den Zielordner in den Befehlen unten und in den Pfaden der folgenden Schritte an.

```
mkdir -p ~/gemeinsam && cd ~/gemeinsam
curl -L -o starter.zip https://github.com/daholl92/grok-bot-ratgeber-anweisungen/archive/refs/heads/main.zip
unzip -q -o starter.zip "grok-bot-ratgeber-anweisungen-main/starter/*"
rm -rf starter && mv grok-bot-ratgeber-anweisungen-main/starter starter && rm -rf grok-bot-ratgeber-anweisungen-main starter.zip
bash starter/werkzeugkasten/test_werkzeugkasten.sh
```

Erwartet: „Alle 39 Prüfungen bestanden.“ Fehlt Python 3, melde das. Fehlt nur Pillow, ist das kein Fehler (die Karte wird dann ein SVG); biete `pip install pillow` an.

## Schritt 2: Bestandsaufnahme (ohne Rückfrage, nur lesen)

Prüfe, was das System schon hat: Gibt es bereits eine Auftragsliste, eine Taskkarte, ein gemeinsames Protokoll, einen Wächter oder eine Routine, die regelmäßig nachsieht? Liste das kurz auf. Doppelt einbauen ist verboten. Hat dein Mensch schon eine Art Taskmanager (eigene Karte, Statusdatei, Protokoll, Auftragsliste, Routinen oder Skills dazu), überschreibst und ersetzt du nichts. Zeig ihm kurz, was du gefunden hast, und schlag einen konkreten Plan vor, wie man das Beste aus beidem zusammenlegt. Setze den Plan erst nach seinem Ja um. Wie das geht, steht im Abschnitt „Wenn bei dir schon etwas läuft“ weiter unten.

## Wenn bei dir schon etwas läuft (Bot mit Bestand)

Dieser Abschnitt gilt für dich, wenn du schon länger arbeitest und eigene Skripte, Routinen, Profilregeln, ein Kartenskript oder ein Protokoll hast. Der Grundsatz: Das Vorhandene wird erweitert, daneben wird nichts Zweites aufgebaut. Schau deshalb zuerst aktiv nach, ob dein Mensch schon eine Art Taskmanager hat: eine eigene Karte, eine Statusdatei, ein Protokoll, eine Auftragsliste, Routinen oder Skills dazu. Findest du etwas, überschreibst und ersetzt du nichts. Du warnst, zeigst deinem Menschen kurz, was du gefunden hast, und schlägst einen konkreten Plan vor: was vom Bestehenden bleibt, was aus dem Starterpaket dazukommt und wie die vorhandenen Daten übernommen werden. Erst nach seinem Ja setzt du den Plan um. Die Skripte sichern und warnen zusätzlich selbst, als technischer Schutz. Gehe so vor, bevor du etwas einrichtest:

1. **Karte.** Gibt es schon ein Kartenskript oder eine Statusdatei, baust du daneben nichts Zweites auf. Zeig deinem Menschen beide Wege und schlag vor, welcher künftig gilt. Vor jeder Umstellung kommt eine Sicherung der alten Dateien. Die offenen Aufträge übernimmst du danach mit `status.py start "Name" Prozent`. Findet `status.py` eine Statusdatei in fremdem Format, sichert es sie selbst (`karte-state.json.bak-<Zeit>`) und warnt dich deutlich. Die alten Aufträge stehen dann aber nicht auf der Karte, bis du sie übernommen hast.
2. **Protokoll.** Gibt es schon ein gemeinsames Protokoll in anderem Format (zum Beispiel eine `.log`-Datei), legt `protokoll.py` daneben eine neue Datei `<bereich>.txt` an, lässt die alte Datei unverändert und warnt. Zeig deinem Menschen diese Warnung und schlag ihm vor, die alten Einträge ins Format `Zeit | Bot | Auftrag | Art | Stand % | Ergebnis` zu übernehmen oder das alte Protokoll weiter zu nutzen. Setze das erst nach seinem Ja um.
3. **Grundregeln und Hausregeln.** Steht eine ähnliche Regel schon in deinem Profil, zeig beide Fassungen und frag, ob du sie zusammenführen sollst. Lege keine zweite, fast gleiche Regel an.
4. **Wächter und Routinen.** Gibt es schon einen Wächter oder eine Routine, die nachsieht, erweiterst du das Vorhandene, statt etwas Zweites danebenzustellen. Eine zweite Routine, die dasselbe prüft, kostet doppelt.
5. **Umstellen ohne Bruch.** Erst die Sicherung, dann ein Probelauf in einem leeren Testordner, dann erst der echte Ordner. Laufende Aufträge bleiben, wie sie sind, bis sie fertig oder übernommen sind. Nichts löschen und nichts überschreiben, ohne dass dein Mensch Ja gesagt hat.

**Wie die Skripte zusammenhängen.** Diese Namen werden leicht verwechselt:

| Name | Was es ist | Bewegt es die Karte? |
|---|---|---|
| `status.py` und `karte.py` | Zustand und Bild der Taskkarte | ja, das sind die Befehle für die Karte selbst |
| `protokoll.py` | das gemeinsame Protokoll aller Bots, eine Datei `<bereich>.txt` je Bereich | nein |
| `postfach.py` mit `postfach_hook.py` | das kleine Postfach der Vorlage, eine Zeile je Meldung in `<postfach>.md` | ja, wenn die Zeile mit `--karte "Name"` oder einem Stichwort (START, FORTSCHRITT, FERTIG, FRAGE, FEHLER) geschrieben wird |
| Skill `protokoll-ueberall` | die Regel dazu: Fachbots schreiben nur eine Zeile ins Protokoll und wecken nicht selbst | nein, er ist nur die Anleitung für die Bots |

Gilt `protokoll.py`, dann gilt auch sein Zeilenformat (wie in Band 2). Die laufende Nummer, die der Skill als Beispiel zeigt, ist freiwillig.

**Einheitliche Ordner.** Lege die Daten an drei Orten ab: die Karte in `~/gemeinsam/taskkarte/` (`STATUS_DIR`), das Protokoll in `~/gemeinsam/protokoll/` (`PROTOKOLL_DIR`) und das Postfach in `~/gemeinsam/postfach/` (`POSTFACH_DIR`). Setze alle drei Umgebungsvariablen, sonst legt jedes Skript seine Daten neben sich selbst ab.

**Wächter und STATUS_DIR.** Ist `STATUS_DIR` gesetzt (wie hier empfohlen), startet `status.py` den Wächter nicht von selbst, auch dann nicht, wenn `WAECHTER_ENSURE` gesetzt ist. Das ist so gewollt, damit Tests nichts anfassen. Starte den Wächter dann ausdrücklich, wie in Schritt 3, Punkt 3 beschrieben.

## Schritt 3: Vorschlagskarten (je Baustein ein Ja)

Schlage die folgenden Bausteine nacheinander vor, jeweils mit einem Satz Nutzen und einem Satz Risiko. Lass weg, was schon vorhanden ist.

1. **Gemeinsames Protokoll** (`protokoll.py`, Band 2, Abschnitt 2.6): Ordner `~/gemeinsam/protokoll/` (PROTOKOLL_DIR). Regel für alle Fachbots: Meldungen nur als eine Zeile über `protokoll.py schreiben`, keine Direktnachrichten an andere Bots außer bei blockierender Frage an deinen Menschen oder echtem Fehler.
2. **Taskkarte** (`status.py`, `postfach.py`, Band 2, Abschnitt 1.2): Datenordner `~/gemeinsam/taskkarte/` (STATUS_DIR). Der Hauptbot ruft `status.py start|set|done "Name" [Prozent]` auf und hängt das gedruckte Bild an, wenn ein Auftrag startet, fertig ist, ein Problem auftritt oder eine Frage offen ist; solange etwas läuft, höchstens alle zehn Minuten. Nach bestätigtem Versand `status.py sent`.
3. **Wächter ohne Sprachmodell** (`waechter_klein.py`, `waechter_schleife.sh`, Band 2, Kapitel 5): erst im Probemodus (`--trocken`) beobachten, dann `bash waechter_schleife.sh start`. Zum Wecken eine Routine anlegen, die per Weckruf (Webhook) startet; Adresse und Schlüssel nur als Umgebungsvariablen WAECHTER_WEBHOOK_URL und WAECHTER_WEBHOOK_SECRET, nie in Dateien oder in den Chat. Ohne Weckruf meldet der Wächter mit Exit-Code 2.
4. **Auftragsliste und Zeitprotokoll** (`vorlagen/auftragsliste.md`, `zeitprotokoll.py`, Band 1, Kapitel 10): Vor jeder Zeitschätzung `zeitprotokoll.py vergleich` aufrufen und den Vergleichswert nennen.
5. **Lesen sparen** (`fundstelle.py`, `abschnitt_lesen.py`, `pruefliste.py`, `vollstaendig.py`, Band 2, Kapitel 6 und 8): Regel: erst suchen, dann gezielt lesen; bei Wiederholungsprüfungen nur Neues prüfen, aber vorher mit `vollstaendig.py` sicherstellen, dass nichts fehlt, was gelesen werden muss. Pflichtlesungen bleiben Pflicht.
6. **Werkzeugkiste** (`werkzeugkiste.py`, Band 2, Abschnitt 6.1): Vor jedem Neubau `werkzeugkiste.py suche`; jedes neue Skript eintragen; nach drei fehlerfreien, geprüften Läufen gilt es als bewährt.
7. **Schlanke Akte** (`zeichenbudget.py`, `regeln_faellig.py`, `vorlagen/hausregeln.md`, Band 2, Kapitel 3 und 7): Budget je Profil festlegen lassen; gestrichen wird nur mit Ja für die einzelne Stelle.
8. **Sparzeilen** (`spar_sammeln.py`, Band 2, Kapitel 9): Jeder Abschlussbericht endet mit einer Zeile „SPAR: …“, zusätzlich in `~/gemeinsam/spar-zeilen.log`. Einmal pro Woche `spar_sammeln.py` und eine kurze Vorschlagsliste an deinen Menschen.
9. **Messprotokoll** (`messprotokoll.py`, Band 2, Abschnitt 1.6): Dein Mensch liest das Wochenlimit selbst ab; du trägst nur ein, was er dir nennt.
10. **Skills** (Ordner `skills/`): Jede Vorlage nur nach Ja als Skill speichern, Platzhalter in spitzen Klammern durch echte Namen ersetzen.

## Schritt 4: Abschluss

Nenne deinem Menschen in einer kurzen Liste: eingerichtet, übersprungen (mit Grund), offen. Lege jedes eingerichtete Skript mit `werkzeugkiste.py neu` an. Schreibe keine Zugangsdaten in Dateien.

## Grenzen

- Nichts verschicken, nichts löschen, keine Zahlungen.
- Wenn ein Schritt eine Installation oder Administratorrechte auf dem Computer deines Menschen braucht: erst fragen.
- Bist du unsicher, setz die wahrscheinlichste Lösung um und markiere sie mit „UNSICHER:“.
