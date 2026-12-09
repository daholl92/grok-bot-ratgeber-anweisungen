# -*- coding: utf-8 -*-
"""vollstaendig.py - Sperre gegen stilles Weglassen (Band 2, Abschnitt 8.7).

Wo ein Bot nur eine Auswahl liest (geänderte Absätze, neue Mails), prüft
dieses Skript VOR dem Lesen, ob die Auswahl vollständig ist: Es vergleicht
die Liste dessen, was gelesen werden MUSS, mit der Liste im Leseplan.
Gleich: weiter. Fehlt etwas: Abbruch mit Liste der fehlenden Einträge.

  python3 vollstaendig.py muss.txt plan.txt
Beide Dateien: ein Eintrag je Zeile (z. B. Absatznummern, Dateinamen, Mail-IDs).
Exit 0 = vollständig, Exit 1 = es fehlt etwas.
"""
HELP_EN = """
vollstaendig.py - Lock against silent omission (Volume 2, 8.7).

Where a bot reads only a selection (changed paragraphs, new emails),
this script checks BEFORE reading whether the selection is complete: it compares
the list of what MUST be read with the list in the reading plan.
Same: continue. Something missing: stop with a list of the missing entries.

  python3 vollstaendig.py must.txt plan.txt
Both files: one entry per line (e.g. paragraph numbers, file names, email IDs).
Exit 0 = complete, exit 1 = something is missing.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402


def menge(p):
    return [l.strip() for l in open(p, encoding="utf-8", errors="replace") if l.strip()]


def main(argv):
    if len(argv) < 2:
        print(t(__doc__, HELP_EN))
        return 2
    muss, plan = menge(argv[0]), set(menge(argv[1]))
    fehlt = [x for x in muss if x not in plan]
    if fehlt:
        print(t("UNVOLLSTÄNDIG: %d von %d fehlen im Plan:" % (len(fehlt), len(muss)),
                "INCOMPLETE: %d of %d missing from the plan:" % (len(fehlt), len(muss))))
        for x in fehlt[:50]:
            print("  " + x)
        return 1
    print(t("Vollständig: alle %d Einträge stehen im Plan." % len(muss), "Complete: all %d entries are in the plan." % len(muss)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
