---
name: messprotokoll-wochenlimit
description: Führt ein einheitliches Messprotokoll für das Wochenlimit (Stand vor und nach größeren Aufträgen, eine Änderung auf einmal, Rauschen kennen), damit Sparmaßnahmen an eigenen Werten überprüft werden. Verwenden, wenn der Verbrauch gemessen oder verglichen werden soll, wenn eine Maßnahme wirken soll, wenn ein größerer Auftrag startet oder endet, oder wenn jemand fragt, was ein Auftrag kostet.
license: MIT
compatibility: Beliebiges System mit einer Anzeige für Wochenlimit oder Budget in Prozent. Nur eine Textdatei nötig.
metadata:
  version: "1.0"
  sprache: de
---

# Messprotokoll fürs Wochenlimit

Eine gemessene Zeile ist wertvoller als jede Schätzung. Bots schätzen Aufwand schlecht, sie sehen ihren eigenen Verbrauch nicht. Ohne Ausgangswert sehen Sie keine Wirkung. Dieses Protokoll ist eine einfache Textdatei.

## Wann dieser Skill gilt (Wenn → dann)

| Wenn … | dann … |
|---|---|
| ein größerer Auftrag beginnt | Zeile „Start“ mit Stand des Wochenlimits |
| der Auftrag endet | Zeile „Ende“ mit Stand |
| einmal pro Woche (fester Tag) | Zeile „Wochenstand“ |
| etwas Besonderes parallel läuft | Zeile „Ereignis“ mit Notiz |
| Sie eine Sparmaßnahme einführen | Zeile „Sparänderung“, vorher und nachher messen |
| jemand fragt „Was wird das kosten?“ | Antwort aus eigenen Zeilen ähnlicher Aufträge, nicht aus einer Schätzung |
| ein Auftrag voraussichtlich unter etwa einem Prozentpunkt bleibt | nicht einzeln messen; mehrere gleichartige zusammen oder den Wochenstand nutzen |

## Format

Eine Zeile mit fünf Feldern, getrennt durch Semikolon:

```
<DATUM>;<UHRZEIT>;<ART>;<STAND_PROZENT>;<NOTIZ>
```

- `<ART>`: Wochenstand, Start, Ende, Ereignis oder Sparänderung
- `<STAND_PROZENT>`: Stand des Wochenlimits, so wie die Anzeige ihn nennt
- Uhrzeit trägt der Bot selbst ein; so ergibt sich nebenbei die Dauer. Den Stand nennt der Mensch, denn der Bot kann ihn nicht sehen.

Beispiele (erfundene Werte):

```
2026-03-02;09:05;Wochenstand;12,0;Wochenbeginn
2026-03-02;09:30;Start;12,4;Berichtsentwurf A, sonst nichts aktiv
2026-03-02;10:10;Ende;14,1;Berichtsentwurf A fertig
2026-03-04;14:00;Sparänderung;31,0;Routine X von stündlich auf täglich
```

## Drei Regeln

1. **Immer nur ein Auftrag.** Während paralleler Arbeit misst eine Zeile das ganze System. Lassen Sie den Auftrag möglichst allein laufen, sonst die Nebenläufigkeit in die Notiz schreiben.
2. **Gleiches mit Gleichem vergleichen.** Aufträge derselben Art und ähnlicher Größe.
3. **Immer nur eine Änderung.** Eine Sache ändern und messen.

## Rauschen

Die Anzeige hat nur wenige Nachkommastellen und steigt auch ohne Ihr Zutun, weil Routinen und andere Bots weiterlaufen. Messen Sie einmal eine ruhige Zeit ohne Arbeit, um die Schwankung zu sehen. Ein Unterschied, der kleiner ist als diese Schwankung, ist keine Wirkung. Allgemeine Regel: Eine Zahl beweist nur, was größer ist als ihr eigenes Rauschen.

## Schritte

1. **Datei anlegen.** Bitten Sie den Hauptbot einmalig: „Lege die Datei `<MESSPROTOKOLL>.log` an und speichere diese Regel: Bei jedem Auftrag, den ich als Messung kennzeichne, trage Start- und Ende-Zeile im Format <DATUM>;<UHRZEIT>;<ART>;<STAND_PROZENT>;<NOTIZ> ein. Den Stand nenne ich dir.“
2. **Stand in Ihre Nachrichten einbauen.** „Starte <AUFTRAG>. Notiere vorher: Wochenlimit <STAND> %.“ Das spart einen zusätzlichen Aufruf.
3. **Ausgangswerte sammeln**, bevor Sie etwas ändern, über mindestens eine normale Woche.
4. **Eine Maßnahme einführen**, die Zeile „Sparänderung“ schreiben, danach eine vergleichbare Woche messen.
5. **Auswerten:** Zeigt sich ein spürbarer Unterschied, größer als das Rauschen? Dann behalten. Sonst zurücknehmen oder weiter beobachten.

## Grenzen

- Wie viele Tokens ein Prozentpunkt bedeuten, kann sich ändern, z. B. nach Umstellungen des Anbieters. Vergleichen Sie nur Werte, die Sie unter ähnlichen Bedingungen und zeitnah selbst gemessen haben.
- Das Protokoll misst das ganze Konto, nicht einzelne Bots. Für Verbrauch je Bot nutzen Sie die Übersicht Ihres Systems.
- Ein Bot kann Aufwand nur grob schätzen. Er darf die Schätzung nennen, aber als Schätzung.
