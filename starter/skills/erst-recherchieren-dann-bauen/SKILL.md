---
name: erst-recherchieren-dann-bauen
description: Lässt den Bot vor jedem neuen Skript oder Werkzeug zuerst kurz in GitHub, PyPI, npm und im Netz suchen und dann entscheiden, ob er übernimmt, anpasst oder selbst baut. Verwenden, wenn ein Bot ein Skript, einen Konverter, eine Prüfung oder ein Werkzeug schreiben soll, wenn eine Aufgabe wie ein gelöstes Problem klingt, oder wenn dieselbe Handarbeit zum zweiten Mal anfällt.
license: MIT
compatibility: Benötigt Websuche und Dateizugriff; für Skripte ein beliebiges Laufzeitsystem.
metadata:
  version: "1.0"
  sprache: de
---

# Erst recherchieren, dann bauen

Wozu es keine Intelligenz braucht, dafür sollte kein Sprachmodell Tokens verbrauchen. Ein vorhandenes Werkzeug oder ein kleines Skript erledigt Wiederkehrendes mit weniger Verbrauch und gleichmäßiger. Bevor der Bot eines baut, sucht er kurz, ob es das schon gibt.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| der Bot ein Skript oder Werkzeug schreiben soll | zuerst suchen (Schritte unten), dann entscheiden |
| die Aufgabe nach „gibt es sicher schon“ klingt (Umwandeln, Vergleichen, Prüfen, Zusammenführen) | erst suchen |
| die Aufgabe nur einmal und sehr klein ist (wenige Zeilen) | Ausnahme: direkt erledigen, aber nicht als Dauerlösung bauen |
| dieselbe Handarbeit ein zweites Mal anfällt | aus dem Einmalskript eine Vorlage machen |
| die Aufgabe echtes Denken verlangt (Beurteilen, Formulieren) | beim Modell lassen |
| kein Treffer taugt | selbst bauen und kurz festhalten, warum |

## Schritte

1. **Bedarf in einem Satz.** Was geht hinein, was kommt heraus, welche Grenzen (Sprache, Lizenz, keine Installation)?
2. **Suchen**, in dieser Reihenfolge, jeweils kurz:
   1. schon im eigenen Arbeitsordner vorhanden?
   2. Dokumentation des Systems oder der Programmiersprache (Standardbibliothek)?
   3. GitHub: ähnliche Projekte, Vorlagen.
   4. Paketregister: PyPI, npm.
   5. allgemeine Websuche für Vorbilder und Stolpersteine.
3. **Bewerten** (höchstens drei Kandidaten): zuletzt gepflegt (innerhalb etwa eines Jahres), Verbreitung, Lizenz, Anzahl der Abhängigkeiten, bekannte Sicherheitsprobleme, passt die Funktion ohne viel Umbau?
4. **Entscheiden:**
   - **Übernehmen**: Treffer passt, ist gepflegt, Lizenz passt.
   - **Anpassen**: Kern passt, kleine Anpassung nötig.
   - **Kombinieren**: zwei oder drei kleine Teile ergeben die Lösung.
   - **Selbst bauen**: nichts passt; knapp begründen.
5. **Prüfen vor dem Einsatz**: Quelle vertrauenswürdig? Lizenz erlaubt die Nutzung? Es darf nichts nach außen senden oder Zugangsdaten lesen, was nicht zum Zweck gehört. Erst an Kopien testen.
6. **Festhalten**: Eine Zeile im Protokoll: Bedarf, Fundstelle, Entscheidung, Datum.

## Auftrag an den Bot (Muster)

> Ich brauche <AUFGABE>. Bevor du etwas baust: Suche kurz (höchstens zehn Minuten) in GitHub, PyPI/npm und im Netz, ob es dafür ein Werkzeug gibt. Nenne mir bis zu drei Treffer mit Link, Pflegezustand und Lizenz und deine Empfehlung (übernehmen, anpassen oder selbst bauen). Warte auf meine Zustimmung, bevor du etwas installierst.

## Regeln

- Ein Skript nur für diesen einen Fall bleibt die Ausnahme. Wird derselbe Fall wiederholt, entsteht daraus eine Vorlage.
- Ob sich ein Werkzeug lohnt, entscheidet der Aufwand im Vergleich zur Wiederholung (Break-even): Je öfter, desto eher lohnt es sich.
- Fremden Code nie ungeprüft ausführen und nie mit Rechten, die er nicht braucht.
- Kann der Bot eine Seite nicht lesen, meldet er das, statt Inhalte zu raten.

## Beispiel

Aufgabe: Zwei Textfassungen vergleichen und Unterschiede auflisten. Statt das Modell beide Texte lesen zu lassen, findet die Suche ein vorhandenes Vergleichswerkzeug. Der Bot übernimmt es, testet es an einer Kopie und legt nur den Befund vor. Das senkt den Verbrauch spürbar, weil das Modell nicht den ganzen Text liest.

## Grenzen

Auch die Suche verbraucht Tokens. Darum kurz halten und das Ergebnis festhalten, damit die nächste Aufgabe nicht von vorn beginnt.
