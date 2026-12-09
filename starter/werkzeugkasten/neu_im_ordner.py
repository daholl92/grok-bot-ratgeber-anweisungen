# -*- coding: utf-8 -*-
"""neu_im_ordner.py - Beantwortet ohne Sprachmodell: Ist im Ordner etwas Neues oder Geändertes?

Das Beispiel aus Band 2, Abschnitt 5.7: Statt einer Routine, die alle paar
Minuten einen Bot fragt, ob eine neue Datei da ist, prüft dieses Skript.
Es merkt sich Name, Größe und Aenderungszeit jeder Datei.

  python3 neu_im_ordner.py <ordner>            # Probemodus: schreibt nur "Ja"/"Nein" ins Protokoll
  python3 neu_im_ordner.py <ordner> --wecken   # nach der Probezeit: bei "Ja" wecken (wie waechter_klein.py)
Ausgabe: die neuen/geänderten Dateien. Exit 2 = etwas Neues (für Routinen ohne Webhook).
"""
HELP_EN = """
neu_im_ordner.py - Answers without a language model: is there anything new or changed in the folder?

The example from Volume 2, 5.7: instead of a routine that asks a bot every few
minutes whether a new file is there, this script checks.
It remembers the name, size and modification time of every file.

  python3 neu_im_ordner.py <folder>            # dry run: only writes "Yes"/"No" to the log
  python3 neu_im_ordner.py <folder> --wecken   # after the trial period: wake on "Yes" (like waechter_klein.py)
Output: the new/changed files. Exit 2 = something new (for routines without a webhook).
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir, now_iso  # noqa: E402


def main(argv):
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    ordner = os.path.abspath(argv[0])
    key = hashlib.sha1(ordner.encode()).hexdigest()[:10]
    mpf = os.path.join(data_dir("ordner-waechter"), key + ".json")
    try:
        alt = json.load(open(mpf, encoding="utf-8"))
    except (OSError, ValueError):
        alt = None
    jetzt = {}
    for root, _, files in os.walk(ordner):
        for f in files:
            p = os.path.join(root, f)
            try:
                s = os.stat(p)
            except OSError:
                continue
            jetzt[os.path.relpath(p, ordner)] = [s.st_size, int(s.st_mtime)]
    neu = [] if alt is None else [k for k, v in sorted(jetzt.items()) if alt.get(k) != v]
    json.dump(jetzt, open(mpf, "w", encoding="utf-8"))
    log = os.path.join(data_dir("ordner-waechter"), "protokoll.log")
    with open(log, "a", encoding="utf-8") as f:
        f.write("%s %s %s %s\n" % (now_iso(), ordner, t("Ja" if neu else "Nein", "Yes" if neu else "No"), len(neu)))
    if alt is None:
        print(t("Erster Lauf: Stand gemerkt (%d Dateien)." % len(jetzt), "First run: state saved (%d files)." % len(jetzt)))
        return 0
    for k in neu:
        print(k)
    if not neu:
        print(t("Nein", "No"))
        return 0
    if "--wecken" in argv:
        import waechter_klein
        return waechter_klein.wecken(t("Neu in %s: %s" % (os.path.basename(ordner), ", ".join(neu[:5])),
                                       "New in %s: %s" % (os.path.basename(ordner), ", ".join(neu[:5]))))
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
