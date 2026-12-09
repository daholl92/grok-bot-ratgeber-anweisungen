---
name: waechter-ohne-sprachmodell
description: Richtet einen Wächter ein, der als Skript ohne Sprachmodell und ohne Verbrauch prüft, ob etwas passiert ist, und den Bot nur bei einem Grund weckt (mit Sperrfrist und Lebenszeichen). Verwenden, wenn eine Routine nur nachsehen soll, ob sich etwas getan hat, wenn Routinen viel Verbrauch erzeugen, wenn Hänger oder fällige Termine erkannt werden sollen, oder wenn ein Bot im Minutentakt geweckt wird.
license: MIT
compatibility: Beliebiges System mit Skripten (z. B. Python 3 oder Shell) und einem Weg, einen Bot zu wecken (Weckruf/Webhook oder Ereignis). Keine festen Abhängigkeiten.
metadata:
  version: "1.0"
  sprache: de
---

# Wächter ohne Sprachmodell

Trennen Sie die Frage „Ist etwas passiert?“ von der Frage „Was bedeutet das?“. Die erste beantwortet ein Skript ohne Verbrauch. Nur die zweite braucht ein Sprachmodell und darf Verbrauch kosten.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| eine Routine nur nachsieht und meist nichts findet | durch ein Skript ersetzen, das nur bei Fund weckt |
| ein Bot sofort auf ein Ereignis reagieren soll | Ereignis statt Dauerprüfung nutzen, wenn das System es bietet |
| mehrere Gründe gleichzeitig fällig sind | eine Nachricht mit allen Gründen, nicht mehrere |
| derselbe Grund anhält | erst nach der Sperrfrist erneut wecken |
| eine Überwachung absichtlich pausiert wird | dokumentieren: Solange sie pausiert ist, warnt niemand |
| ein Auftrag wartet oder absichtlich ruht | nicht als Hänger zählen |
| der Wächter selbst ausfallen könnte | Lebenszeichen schreiben und gelegentlich prüfen |

## Was der Wächter prüft (Beispiele)

- Wurde zum vereinbarten Takt eine Statusübersicht gesendet?
- Hat ein laufender Auftrag zu lange kein Lebenszeichen gegeben (Hänger)? Wartende und angehaltene Aufträge zählen nicht.
- Sind neue Zeilen im Protokoll (ab Lesemarke)?
- Rückt ein Termin oder eine Frist ohne bestätigte Erledigung näher?

Fortschritt erkennt der Wächter nur an ausdrücklichen Protokollzeilen (z. B. FORTSCHRITT oder FERTIG mit Auftragsnamen), nicht an beliebigen Prozentzahlen im Text.

## Schritte

1. **Liste der Routinen** anlegen und festhalten, wie oft jede in der Woche läuft. Jede, die oft läuft und selten etwas findet, ist Kandidat.
2. **Prüfzyklus wählen.** Fünf Minuten oder seltener genügen meist; die Takte hängen vom Bedarf ab, nicht von der Technik.
3. **Skript erstellen lassen.** Auftrag an den Bot (Muster unten). Das Skript darf kein Sprachmodell aufrufen.
4. **Weckregeln einbauen:**
   - ein Weckruf je Prüfzyklus,
   - eine Sperrfrist je Grund (Vorschlag: gleiche Länge wie der Takt der Statusübersicht),
   - Weckruf nur mit kurzem Grund im Text.
5. **Lebenszeichen.** Das Skript schreibt je Durchlauf eine Zeile („Karte in Ordnung, ein aktiver Auftrag“). Bleibt sie aus, ist der Wächter selbst gestört.
6. **Probezeit.** Mehrere Läufe beobachten und Fehlalarme sammeln; erst danach vertrauen. Die ersten Wochen sind Einlaufzeit.
7. **Protokoll lesen.** Wird ein Grund hundertfach gemeldet und niemand handelt, stimmt die Einstellung nicht.

## Auftrag an den Bot (Muster)

> Schreibe ein kleines Python-Skript `<WAECHTER>.py` ohne Sprachmodell. Es prüft alle <N> Minuten: (1) <PRÜFUNG A>, (2) <PRÜFUNG B>. Es schreibt je Durchlauf eine Zeile ins Protokoll `<PROTOKOLL>.log`. Bei einem Grund löst es einmal den Weckruf aus (Adresse und Schlüssel aus Umgebungsvariablen), mit Sperrfrist von <M> Minuten je Grund. Teste es mit mindestens fünf Fällen (kein Grund, ein Grund, zwei Gründe, anhaltender Grund, angehaltener Auftrag) und zeige mir die Testausgabe.

## Regeln für Zugangsdaten

Die Adresse des Weckrufs und der zugehörige Schlüssel sind wie ein Hausschlüssel. Sie gehören nie in einen Chat, ein Dokument oder diese Vorlage. Nur Umgebungsvariable oder geschützte Datei.

## Lehren aus dem Betrieb

- Der Wächter braucht Wartung wie jedes Werkzeug. Typische Fehlalarme: absichtlich angehaltene oder nur wartende Aufträge, große Kopieraktionen, die plötzlich viele neue Dateien zeigen.
- Eine pausierte Routine prüft nicht mehr, auch ihre Alarme sind dann stumm. Das gilt für den Wächter und für jede einzelne Routine.
- Auch ein Skript, das einen Bot weckt, ist eine Routine und gehört in Ihre Liste der Routinen.

## Beispiel

Ein Verein will eine Erinnerung an die nächste Veranstaltung. Das Skript prüft einmal am Tag das Datum. Drei Wochen, eine Woche und einen Tag vorher weckt es den Bot mit dem Grund. An allen anderen Tagen entsteht kein Verbrauch.

## Grenzen

Ein Wächter ersetzt keine Verbrauchskontrolle. Er sagt, dass etwas geschah, nicht, ob es wichtig ist.
