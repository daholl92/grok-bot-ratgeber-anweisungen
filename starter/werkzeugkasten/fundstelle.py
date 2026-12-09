# -*- coding: utf-8 -*-
"""fundstelle.py - Suchen statt lesen: Treffer mit Zeilennummer und kurzem Kontext.

Statt ein langes Dokument ganz zu lesen, sucht der Bot gezielt nach einem
Muster und liest nur die Fundstellen. Funktioniert mit Text- und
Markdown-Dateien und mit ganzen Ordnern.

  python3 fundstelle.py "Frist|Termin" vertrag.txt
  python3 fundstelle.py "Gültig" ordner/ --kontext 1 --max 20
Optionen: --kontext N (Zeilen davor/danach, Standard 0), --max N (Standard 50),
--gross (Gross-/Kleinschreibung beachten).
"""
HELP_EN = """
fundstelle.py - Search instead of reading: hits with line number and short context.

Instead of reading a long document in full, the bot searches for a
pattern and reads only the hits. Works with text and
Markdown files and with whole folders.

  python3 fundstelle.py "deadline|date" contract.txt
  python3 fundstelle.py "valid" folder/ --kontext 1 --max 20
Options: --kontext N (lines before/after, default 0), --max N (default 50),
--gross (case-sensitive).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

ENDUNGEN = (".txt", ".md", ".csv", ".tsv", ".json", ".log", ".html", ".py")


def dateien(ziel):
    if os.path.isdir(ziel):
        for root, _, files in os.walk(ziel):
            for f in sorted(files):
                if f.lower().endswith(ENDUNGEN):
                    yield os.path.join(root, f)
    else:
        yield ziel


def main(argv):
    if len(argv) < 2:
        print(t(__doc__, HELP_EN))
        return 1
    kontext, maxi, flags = 0, 50, re.I
    rest = []
    i = 0
    while i < len(argv):
        if argv[i] == "--kontext":
            kontext = int(argv[i + 1]); i += 2; continue
        if argv[i] == "--max":
            maxi = int(argv[i + 1]); i += 2; continue
        if argv[i] == "--gross":
            flags = 0; i += 1; continue
        rest.append(argv[i]); i += 1
    pat = re.compile(rest[0], flags)
    if not os.path.exists(rest[1]):
        print(t("Datei nicht gefunden: %s" % rest[1], "File not found: %s" % rest[1]), file=sys.stderr)
        return 2
    n = 0
    for pfad in dateien(rest[1]):
        lines = open(pfad, encoding="utf-8", errors="replace").read().split("\n")
        for k, l in enumerate(lines):
            if pat.search(l):
                n += 1
                if n > maxi:
                    print(t("… weitere Treffer abgeschnitten (--max erhöhen).", "… more matches cut off (raise --max)."))
                    return 0
                lo, hi = max(0, k - kontext), min(len(lines), k + kontext + 1)
                for j in range(lo, hi):
                    mark = ">" if j == k else " "
                    print("%s%s:%d: %s" % (mark, pfad, j + 1, lines[j][:300]))
                if kontext:
                    print("--")
    print(t("%d Treffer." % n, "%d matches." % n), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
