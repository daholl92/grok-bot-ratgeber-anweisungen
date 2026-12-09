# -*- coding: utf-8 -*-
"""break_even.py - Lohnt sich ein Werkzeug? (Band 2, Abschnitt 6.6)

Die drei Fragen (Wie oft? Immer gleich? Prüfbar?) und eine grobe Rechnung
mit Ihren eigenen Messwerten (z. B. Prozent des Wochenlimits aus messprotokoll.py):

  python3 break_even.py --pro-lauf-bot 2.0 --pro-lauf-werkzeug 0.2 --bauen 6 --pruefen 2 --laeufe-pro-woche 5 \
        --immer-gleich ja --pruefbar ja
Ausgabe: nach wie vielen Läufen bzw. Wochen sich das Werkzeug rechnet - oder warum nicht.
"""
HELP_EN = """
break_even.py - Does a tool pay off? (Volume 2, 6.6)

The three questions (How often? Always the same? Checkable?) and a rough calculation
with your own measurements (e.g. percent of the weekly limit from messprotokoll.py):

  python3 break_even.py --pro-lauf-bot 2.0 --pro-lauf-werkzeug 0.2 --bauen 6 --pruefen 2 --laeufe-pro-woche 5         --immer-gleich yes --pruefbar yes
Output: after how many runs or weeks the tool pays for itself, or why not.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402


def main(argv):
    ap = argparse.ArgumentParser(description=t(__doc__, HELP_EN), formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pro-lauf-bot", type=float, required=True)
    ap.add_argument("--pro-lauf-werkzeug", type=float, required=True)
    ap.add_argument("--bauen", type=float, required=True)
    ap.add_argument("--pruefen", type=float, default=0)
    ap.add_argument("--laeufe-pro-woche", type=float, required=True)
    ap.add_argument("--immer-gleich", choices=["ja", "nein", "yes", "no"], default="ja")
    ap.add_argument("--pruefbar", choices=["ja", "nein", "yes", "no"], default="ja")
    a = ap.parse_args(argv)
    if a.immer_gleich in ("nein", "no"):
        print(t("Kein Werkzeug: Die Aufgabe läuft nicht immer gleich ab. Hier bleibt der Bot.", "No tool: the task is not always the same. Keep the bot."))
        return 0
    if a.pruefbar in ("nein", "no"):
        print(t("Kein Werkzeug: Das Ergebnis lässt sich nicht gegenprüfen.", "No tool: the result cannot be cross-checked."))
        return 0
    spar = a.pro_lauf_bot - a.pro_lauf_werkzeug
    if spar <= 0:
        print(t("Kein Werkzeug: Es spart pro Lauf nichts.", "No tool: it saves nothing per run."))
        return 0
    laeufe = (a.bauen + a.pruefen) / spar
    print(t("Break-even nach %s Läufen, also nach etwa %s Wochen." % (("%.1f" % laeufe).replace(".", ","), ("%.1f" % (laeufe / a.laeufe_pro_woche)).replace(".", ",")),
            "Break-even after %.1f runs, i.e. after about %.1f weeks." % (laeufe, laeufe / a.laeufe_pro_woche)))
    if laeufe / a.laeufe_pro_woche > 8:
        print(t("Hinweis: Dauert länger als zwei Monate. Pflege einrechnen.", "Note: takes over two months. Account for maintenance."))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
