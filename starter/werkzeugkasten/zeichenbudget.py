# -*- coding: utf-8 -*-
"""zeichenbudget.py - Länge von Profilen, Gedächtnis und Skills gegen ein Budget prüfen.

Band 2, Abschnitt 3.3 und 7.7: Jedes Profil bekommt eine Obergrenze in
Zeichen (gezählt wie in Word: Buchstaben, Ziffern, Satzzeichen, Leerzeichen).
Dieses Skript zählt, ohne dass ein Bot die Dateien lesen muss, und meldet,
was über dem Budget liegt. Gestrichen wird nichts.

Profile und Gedächtnis als Textdateien ablegen lassen (der Bot kann sein
Profil in eine Datei schreiben), dann:
  python3 zeichenbudget.py 6000 profile/*.md
  python3 zeichenbudget.py 6000 profile/ --doppelte   # zusätzlich doppelte Zeilen zeigen
"""
HELP_EN = """
zeichenbudget.py - Check the length of profiles, memory and skills against a budget.

Volume 2, 3.3 and 7.7: every profile gets an upper limit in
characters (counted as in Word: letters, digits, punctuation, spaces).
This script counts without a bot having to read the files, and reports
what is over the budget. Nothing is deleted.

Have profiles and memory stored as text files (the bot can write its
profile to a file), then:
  python3 zeichenbudget.py 6000 profiles/*.md
  python3 zeichenbudget.py 6000 profiles/ --doppelte   # also show duplicate lines
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402


def dateien(args):
    for a in args:
        if os.path.isdir(a):
            for f in sorted(os.listdir(a)):
                if f.endswith((".md", ".txt")):
                    yield os.path.join(a, f)
        elif os.path.isfile(a):
            yield a


def main(argv):
    if len(argv) < 2 or not argv[0].isdigit():
        print(t(__doc__, HELP_EN))
        return 1
    budget = int(argv[0])
    doppelt = "--doppelte" in argv
    ueber = 0
    for p in dateien([a for a in argv[1:] if not a.startswith("--")]):
        s = open(p, encoding="utf-8", errors="replace").read()
        n = len(s.replace("\r", "").replace("\n", ""))
        flag = t("ÜBER BUDGET", "OVER BUDGET") if n > budget else "ok"
        ueber += n > budget
        print("%7d  %-12s %s" % (n, flag, p))
        if doppelt:
            c = Counter(l.strip() for l in s.split("\n") if len(l.strip()) > 20)
            for l, k in c.items():
                if k > 1:
                    print("         %dx %s" % (k, l[:100]))
    return 1 if ueber else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
