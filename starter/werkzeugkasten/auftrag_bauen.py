# -*- coding: utf-8 -*-
"""auftrag_bauen.py - Auftrag aus festen Bausteinen zusammensetzen.

Ein guter Auftrag hat fünf Teile: Ziel, Kontext, Grenzen, Erfolgskriterium,
Meldung (Band 1, Kapitel 4). Statt jedes Mal alles neu zu schreiben (und
dabei etwas zu vergessen), setzt dieses Werkzeug den Pflichtteil aus
Vorlagen zusammen. Fehlende Teile werden gemeldet. Der fertige Text kann
direkt an einen Bot gehen.

  python3 auftrag_bauen.py --ziel "..." --kontext "..." --grenzen "..." \
        --erfolg "..." [--meldung "..."] [--bausteine meldepflicht,keine-mails]
  python3 auftrag_bauen.py --liste        # verfügbare Bausteine

Eigene Bausteine: Textdateien in STARTER_DIR/bausteine/<name>.txt.
"""
HELP_EN = """
auftrag_bauen.py - Build a job from fixed building blocks.

A good job has five parts: goal, context, limits, success criterion,
report (Book 1, Chapter 4). Instead of rewriting everything each time (and
forgetting something), this tool puts the mandatory part together from
templates. Missing parts are reported. The finished text can go straight to a bot.

  python3 auftrag_bauen.py --ziel "..." --kontext "..." --grenzen "..."         --erfolg "..." [--meldung "..."] [--bausteine meldepflicht,keine-mails]
  python3 auftrag_bauen.py --liste        # available building blocks

Your own building blocks: text files in STARTER_DIR/bausteine/<name>.txt.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir, LANG  # noqa: E402

STANDARD = {
    "de": {
        "meldung": "Melde dich mit einer Zeile, wenn du anfängst (mit geschätzter Dauer), und mit einer Zeile, wenn du fertig bist (Datei und Ergebnis).",
        "meldepflicht": "Schreib Start, Fortschritt und Ende als je eine Zeile ins gemeinsame Postfach, nicht als lange Nachricht.",
        "keine-mails": "Du verschickst nichts. Nachrichten an andere bereitest du nur als Entwurf vor.",
        "original-schuetzen": "Überschreibe nie das Original. Jede Bearbeitung ist eine neue Version.",
        "unsicher": "Wenn du unsicher bist, setz die wahrscheinlichste Lösung um und markiere sie mit „UNSICHER:“.",
        "sparsam-lesen": "Lies nur, was du brauchst: erst suchen (fundstelle.py), dann gezielt lesen; bei Skills nur den nötigen Abschnitt (abschnitt_lesen.py).",
    },
    "en": {
        "meldung": "Report with one line when you start (with an estimated duration) and one line when you finish (file and result).",
        "meldepflicht": "Write start, progress and finish as one line each into the shared mailbox, not as a long message.",
        "keine-mails": "You never send anything. You only draft messages to others.",
        "original-schuetzen": "Never overwrite the original. Every edit is a new version.",
        "unsicher": "If you are unsure, apply the most likely solution and mark it with \"UNSICHER:\" (German for 'unsure', kept as fixed marker).",
        "sparsam-lesen": "Read only what you need: search first (fundstelle.py), then read selectively; in skills read only the needed section (abschnitt_lesen.py).",
    },
}


def kurz(v, n):
    """Kürzt nur an einer Wortgrenze und hängt dann „…“ an."""
    if len(v) <= n:
        return v
    cut = v[:n - 1]
    i = cut.rfind(" ")
    if i > 0:
        cut = cut[:i]
    return cut.rstrip(" ,;:") + " …"


def bausteine():
    b = dict(STANDARD["en" if LANG == "en" else "de"])
    d = data_dir("bausteine")
    for f in os.listdir(d):
        if f.endswith(".txt"):
            b[f[:-4]] = open(os.path.join(d, f), encoding="utf-8").read().strip()
    return b


def main(argv):
    ap = argparse.ArgumentParser(description=t("Auftrag bauen", "Build a job"))
    for k in ("ziel", "kontext", "grenzen", "erfolg", "meldung"):
        ap.add_argument("--" + k)
    ap.add_argument("--bausteine", default="")
    ap.add_argument("--liste", action="store_true")
    a = ap.parse_args(argv)
    b = bausteine()
    if a.liste:
        for k, v in sorted(b.items()):
            print("%-20s %s" % (k, kurz(v, 90)))
        return 0
    lab = [("ziel", t("Ziel", "Goal")), ("kontext", t("Kontext", "Context")), ("grenzen", t("Grenzen", "Limits")),
           ("erfolg", t("Erfolgskriterium", "Success criterion")), ("meldung", t("Meldung", "Report"))]
    fehlt = [name for key, name in lab if key != "meldung" and not getattr(a, key)]
    teile = []
    for key, name in lab:
        val = getattr(a, key) or (b["meldung"] if key == "meldung" else None)
        if val:
            teile.append("%s: %s" % (name, val))
    for k in [x.strip() for x in a.bausteine.split(",") if x.strip()]:
        if k not in b:
            print(t("Unbekannter Baustein: ", "Unknown block: ") + k, file=sys.stderr)
            return 1
        teile.append(b[k])
    print("\n".join(teile))
    if fehlt:
        print(t("FEHLT: ", "MISSING: ") + ", ".join(fehlt), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
