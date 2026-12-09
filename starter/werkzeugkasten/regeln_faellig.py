# -*- coding: utf-8 -*-
"""regeln_faellig.py - Regeln mit abgelaufenem Prüfdatum finden (Band 2, Abschnitt 7.4).

Jede Regel bekommt Geltungsbereich, Messpunkt, Anlass und ein Prüfdatum,
z. B. "... (Prüfdatum: 2027-03-01)". Dieses Skript findet in Regel-, Profil-
oder Skilldateien alle Regeln, deren Prüfdatum erreicht ist - ohne dass ein
Bot alle Dateien lesen muss. Nur diese Regeln legt der Bot Ihnen dann vor.

  python3 regeln_faellig.py hausregeln.md profile/
  python3 regeln_faellig.py --bis 2027-06-30 hausregeln.md
Erkennt "Prüfdatum: JJJJ-MM-TT", "Prüfdatum: TT.MM.JJJJ" und "Review date: ...".
"""
HELP_EN = """
regeln_faellig.py - Find rules whose review date has passed (Volume 2, 7.4).

Every rule gets a scope, a measuring point, a reason and a review date,
e.g. "... (Review date: 2027-03-01)". In rule, profile
or skill files this script finds all rules whose review date has come, without a
bot having to read all files. The bot then shows you only these rules.

  python3 regeln_faellig.py house-rules.md profiles/
  python3 regeln_faellig.py --bis 2027-06-30 house-rules.md
Recognises "Prüfdatum: YYYY-MM-DD", "Prüfdatum: DD.MM.YYYY" and "Review date: ...".
"""
import os
import re
import sys
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

RX = re.compile(r"(Prüfdatum|Pruefdatum|Review date)\s*:\s*(\d{4}-\d{2}-\d{2}|\d{1,2}\.\d{1,2}\.\d{4})", re.I)


def parse(s):
    return datetime.strptime(s, "%Y-%m-%d").date() if "-" in s else datetime.strptime(s, "%d.%m.%Y").date()


def main(argv):
    bis = date.today()
    if "--bis" in argv:
        i = argv.index("--bis"); bis = parse(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    n = 0
    for a in argv:
        files = [os.path.join(a, f) for f in sorted(os.listdir(a))] if os.path.isdir(a) else [a]
        for p in files:
            if not os.path.isfile(p):
                continue
            for k, l in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                m = RX.search(l)
                if m and parse(m.group(2)) <= bis:
                    print("%s:%d: %s" % (p, k, l.strip()[:200]))
                    n += 1
    print(t("%d Regeln fällig." % n, "%d rules due." % n), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
