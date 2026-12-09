---
name: langzeitprotokolle-und-gedaechtnis
description: Trennt Gedächtnis (nur Regeln und Fakten), Verlaufsprotokoll je Bot und gemeinsames Protokoll, und legt fest, wie gezielt gelesen wird. Verwenden, wenn ein Bot lange und oft läuft, wenn das Gedächtnis oder Profil wächst, wenn ein Bot bei jedem Aufruf sehr viel liest, oder wenn der Bot nach langer Pause wissen soll, was zuvor geschah.
license: MIT
compatibility: Beliebiges Agentensystem mit Dateizugriff und Gedächtnisfunktion. Keine Abhängigkeiten.
metadata:
  version: "1.0"
  sprache: de
---

# Langzeitprotokolle und Gedächtnis

Das Gedächtnis eines Bots wird bei jedem Aufruf mitgelesen. Je größer es ist, desto teurer ist jeder Aufruf, auch der kleinste. Deshalb gilt: ins Gedächtnis nur, was immer gelten soll. Alles, was geschah, kommt in ein Protokoll, das gezielt gelesen wird.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| etwas dauerhaft gelten soll (Regel, Vorliebe, feste Tatsache) | als kurzer Satz ins Gedächtnis |
| etwas nur beschreibt, was geschah (Stand, Zwischenergebnis, Entscheidung mit Datum) | als Zeile ins Verlaufsprotokoll dieses Bots |
| eine Meldung für andere Bots oder den Hauptbot bestimmt ist | als Zeile ins gemeinsame Protokoll (siehe Skill `protokoll-ueberall`) |
| ein Bot wissen will, was früher geschah | gezielt suchen (Stichwort, Datum) und ab einer Lesemarke lesen, nicht alles laden |
| das Gedächtnis länger als etwa zwei Bildschirmseiten wird | Veraltetes streichen; Details in Themendateien auslagern, Gedächtnis bleibt ein Verzeichnis |
| der Bot klein ist und selten läuft | nichts davon einführen; ein kurzes Gedächtnis genügt |

## Wann es sich lohnt

Vor allem bei großen, oft laufenden Bots: viele Weckrufe, langer Verlauf, viele Regeln. Bei einem kleinen, seltenen Bot kostet die Pflege mehr, als sie bringt.

## Aufbau

```
<ARBEITSORDNER>/
  protokolle/
    <BOT_NAME>.log      # Verlauf dieses Bots, nur anhängen
    GEMEINSAM.log       # Meldungen zwischen Bots
  themen/
    <THEMA>.md          # Details, die nicht ins Gedächtnis passen
```

Gedächtnis (im System des Bots): kurze Regeln, je eine Zeile. Beispiel: „Berichte immer als Datei ablegen und nur den Dateinamen melden.“

## Schritte

1. **Sortieren.** Bestehendes Gedächtnis durchgehen: Regel oder Fakt bleibt; Verlauf wandert ins Protokoll; Veraltetes entfällt.
2. **Protokolle anlegen.** Je Bot eine Datei, dazu die gemeinsame Datei. Zeilenformat: `#<NR> <ZEITSTEMPEL> <BOT_NAME> | <TEXT>`.
3. **Schreibregel.** Der Bot schreibt nach jedem abgeschlossenen Auftrag eine Zeile in sein Protokoll: was, wann, Ergebnis, offene Punkte. Keine Gesprächsabschriften.
4. **Leseregel.** Beim Start liest der Bot nur das Gedächtnis. Frühere Ereignisse sucht er mit einem Stichwort oder liest die letzten Zeilen ab der Lesemarke. Nie die ganze Datei, wenn eine Suche reicht.
5. **Aufräumen.** Alle paar Wochen: alte Protokollzeilen in eine Archivdatei verschieben, das Gedächtnis auf Aktualität prüfen.
6. **Wirkung prüfen.** Messen Sie vor und nach der Umstellung den Verbrauch des Bots mit dem Messprotokoll (Skill `messprotokoll-wochenlimit`).

## Beispiel

Vorher: Das Gedächtnis enthält Regeln, Tagesstände und Entscheidungsgründe. Jeder Weckruf lädt alles.
Nachher: Gedächtnis mit acht Regeln. Der Verlauf liegt in `protokolle/<BOT_NAME>.log`. Auf die Frage „Was haben wir zuletzt zu <THEMA> entschieden?“ sucht der Bot das Stichwort und liest drei Zeilen.

Test für jede Zeile im Gedächtnis: Würde ein neuer Aufruf in einem halben Jahr davon profitieren? Wenn nein, gehört sie ins Protokoll oder gelöscht.

## Grenzen

- Wie viel Gedächtnis je Aufruf geladen wird, hängt vom System ab. Prüfen Sie das in Ihrem System.
- Protokolle können vertrauliche Inhalte enthalten. Zugangsdaten nie hineinschreiben.
