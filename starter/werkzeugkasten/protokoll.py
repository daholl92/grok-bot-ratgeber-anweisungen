# -*- coding: utf-8 -*-
"""protokoll.py - Gemeinsames Textprotokoll aller Bots (eine Zeile je Ereignis) mit Archiv.

Statt sich gegenseitig anzuschreiben, schreiben Bots eine Zeile in die Datei
ihres Bereichs (Band 2, Abschnitt 2.6). Format:
  Zeit | Bot | Auftrag | Art | Stand % | Ergebnis kurz und Dateipfad
Art: START, FORTSCHRITT, FERTIG, FRAGE, FEHLER. Stand nur bei belegter Arbeit, sonst "–".
Ordner: PROTOKOLL_DIR (Standard: daten/protokoll/), je Bereich <bereich>.txt, Archiv in archiv/.

  python3 protokoll.py schreiben <bereich> <bot> "<auftrag>" <ART> <stand|-> "<ergebnis>"
  python3 protokoll.py neu [<bereich>]          # nur Zeilen seit dem letzten "neu" (eigene Lesemarke)
  python3 protokoll.py auftrag "<auftrag>"      # alle Zeilen zu einem Auftrag, auch aus dem Archiv
  python3 protokoll.py archivieren [Tage]       # erledigte Aufträge (FERTIG) älter als N Tage (Standard 7) ins Archiv
Gelöscht wird nie etwas: Das Archiv ist das Langzeitprotokoll.
"""
HELP_EN = """
protokoll.py - Shared text log of all bots (one line per event) with archive.

Instead of messaging each other, bots write one line into the file
of their area (Volume 2, 2.6). Format:
  time | bot | job | type | status % | short result and file path
Type: START, FORTSCHRITT (progress), FERTIG (done), FRAGE (question), FEHLER (error). Status only for proven work, otherwise "-".
Folder: PROTOKOLL_DIR (default: daten/protokoll/), one <area>.txt per area, archive in archiv/.

  python3 protokoll.py schreiben <area> <bot> "<job>" <TYPE> <status|-> "<result>"
  python3 protokoll.py neu [<area>]             # only lines since the last "neu" (own read mark)
  python3 protokoll.py auftrag "<job>"          # all lines for one job, also from the archive
  python3 protokoll.py archivieren [days]       # finished jobs (FERTIG) older than N days (default 7) to the archive
Nothing is ever deleted: the archive is the long-term log.
"""
import json
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir  # noqa: E402

ARTEN = ("START", "FORTSCHRITT", "FERTIG", "FRAGE", "FEHLER")


def pdir():
    d = os.environ.get("PROTOKOLL_DIR") or data_dir("protokoll")
    os.makedirs(os.path.join(d, "archiv"), exist_ok=True)
    return d


def bereiche():
    return sorted(f[:-4] for f in os.listdir(pdir()) if f.endswith(".txt"))


def zeilen(pfad):
    if not os.path.exists(pfad):
        return []
    return [l.rstrip("\n") for l in open(pfad, encoding="utf-8", errors="replace") if l.strip()]


def feld(l, i):
    p = [x.strip() for x in l.split("|")]
    return p[i] if len(p) > i else ""


