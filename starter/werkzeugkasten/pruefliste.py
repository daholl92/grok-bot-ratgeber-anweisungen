# -*- coding: utf-8 -*-
"""pruefliste.py - Bereits geprüfte Stellen merken und nur Neues prüfen lassen.

Ein Bot, der ein Dokument zum zweiten Mal prüft, liest sonst alles noch einmal.
Diese Prüfliste merkt sich je Absatz einen Fingerabdruck (SHA-256). Beim
nächsten Durchgang gibt "neu" nur die Absätze aus, die neu sind oder sich
geändert haben. Das spart beim zweiten Durchgang den größten Teil des Lesens.

Die Liste liegt NICHT neben dem Dokument, sondern im Datenordner
(daten/prueflisten/<name>.geprueft.json bzw. STARTER_DIR/prueflisten).

  python3 pruefliste.py neu   text.txt            # Absätze, die noch zu prüfen sind (mit Nummer)
  python3 pruefliste.py merken text.txt [Nr ...]  # Absätze als geprüft merken (ohne Nr: alle)
  python3 pruefliste.py stand text.txt            # Zahlen: gesamt, geprüft, offen
Eingabe: Textdatei, Absätze durch Leerzeilen getrennt (Word-Dateien vorher
als Text speichern lassen). "-" liest von stdin.
"""
HELP_EN = """
pruefliste.py - Remember places already checked and have only new ones checked.

A bot that checks a document a second time would otherwise read everything again.
This checklist remembers a fingerprint (SHA-256) for each paragraph. On the
next pass, "neu" outputs only the paragraphs that are new or have
changed. On the second pass this saves most of the reading.

The list is NOT stored next to the document, but in the data folder
(daten/prueflisten/<name>.geprueft.json or STARTER_DIR/prueflisten).

  python3 pruefliste.py neu   text.txt            # paragraphs still to be checked (with number)
  python3 pruefliste.py merken text.txt [no. ...] # mark paragraphs as checked (without no.: all)
  python3 pruefliste.py stand text.txt            # numbers: total, checked, open
Input: text file, paragraphs separated by blank lines (have Word files saved
as text first). "-" reads from standard input.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir, now_iso  # noqa: E402


def absaetze(pfad):
    raw = sys.stdin.read() if pfad == "-" else open(pfad, encoding="utf-8", errors="replace").read()
    teile = [" ".join(b.split()) for b in raw.replace("\r\n", "\n").split("\n\n")]
    return [b for b in teile if b]


def fp(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def liste_pfad(pfad):
    name = "stdin" if pfad == "-" else os.path.basename(pfad)
    return os.path.join(data_dir("prueflisten"), name + ".geprueft.json")


def main(argv):
    if len(argv) < 2 or argv[0] not in ("neu", "merken", "stand"):
        print(t(__doc__, HELP_EN))
        return 1
    cmd, pfad = argv[0], argv[1]
    abs_ = absaetze(pfad)
    lp = liste_pfad(pfad)
    try:
        mem = json.load(open(lp, encoding="utf-8"))
    except (OSError, ValueError):
        mem = {"geprueft": {}}
    g = mem["geprueft"]
    if cmd == "neu":
        n = 0
        for i, a in enumerate(abs_, 1):
            if fp(a) not in g:
                print("[%d] %s" % (i, a))
                n += 1
        print(t("-- %d von %d Absätzen zu prüfen." % (n, len(abs_)), "-- %d of %d paragraphs to check." % (n, len(abs_))), file=sys.stderr)
    elif cmd == "merken":
        nrs = {int(x) for x in argv[2:]} if len(argv) > 2 else set(range(1, len(abs_) + 1))
        for i, a in enumerate(abs_, 1):
            if i in nrs:
                g[fp(a)] = now_iso()
        json.dump(mem, open(lp, "w", encoding="utf-8"), indent=1)
        print(t("%d Absätze als geprüft gemerkt: %s" % (len(nrs), lp), "%d paragraphs marked as checked: %s" % (len(nrs), lp)))
    else:
        done = sum(1 for a in abs_ if fp(a) in g)
        print(t("gesamt %d, geprüft %d, offen %d" % (len(abs_), done, len(abs_) - done),
                "total %d, checked %d, open %d" % (len(abs_), done, len(abs_) - done)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
