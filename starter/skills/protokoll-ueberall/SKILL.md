---
name: protokoll-ueberall
description: Ersetzt Bot-zu-Bot-Nachrichten durch eine Zeile in einer gemeinsamen Protokolldatei, die der Hauptbot nur bei Bedarf liest. Verwenden, wenn mehrere Bots zusammenarbeiten, wenn ein Fachbot etwas melden will (Start, Zwischenstand, fertig, Fehler, Frage), wenn der Hauptbot ständig geweckt wird oder wenn der Anteil der Bot-zu-Bot-Nachrichten am Verbrauch hoch ist.
license: MIT
compatibility: Beliebiges Agentensystem mit Dateizugriff. Keine Abhängigkeiten.
metadata:
  version: "1.0"
  sprache: de
---

# Protokoll überall

Jede Nachricht an einen Bot weckt ihn. Bei jedem Weckruf liest er sein Profil, die Skill-Liste und den bisherigen Verlauf, obwohl er nur eine Zeile erfahren soll. Das kostet Zeit und Verbrauch. Besser: Fachbots schreiben eine Zeile in ein gemeinsames Protokoll. Der Mensch liest nur den Chat des Hauptbots, der Hauptbot liest das Protokoll, wenn er es braucht.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| ein Fachbot einen Auftrag beginnt | eine START-Zeile ins Protokoll, keine Nachricht an den Hauptbot |
| ein Zwischenstand vorliegt | nur wenn nötig eine FORTSCHRITT-Zeile; Staffelmeldungen (25 %, 50 %, 75 %) vermeiden |
| der Auftrag fertig ist | eine FERTIG-Zeile mit Ergebnis oder Dateiverweis; bei Bedarf einmal wecken (siehe Weckregel) |
| ein Fehler oder eine Frage den Fortgang blockiert | FEHLER- oder FRAGE-Zeile und einmal wecken |
| der Hauptbot den Stand wissen will | Protokoll ab der Lesemarke lesen, nicht Bot-Chats |
| der Mensch eine Frage stellt | Der Hauptbot antwortet aus dem Protokoll; die Fachbots werden nicht befragt |

## Zeilenformat

Eine Zeile je Meldung, nur anhängen, nie ändern:

```
#<NR> <ZEITSTEMPEL> <BOT_NAME> | <ART> <TEXT>
```

`<ART>` ist eines von START, FORTSCHRITT, FERTIG, FRAGE, FEHLER (wie im Ratgeber Band 2). Beispiel:

```
#14 2026-03-02T10:41:05+01:00 Fachbot-A | FERTIG Bericht liegt als Datei bericht-v2 im Ordner <PROJEKT>
```

Lange Inhalte gehören in eine Datei. Die Zeile nennt nur Ort und Name. Im Ratgeber Band 2 sind dieselben Angaben so geordnet: Zeit | Bot | Auftrag | Art | Stand % | Ergebnis. Übernehmen Sie diese Felder in den Text der Zeile; die laufende Nummer hilft beim gezielten Weiterlesen.

## Schritte

1. **Datei anlegen.** Bei einem Bot reicht eine Datei `<PROTOKOLL>.log` im Arbeitsordner. Bei mehreren Bots legen Sie von Anfang an eine Datei je Bot und eine Sammeldatei an, damit gleichzeitiges Schreiben nicht kollidiert.
2. **Regel in die Profile.** Jedem Fachbot eintragen: „Melde Start, Fertig, Fehler und Frage als eine Zeile im Protokoll. Schreibe dem Hauptbot nicht direkt, außer bei FRAGE oder FEHLER.“
3. **Hauptbot-Regel.** „Lies das Protokoll nur ab der Lesemarke. Merke dir die letzte gelesene Nummer. Lies nicht den ganzen Verlauf der Fachbots.“
4. **Weckregel.** Eine Zeile weckt niemanden. Geweckt wird nur bei Anlässen, die Sie vereinbart haben (zum Beispiel FERTIG, FEHLER, FRAGE). Mehrere Anlässe im selben Zyklus ergeben eine Nachricht.
5. **Bündeln.** Eine Meldung „fertig, hier das Ergebnis“ statt mehrerer Zwischenstände.
6. **Prüfen.** Nach einer Woche zählen: Wie viele Weckrufe gab es, wie viele waren nötig? Die Nutzungsübersicht Ihres Systems zeigt, ob der Anteil der Bot-zu-Bot-Nachrichten zurückgegangen ist.

## Beispiele

Vorher: Fachbot meldet viermal per Nachricht (25 %, 50 %, 75 %, fertig). Der Hauptbot wacht viermal auf und liest jedes Mal seinen ganzen Verlauf.
Nachher: drei Zeilen im Protokoll, eine Weck-Nachricht bei FERTIG. Der Verbrauch geht typischerweise zurück, besonders bei Bots mit langem Verlauf.

Auftrag an einen Fachbot (Muster):

> Bearbeite <AUFTRAG>. Schreibe zu Beginn eine START-Zeile und am Ende eine FERTIG-Zeile ins Protokoll `<PROTOKOLL>.log`. Nur bei Blockade eine FRAGE-Zeile und dann bei mir melden.

## Grenzen

- Gleichzeitiges Schreiben mehrerer Bots in dieselbe Datei kann kollidieren. Dann je Bot eine Datei führen und eine Sammeldatei bilden.
- Das Protokoll ersetzt keine Entscheidungsfragen an den Menschen; die gehören in den Chat des Hauptbots.
- Zugangsdaten gehören nie ins Protokoll.