def main(argv):
    if not argv:
        print(t(__doc__, HELP_EN))
        return 1
    cmd = argv[0]
    if cmd == "schreiben":
        if len(argv) < 7:
            print(t(__doc__, HELP_EN))
            return 1
        _, bereich, bot, auftrag, art, stand, erg = argv[:7]
        art = art.upper()
        if art not in ARTEN:
            print(t("Art muss eine von %s sein." % ", ".join(ARTEN), "Type must be one of %s." % ", ".join(ARTEN)))
            return 1
        stand = "–" if stand in ("-", "", "–") else stand
        if "\n" in erg or len(erg) > 300:
            print(t("Eine Zeile, höchstens 300 Zeichen.", "One line, at most 300 characters."))
            return 1
        z = "%s | %s | %s | %s | %s | %s" % (datetime.now().strftime("%d.%m. %H:%M"), bot, auftrag, art, stand, erg)
        ziel = os.path.join(pdir(), bereich + ".txt")
        if not os.path.exists(ziel):
            # Gibt es schon ein Protokoll desselben Bereichs in anderem Format (z. B. .log)?
            fremde = [f for f in os.listdir(pdir())
                      if f.lower().startswith(bereich.lower() + ".") and not f.lower().endswith(".txt")]
            if fremde:
                print(t(
                    "WARNUNG: Im Ordner liegt schon " + ", ".join(fremde) + " (anderes Format). Die Datei bleibt unverändert,\n"
                    "  neue Zeilen kommen in " + bereich + ".txt. Zum Zusammenführen: alte Zeilen ins Format\n"
                    "  Zeit | Bot | Auftrag | Art | Stand % | Ergebnis bringen und an " + bereich + ".txt anhängen.\n"
                    "  Die alte Datei erst weglegen, wenn alles übernommen ist.",
                    "WARNING: The folder already has " + ", ".join(fremde) + " (other format). That file stays unchanged,\n"
                    "  new lines go to " + bereich + ".txt. To merge: bring the old lines into the format\n"
                    "  time | bot | task | type | percent | result and append them to " + bereich + ".txt.\n"
                    "  Set the old file aside only when everything has been taken over.",
                ), file=sys.stderr)
        with open(ziel, "a", encoding="utf-8") as f:
            f.write(z + "\n")
        print(z)
        return 0
    if cmd == "neu":
        mk = os.path.join(pdir(), ".lesemarken.json")
        try:
            m = json.load(open(mk, encoding="utf-8"))
        except (OSError, ValueError):
            m = {}
        wahl = argv[1:] or bereiche()
        n = 0
        for b in wahl:
            zs = zeilen(os.path.join(pdir(), b + ".txt"))
            ab = m.get(b, 0) if m.get(b, 0) <= len(zs) else 0
            for l in zs[ab:]:
                print("%s: %s" % (b, l))
                n += 1
            m[b] = len(zs)
        json.dump(m, open(mk, "w", encoding="utf-8"))
        print(t("1 neue Zeile." if n == 1 else "%d neue Zeilen." % n, "1 new line." if n == 1 else "%d new lines." % n), file=sys.stderr)
        return 0
    if cmd == "auftrag":
        q = argv[1].lower()
        for root in (pdir(), os.path.join(pdir(), "archiv")):
            for f in sorted(os.listdir(root)):
                if f.endswith(".txt"):
                    for l in zeilen(os.path.join(root, f)):
                        if feld(l, 2).lower() == q or q in feld(l, 2).lower():
                            print("%s: %s" % (f[:-4], l))
        return 0
    if cmd == "archivieren":
        tage = int(argv[1]) if len(argv) > 1 else 7
        grenze = datetime.now() - timedelta(days=tage)
        jahr = datetime.now().year
        bewegt = 0
        for b in bereiche():
            pf = os.path.join(pdir(), b + ".txt")
            zs = zeilen(pf)
            fertig = {}
            for l in zs:
                if feld(l, 3) == "FERTIG":
                    try:
                        d = datetime.strptime("%s %d" % (feld(l, 0), jahr), "%d.%m. %H:%M %Y")
                        if d > datetime.now():
                            d = d.replace(year=jahr - 1)
                        fertig[feld(l, 2)] = d
                    except ValueError:
                        pass
            alt = {a for a, d in fertig.items() if d < grenze}
            raus = [l for l in zs if feld(l, 2) in alt]
            bleibt = [l for l in zs if feld(l, 2) not in alt]
            if raus:
                ziel = os.path.join(pdir(), "archiv", "%s-%s.txt" % (b, datetime.now().strftime("%Y-%m")))
                with open(ziel, "a", encoding="utf-8") as f:
                    f.write("\n".join(raus) + "\n")
                tmp = pf + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    f.write("\n".join(bleibt) + ("\n" if bleibt else ""))
                os.replace(tmp, pf)
                mk = os.path.join(pdir(), ".lesemarken.json")
                try:
                    m = json.load(open(mk, encoding="utf-8")); m[b] = len(bleibt); json.dump(m, open(mk, "w", encoding="utf-8"))
                except (OSError, ValueError):
                    pass
                bewegt += len(raus)
        print(t("%d Zeilen ins Archiv verschoben." % bewegt, "%d lines moved to the archive." % bewegt))
        return 0
    print(t(__doc__, HELP_EN))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
