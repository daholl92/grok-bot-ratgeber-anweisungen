---
name: taskkartensystem
description: Führt eine Taskkarte (Übersicht laufender Aufträge mit Prozentbalken, Phasennotiz, Warte- und Haltzeichen) und einen Zehn-Minuten-Takt ein, damit hängende oder zu teure Aufträge früh auffallen. Verwenden, wenn mehrere Aufträge oder Bots parallel arbeiten, wenn ein Auftrag länger als wenige Minuten läuft, wenn der Mensch wissen will „was läuft gerade“, oder wenn ein Auftrag startet, fertig wird, hängt oder eine Entscheidung braucht. Die Karte ist eine Übersicht, keine Sparmaßnahme.
license: MIT
compatibility: Python 3.9+, nur Standardbibliothek. Pillow ist optional (PNG); ohne Pillow entsteht eine SVG-Karte.
metadata:
  version: "1.0"
  sprache: de
---

# Taskkartensystem

Zweck: Übersicht. Mensch und Hauptbot sehen auf einen Blick, welche Aufträge laufen, welche feststecken und welche deutlich mehr Zeit oder Verbrauch kosten als geplant. Die Karte spart nicht von selbst; sie ersetzt keine Sparregel. Wer früh eingreift, spart trotzdem oft spürbar, weil Hänger nicht stundenlang weiterlaufen.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| ein Auftrag beginnt (auch eine kleine Nachbesserung oder eigene Arbeit des Hauptbots) | Zeile mit `status.py start` anlegen, bevor die Arbeit beginnt oder weitergegeben wird |
| ein Fortschritt belegt ist (Teilergebnis, geprüfte Datei) | `set` oder eine Protokollzeile mit `--karte`; Prozent nur für belegte Arbeit erhöhen |
| Arbeit dazukommt | Schätzung anpassen und den Prozentwert ehrlich zurücksetzen, nicht bei 99 % stehen bleiben |
| auf eine Entscheidung oder Nachricht des Menschen gewartet wird | `wait` mit klarem Grund („wartet auf: …“) |
| ein Auftrag absichtlich ruht | `halt`, später `weiter`; nicht `pause` (blendet die Zeile aus) |
| ein Auftrag fertig ist | `done`; erledigte Zeilen werden nicht wieder geöffnet |
| mindestens ein Auftrag aktiv läuft | spätestens im Zehn-Minuten-Takt (einstellbar) eine aktuelle Karte senden |
| `INHALT_UNVERAENDERT` erscheint | Karte nicht erneut senden, außer zur Takt-Pflicht oder als Erinnerung bei Warten |
| `STALE` erscheint | Auftrag prüfen: hängt er, nachfragen oder neu starten; sonst `note` mit dem Stand |
| ein Bild gesendet wird | kurz sagen, was es zeigt und ob der Mensch handeln muss („nur zur Übersicht, nichts zu tun“) |

## Schritte

1. **Einrichten.** Ordner `werkzeugkasten/` aus dem Starter an einen beschreibbaren Ort kopieren. `STATUS_DIR` auf einen Datenordner setzen, z. B. `export STATUS_DIR="$HOME/gemeinsam/taskkarte"`. Selbsttest ausführen: `./werkzeugkasten/test_werkzeugkasten.sh`.
2. **Auftrag anlegen.** `python3 status.py start "<AUFTRAG>" 10`. Der Name ist kurz und stabil, denn er ist der Schlüssel.
3. **Phase notieren.** `python3 status.py note "<AUFTRAG>" "Phase: Entwurf, Bilder offen"`. Eine identische Notiz meldet `NOTE_UNVERAENDERT` und setzt nichts zurück.
4. **Fortschritt melden.** Entweder `status.py set "<AUFTRAG>" 40` oder über das Protokoll: `python3 postfach.py post <POSTFACH> <BOT_NAME> --karte "<AUFTRAG>" "FORTSCHRITT 40 % Teil A geprüft"`. Das Zusatzskript `postfach_hook.py` wertet nur ausdrückliche Zeilen: ein Stichwort (START, FORTSCHRITT, FERTIG, FEHLER oder PROBLEM, FRAGE) oder `--karte`/`--id`. Eine Prozentzahl im Fließtext ohne beides zählt nicht. Mit `--karte` oder `--id` ist der Auftrag eindeutig, ohne Hinweis versucht der Hook den Namen im Text zu finden und überspringt die Zeile, wenn er nicht eindeutig ist.
5. **Karte senden.** Die letzte Ausgabezeile von `status.py` ist der Bildpfad (PNG oder SVG). Bild an die Nachricht hängen. Erst nach bestätigter Zustellung: `python3 status.py sent`. Der Wächter prüft diese Marke, nicht das bloße Zeichnen.
6. **Abschluss.** `FERTIG` über das Protokoll mit `--karte` setzt den Auftrag auf erledigt und schreibt einen Eintrag in `karte-fertig-queue.jsonl`. Ein Webhook feuert nur, wenn `FERTIG_WEBHOOK_URL` gesetzt ist.

## Regeln

- Jeder Auftrag kommt auf die Karte, auch kleine. Daueraufträge mit festem Automatiklauf nicht.
- Neue Zeilen nur mit `start`. `set` auf einen unbekannten Namen ist ein Fehler, damit Tippfehler keine Geisterzeilen erzeugen.
- Sind alle offenen Aufträge absichtlich angehalten, ist keine Takt-Karte fällig. Bei nur wartenden Aufträgen höchstens eine seltene Erinnerung.
- Das Zusatzskript `postfach_hook.py` rät nie, wenn mehrere Kartennamen passen. Deshalb `--karte` immer mitgeben.
- Webhook-Adresse und Schlüssel nie in Dateien, Chats oder Prompts schreiben; nur als Umgebungsvariable.
- Die Überwachung läuft nur, solange Aufträge offen sind. Keine zusätzliche Modell-Routine nur zum Nachsehen (siehe Skill `waechter-ohne-sprachmodell`).

## Beispiel

```bash
export STATUS_DIR="$HOME/gemeinsam/taskkarte"
python3 status.py start "Newsletter-Entwurf" 10
python3 status.py note  "Newsletter-Entwurf" "Phase: Text fertig, Bilder offen"
python3 postfach.py post allgemein <BOT_NAME> --karte "Newsletter-Entwurf" "FORTSCHRITT 60 % Bilder eingesetzt"
python3 status.py wait  "Newsletter-Entwurf" "wartet auf: Ihre Entscheidung zum Titelbild"
python3 postfach.py post allgemein <BOT_NAME> --karte "Newsletter-Entwurf" "FERTIG: Newsletter liegt bereit"
```

Antwort an den Menschen zusammen mit dem Bild: „Karte im Anhang, zwei Aufträge laufen, einer wartet auf Ihre Entscheidung zum Titelbild.“

## Grenzen

Ein Zehn-Minuten-Takt ist ein Vorschlag. Bei seltenen, langen Aufträgen genügt ein größerer Wert (`STALE_MINUTES`). Die Karte zeigt Zustand, keinen gemessenen Verbrauch; dafür das Messprotokoll (Skill `messprotokoll-wochenlimit`) nutzen.
