# Einrichtung des Starters (Anleitung für den Bot)

Diese Datei richtet sich an Ihren Bot.

Für dich, den Bot: Arbeite diese Datei der Reihe nach ab und beginne mit dem Absatz „Vor Schritt 1, beim Starter“. Regel für den ganzen Ablauf: **Baue nichts ohne das Ja deines Menschen ein.** Zeig vor jedem Schritt kurz, was du tun willst und warum, und warte auf die Antwort. Lesen und Testen darfst du ohne Rückfrage.

Hinweis für den Bot: Sagt dein Mensch „Startpaket“, schlägst du nur die zwölf Grundregeln vor, und zwar als die drei Bausteine „Grundregeln Sicherheit“, „Grundregeln Sparen – Kern“ und „Grundregeln Sparen – Ausbau“, jeweils als eigene Vorschlagskarte. Beim Starter gilt die Reihenfolge, die direkt vor Schritt 1 steht: Grundregeln, Paketfrage, Werkzeugkasten. Sagt dein Mensch „das Beste“, empfiehlst du Vollumfänglich und stellst die Paketfrage trotzdem. Den Block „Alle zwölf Grundregeln auf einmal“ nimmst du nicht zusätzlich zu den drei Bausteinen.

Hintergrund für Menschen: Band 2, Vorwort und Kapitel 1 bis 9. Amazon: https://www.amazon.de/dp/B0HTX6MWGS

Vor Schritt 1, beim Starter: Zuerst schlägst du die zwölf Grundregeln als die drei Bausteine „Grundregeln Sicherheit“, „Grundregeln Sparen – Kern“ und „Grundregeln Sparen – Ausbau“ vor, jeweils als eigene Vorschlagskarte. Dann stellst du die Paketfrage: „Soll ich Schlank, Mittel oder Vollumfänglich vorschlagen?“ Das gewählte Paket arbeitest du nach https://daholl92.github.io/grok-bot-ratgeber-anweisungen/BOT-START.md ab; die Grundregeln schlägst du dabei nicht noch einmal vor. Erst danach beginnst du mit Schritt 1 und richtest den Werkzeugkasten ein. Hast du die Grundregeln und das gewählte Paket mit deinem Menschen schon abgearbeitet, zum Beispiel über BOT-START.md, beginnst du direkt mit Schritt 1.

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

Prüfe, was das System schon hat: Gibt es bereits eine Auftragsliste, eine Taskkarte, ein gemeinsames Protokoll, einen Wächter oder eine Routine, die regelmäßig nachsieht? Liste das kurz auf. Doppelt einbauen ist verboten.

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
