# -*- coding: utf-8 -*-
"""spar_sammeln.py - Sparvorschläge der Bots einsammeln, ohne Sprachmodell.

Bots sollen Einsparungen selbst vorschlagen (Band 2, Kapitel 9), aber nicht
jeder Vorschlag soll Sie sofort unterbrechen. Die Bots schreiben dafür eine
Zeile mit "SPAR:" ins Postfach, zum Beispiel:
  python3 postfach.py post team Lektor "SPAR: Routine X findet seit 2 Wochen nichts, Takt halbieren"
Alternativ schreiben Bots ihre Sparzeile in daten/spar-zeilen.log (oder SPAR_DATEI).
Dieses Skript sammelt alle SPAR-Zeilen seit dem letzten Lauf in eine kurze
Liste. Nur diese Liste liest ein Bot (oder Sie) einmal pro Woche.

  python3 spar_sammeln.py            # neue Vorschläge seit dem letzten Lauf
  python3 spar_sammeln.py --alle     # alle Vorschläge
"""
HELP_EN = """
spar_sammeln.py - Collect the bots' savings suggestions, without a language model.

Bots should propose savings themselves (Volume 2, Chapter 9), but not
every proposal should interrupt you at once. For this, the bots write a
line with "SPAR:" into the mailbox, for example:
  python3 postfach.py post team Copywriter "SPAR: routine X has found nothing for 2 weeks, halve the interval"
Alternatively, bots write their SAVE line to daten/spar-zeilen.log (or SPAR_DATEI).
This script collects all SPAR lines since the last run into a short
list. Only this list is read by a bot (or by you) once a week.

  python3 spar_sammeln.py            # new proposals since the last run
  python3 spar_sammeln.py --alle     # all proposals
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir  # noqa: E402

PF = os.environ.get("POSTFACH_DIR") or os.path.join(os.environ.get("STATUS_DIR") or os.path.dirname(os.path.abspath(__file__)), "postfaecher")
MARK = os.path.join(data_dir(), "spar-lesemarke.json")
RX = re.compile(r"\b(SPAR|SAVE)\s*:", re.I)


def main(argv):
    alle = "--alle" in argv or "--all" in argv
    try:
        mem = json.load(open(MARK, encoding="utf-8"))
    except (OSError, ValueError):
        mem = {}
    n = 0
    if os.path.isdir(PF):
        for fn in sorted(os.listdir(PF)):
            if not fn.endswith(".md"):
                continue
            lines = open(os.path.join(PF, fn), encoding="utf-8", errors="replace").read().splitlines()
            ab = 0 if alle else mem.get(fn, 0)
            for l in lines[ab:]:
                if RX.search(l):
                    print("%s: %s" % (fn[:-3], l.strip()))
                    n += 1
            mem[fn] = len(lines)
    sd = os.environ.get("SPAR_DATEI") or os.path.join(data_dir(), "spar-zeilen.log")
    if os.path.exists(sd):
        lines = open(sd, encoding="utf-8", errors="replace").read().splitlines()
        ab = 0 if alle else mem.get("spar-zeilen.log", 0)
        neu = [l.strip() for l in lines[ab:] if RX.search(l)]
        for l in neu:
            print("spar-zeilen: " + l)
            n += 1
        mem["spar-zeilen.log"] = len(lines)
    if not alle:
        json.dump(mem, open(MARK, "w", encoding="utf-8"))
    print(t("%d Sparvorschläge." % n, "%d savings suggestions." % n), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
