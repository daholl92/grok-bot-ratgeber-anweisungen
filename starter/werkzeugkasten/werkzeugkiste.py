# -*- coding: utf-8 -*-
"""werkzeugkiste.py - Verzeichnis aller Werkzeuge mit Erprobungsprotokoll (Band 2, 6.1, 6.5, 9.3).

Ein Skript, das ein Bot gebaut hat, soll nicht vergessen und beim nächsten
Mal neu gebaut werden. Die Werkzeugkiste hält fest, welche Werkzeuge es gibt,
wofür, und wie oft sie fehlerfrei liefen. Nach drei unabhängig geprüften
fehlerfreien Läufen gilt ein Werkzeug als bewährt. Fehler stehen mit der
Reparatur in einer Zeile (Fehlerlog).

  python3 werkzeugkiste.py neu <name> "<zweck>" "<aufruf>"
  python3 werkzeugkiste.py lauf <name> ok|fehler ["<notiz/reparatur>"]
  python3 werkzeugkiste.py liste                 # alle Werkzeuge, Stand, Zahl der Laeufe
  python3 werkzeugkiste.py suche "<stichwort>"   # vor jedem Neubau: gibt es schon etwas?
Datei: daten/werkzeugkiste.json und daten/werkzeug-erprobung.log
"""
HELP_EN = """
werkzeugkiste.py - Directory of all tools with a trial log (Volume 2, 6.1, 6.5, 9.3).

A script a bot has built should not be forgotten and rebuilt the
next time. The tool directory records which tools exist,
what they are for, and how often they ran without errors. After three independently checked
error-free runs a tool counts as proven. Errors are noted with the
fix in one line (error log).

  python3 werkzeugkiste.py neu <name> "<purpose>" "<call>"
  python3 werkzeugkiste.py lauf <name> ok|fehler ["<note/fix>"]
  python3 werkzeugkiste.py liste                 # all tools, status, number of runs
  python3 werkzeugkiste.py suche "<keyword>"     # before building anything new: does it already exist?
File: daten/werkzeugkiste.json and daten/werkzeug-erprobung.log
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir, now_iso  # noqa: E402

F = os.path.join(data_dir(), "werkzeugkiste.json")
LOG = os.path.join(data_dir(), "werkzeug-erprobung.log")
BEWAEHRT = 3


def load():
    try:
        return json.load(open(F, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(d):
    json.dump(d, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def stand(w):
    return t("bewährt", "proven") if w["ok"] >= BEWAEHRT else t("in Erprobung", "on trial")


def main(argv):
    d = load()
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    c = argv[0]
    if c == "neu" and len(argv) >= 4:
        d[argv[1]] = {"zweck": argv[2], "aufruf": argv[3], "ok": 0, "fehler": 0, "seit": now_iso()}
        save(d)
        print(t("Eingetragen: ", "Registered: ") + argv[1])
    elif c == "lauf" and len(argv) >= 3:
        w = d.get(argv[1])
        if not w:
            print(t("Unbekanntes Werkzeug: ", "Unknown tool: ") + argv[1])
            return 1
        if argv[2] == "ok":
            w["ok"] += 1
        else:
            w["fehler"] += 1
            w["ok"] = 0  # nach einem Fehler beginnt die Erprobung neu
        save(d)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("%s | %s | %s | %s\n" % (now_iso(), argv[1], argv[2], argv[3] if len(argv) > 3 else ""))
        print("%s: %s (%d ok)" % (argv[1], stand(w), w["ok"]))
    elif c == "liste":
        for n, w in sorted(d.items()):
            print("%-22s %-14s ok=%d fehler=%d  %s" % (n, stand(w), w["ok"], w["fehler"], w["zweck"]))
    elif c == "suche" and len(argv) >= 2:
        q = argv[1].lower()
        hits = [(n, w) for n, w in d.items() if q in n.lower() or q in w["zweck"].lower()]
        for n, w in hits:
            print("%s: %s  →  %s" % (n, w["zweck"], w["aufruf"]))
        if not hits:
            print(t("Nichts gefunden. Erst im Internet nach fertigen Werkzeugen suchen, dann bauen.",
                    "Nothing found. Search the web for existing tools first, then build."))
    else:
        print(t(__doc__, HELP_EN))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
