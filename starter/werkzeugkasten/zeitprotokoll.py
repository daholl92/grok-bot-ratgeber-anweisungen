# -*- coding: utf-8 -*-
"""zeitprotokoll.py - Geschätzte und tatsächliche Dauer festhalten, Vergleichswerte finden.

Bots schätzen Dauern schlecht, solange sie keine Vergleichswerte haben
(Band 1, Kapitel 10). Dieses Werkzeug schreibt je Auftrag eine Zeile mit
Schätzung (ETA) und tatsächlicher Dauer (IST) und sucht vor der nächsten
Schätzung ähnliche Aufträge heraus - ohne dass ein Bot das ganze Protokoll liest.

  python3 zeitprotokoll.py start "Typografie Kapitel 1-5" 30     # Schätzung in Minuten
  python3 zeitprotokoll.py ende  "Typografie Kapitel 1-5"         # tatsächliche Dauer wird berechnet
  python3 zeitprotokoll.py vergleich "Typografie"                  # ähnliche Aufträge, Mittelwerte
Datei: STARTER_DIR/zeitprotokoll.tsv (Spalten: start, ende, auftrag, eta_min, ist_min)
"""
HELP_EN = """
zeitprotokoll.py - Record estimated and actual duration, find comparison values.

Bots estimate durations badly as long as they have no comparison values
(Book 1, Chapter 10). For each job this tool writes one line with the
estimate (ETA) and the actual duration (IST) and, before the next
estimate, picks out similar jobs, without a bot reading the whole log.

  python3 zeitprotokoll.py start "Typography chapters 1-5" 30     # estimate in minutes
  python3 zeitprotokoll.py ende  "Typography chapters 1-5"         # actual duration is calculated
  python3 zeitprotokoll.py vergleich "Typography"                  # similar jobs, averages
File: STARTER_DIR/zeitprotokoll.tsv (columns: start, ende, auftrag, eta_min, ist_min)
"""
import csv
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir  # noqa: E402

F = os.path.join(data_dir(), "zeitprotokoll.tsv")
COLS = ["start", "ende", "auftrag", "eta_min", "ist_min"]


def lesen():
    if not os.path.exists(F):
        return []
    return list(csv.DictReader(open(F, encoding="utf-8"), delimiter="\t"))


def schreiben(rows):
    with open(F, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def main(argv):
    if len(argv) < 2:
        print(t(__doc__, HELP_EN))
        return 1
    cmd, name = argv[0], argv[1]
    rows = lesen()
    jetzt = datetime.now().astimezone().isoformat(timespec="minutes")
    if cmd == "start":
        eta = argv[2] if len(argv) > 2 else ""
        rows.append({"start": jetzt, "ende": "", "auftrag": name, "eta_min": eta, "ist_min": ""})
        schreiben(rows)
        print(t("Start notiert: %s (ETA %s Min.)" % (name, eta or "?"), "Start logged: %s (ETA %s min)" % (name, eta or "?")))
    elif cmd == "ende":
        offen = [r for r in rows if r["auftrag"] == name and not r["ende"]]
        if not offen:
            print(t("Kein offener Auftrag „%s“." % name, "No open job \"%s\"." % name))
            return 1
        r = offen[-1]
        s = datetime.fromisoformat(r["start"])
        ist = round((datetime.now().astimezone() - s).total_seconds() / 60)
        r["ende"], r["ist_min"] = jetzt, str(ist)
        schreiben(rows)
        print(t("Fertig: %s, ETA %s Min., IST %d Min." % (name, r["eta_min"] or "?", ist),
                "Done: %s, ETA %s min, actual %d min" % (name, r["eta_min"] or "?", ist)))
    elif cmd == "vergleich":
        w = [x for x in name.lower().split() if len(x) > 2]
        hits = [r for r in rows if r["ist_min"] and any(x in r["auftrag"].lower() for x in w)]
        if not hits:
            print(t("Keine Vergleichswerte. Schätzung ohne Vergleich kennzeichnen.", "No comparable jobs. Mark the estimate as having no comparison value."))
            return 0
        for r in hits[-10:]:
            print("%s  ETA %s  IST %s  %s" % (r["start"][:16], r["eta_min"] or "?", r["ist_min"], r["auftrag"]))
        ist = [int(r["ist_min"]) for r in hits]
        print(t("Mittel IST: %d Min. (%d Aufträge)" % (sum(ist) / len(ist), len(ist)),
                "Mean actual: %d min (%d jobs)" % (sum(ist) / len(ist), len(ist))))
    else:
        print(t(__doc__, HELP_EN))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
