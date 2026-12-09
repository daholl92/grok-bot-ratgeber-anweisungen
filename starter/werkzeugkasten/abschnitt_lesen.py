# -*- coding: utf-8 -*-
"""abschnitt_lesen.py - Nur den gebrauchten Abschnitt einer Markdown-Datei lesen.

Skills und Regeldateien werden mit der Zeit lang. Ein Bot, der nur eine
Regel braucht, soll nicht die ganze Datei lesen. Dieses Werkzeug zeigt
das Inhaltsverzeichnis (nur Überschriften) oder genau einen Abschnitt.
Es ändert nichts an der Datei.

  python3 abschnitt_lesen.py SKILL.md                 # Überschriften mit Nummer und Zeilenzahl
  python3 abschnitt_lesen.py SKILL.md "Regeln"        # Abschnitt, dessen Überschrift "Regeln" enthält
  python3 abschnitt_lesen.py SKILL.md 3               # Abschnitt Nr. 3
"""
HELP_EN = """
abschnitt_lesen.py - Read only the section of a Markdown file you need.

Skills and rule files grow long over time. A bot that needs only one
rule should not read the whole file. This tool shows the table of
contents (headings only) or exactly one section. It does not change the file.

  python3 abschnitt_lesen.py SKILL.md                 # headings with number and line count
  python3 abschnitt_lesen.py SKILL.md "Rules"         # section whose heading contains "Rules"
  python3 abschnitt_lesen.py SKILL.md 3               # section no. 3
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

H = re.compile(r"^(#{1,6})\s+(.*)$")


def gliederung(lines):
    out, fence = [], False
    for i, l in enumerate(lines):
        if l.strip().startswith("```"):
            fence = not fence
        m = None if fence else H.match(l)
        if m:
            out.append((i, len(m.group(1)), m.group(2).strip()))
    return out


def main(argv):
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    lines = open(argv[0], encoding="utf-8", errors="replace").read().split("\n")
    g = gliederung(lines)
    if len(argv) == 1:
        for n, (i, lvl, title) in enumerate(g, 1):
            end = next((j for j, l2, _ in g[n:] if l2 <= lvl), len(lines))
            print("%3d  %s%s  (%d %s)" % (n, "  " * (lvl - 1), title, end - i, t("Zeilen", "lines")))
        return 0
    q = argv[1]
    if q.isdigit():
        idx = int(q) - 1
    else:
        hits = [n for n, (_, _, title) in enumerate(g) if q.lower() in title.lower()]
        if len(hits) != 1:
            print(t("%d Treffer für „%s“. Bitte genauer angeben:" % (len(hits), q), "%d matches for \"%s\". Please be more specific:" % (len(hits), q)))
            for n in hits:
                print("  %d %s" % (n + 1, g[n][2]))
            return 1
        idx = hits[0]
    if not 0 <= idx < len(g):
        print(t("Kein Abschnitt Nr. %s." % q, "No section no. %s." % q))
        return 1
    i, lvl, _ = g[idx]
    end = next((j for j, l2, _ in g[idx + 1:] if l2 <= lvl), len(lines))
    print("\n".join(lines[i:end]).rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
