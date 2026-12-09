# -*- coding: utf-8 -*-
"""messprotokoll.py - Stand des Wochenlimits festhalten und Wochen vergleichen (Band 2, 1.6 und 5.7).

Die Nutzungsübersicht lesen Sie selbst ab, das kostet nichts. Hier tragen
Sie (oder ein Bot nach Ihrer Angabe) den abgelesenen Stand ein. Das Skript
rechnet den Zuwachs pro Tag und vergleicht mit der Vorwoche - ohne Sprachmodell.

  python3 messprotokoll.py eintragen 37 "neue Routine X seit Montag"   # Prozent des Wochenlimits
  python3 messprotokoll.py neubeginn                                    # Wochenlimit wurde zurückgesetzt
  python3 messprotokoll.py bericht
Datei: daten/kosten-messung.log (Zeit | Prozent | Notiz)
"""
HELP_EN = """
messprotokoll.py - Record the weekly limit and compare weeks (Volume 2, 1.6 and 5.7).

You read the usage overview yourself, which costs nothing. Here
you (or a bot, as you tell it) enter the value you read off. The script
calculates the increase per day and compares it with the previous week, without a language model.

  python3 messprotokoll.py eintragen 37 "new routine X since Monday"   # percent of the weekly limit
  python3 messprotokoll.py neubeginn                                    # weekly limit was reset
  python3 messprotokoll.py bericht
File: daten/kosten-messung.log (time | percent | note)
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir  # noqa: E402

F = os.path.join(data_dir(), "kosten-messung.log")


def lesen():
    out = []
    if os.path.exists(F):
        for l in open(F, encoding="utf-8"):
            p = [x.strip() for x in l.split("|")]
            if len(p) >= 2:
                out.append((datetime.fromisoformat(p[0]), p[1], p[2] if len(p) > 2 else ""))
    return out


def main(argv):
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    jetzt = datetime.now().replace(microsecond=0)
    if argv[0] == "eintragen" and len(argv) > 1:
        with open(F, "a", encoding="utf-8") as f:
            f.write("%s | %s | %s\n" % (jetzt.isoformat(), float(argv[1].rstrip("%")), argv[2] if len(argv) > 2 else ""))
        print(t("Eingetragen.", "Logged."))
        return 0
    if argv[0] == "neubeginn":
        with open(F, "a", encoding="utf-8") as f:
            f.write("%s | NEU | %s\n" % (jetzt.isoformat(), t("Wochenlimit zurückgesetzt", "weekly limit reset")))
        print(t("Neubeginn notiert.", "Reset logged."))
        return 0
    if argv[0] == "bericht":
        wochen, akt = [], []
        for z, p, n in lesen():
            if p == "NEU":
                if akt:
                    wochen.append(akt)
                akt = [(z, 0.0, n)]
            else:
                akt.append((z, float(p), n))
        if akt:
            wochen.append(akt)
        for i, w in enumerate(wochen[-4:], 1):
            a, b = w[0], w[-1]
            tage = max((b[0] - a[0]).total_seconds() / 86400, 0.01)
            print(t("Woche ab %s: %.0f %% in %.1f Tagen = %.1f %% pro Tag" % (a[0].strftime("%d.%m."), b[1], tage, b[1] / tage),
                    "Week from %s: %.0f %% in %.1f days = %.1f %% per day" % (a[0].strftime("%d.%m."), b[1], tage, b[1] / tage)))
            for z, p, n in w:
                if n:
                    print("   %s %5.1f %%  %s" % (z.strftime("%d.%m. %H:%M"), p, n))
        return 0
    print(t(__doc__, HELP_EN))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
