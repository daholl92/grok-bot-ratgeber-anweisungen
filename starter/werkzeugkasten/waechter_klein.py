# -*- coding: utf-8 -*-
"""waechter_klein.py - Wächter ohne Sprachmodell (kostet keine Tokens).

Prüft bei jedem Aufruf, ob es einen Grund gibt, einen Bot zu wecken:
  1. HAENGT:  ein laufender Auftrag auf der Taskkarte hat seit STALE_MINUTES
              (Standard 10) keinen Fortschritt gemeldet. Wartende und
              angehaltene Aufträge zählen nicht.
  2. KARTE:   es sind Aufträge offen und seit KARTE_TAKT Minuten (Standard 10)
              wurde keine Karte zugestellt (status.py sent).
  3. NEU:     im Postfach-Ordner stehen neue Zeilen seit dem letzten Lauf.
  4. PROTOKOLL: im gemeinsamen Protokoll (protokoll.py, PROTOKOLL_DIR) steht
              eine neue Zeile mit FERTIG, FRAGE oder FEHLER. START und
              FORTSCHRITT wecken niemanden.
Je Grund gilt eine Sperrfrist (SPERRFRIST Minuten, Standard 10). Mehrere
Gründe gehen in EINEM Weckruf hinaus. Jeder Lauf schreibt ein Lebenszeichen
in waechter.log.

Wecken: Ist WAECHTER_WEBHOOK_URL gesetzt, schickt das Skript einen POST
(JSON {"text": ...}); ein Schlüssel kommt nur aus WAECHTER_WEBHOOK_SECRET
(Umgebungsvariable, nie in eine Datei schreiben). Sonst druckt es
"WECKEN: ..." und endet mit Exit-Code 2, damit eine Routine darauf reagieren kann.

Aufruf (alle paar Minuten, z. B. per cron oder Routine ohne Sprachmodell):
  STATUS_DIR=... POSTFACH_DIR=... python3 waechter_klein.py
  python3 waechter_klein.py --trocken   # nur anzeigen, nichts merken, nicht wecken
"""
HELP_EN = """
waechter_klein.py - Watchdog without a language model (costs no tokens).

On every call it checks whether there is a reason to wake a bot:
  1. HAENGT (stuck): a running job on the task card has reported no progress
              for STALE_MINUTES (default 10). Waiting and
              halted jobs do not count.
  2. KARTE (card):   jobs are open and no task card has been delivered
              for KARTE_TAKT minutes (default 10) (status.py sent).
  3. NEU (new):      the mailbox folder has new lines since the last run.
  4. PROTOKOLL (log): the shared log (protokoll.py, PROTOKOLL_DIR) has
              a new line with FERTIG, FRAGE or FEHLER. START and
              FORTSCHRITT wake nobody.
Each reason has a lock period (SPERRFRIST minutes, default 10). Several
reasons go out in ONE wake-up. Every run writes a heartbeat
to waechter.log.

Waking: if WAECHTER_WEBHOOK_URL is set, the script sends a POST
(JSON {"text": ...}); a key comes only from WAECHTER_WEBHOOK_SECRET
(environment variable, never write it into a file). Otherwise it prints
"WECKEN: ..." (wake) and ends with exit code 2 so a routine can react.

Call (every few minutes, e.g. via cron or a routine without a language model):
  STATUS_DIR=... POSTFACH_DIR=... python3 waechter_klein.py
  python3 waechter_klein.py --trocken   # only show, remember nothing, do not wake
"""
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import t, data_dir, now_iso  # noqa: E402

STATUS_DIR = os.environ.get("STATUS_DIR") or os.path.dirname(os.path.abspath(__file__))
POSTFACH_DIR = os.environ.get("POSTFACH_DIR") or os.path.join(STATUS_DIR, "postfaecher")
STALE = int(os.environ.get("STALE_MINUTES") or 10)
TAKT = int(os.environ.get("KARTE_TAKT") or 10)
SPERR = int(os.environ.get("SPERRFRIST") or 10)
STATE = os.path.join(STATUS_DIR, "waechter-state.json")
LOG = os.path.join(STATUS_DIR, "waechter.log")


def load(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def last_progress(name):
    """Letzte Zeile zu diesem Auftrag in status.log (Format von status.py)."""
    p = os.path.join(STATUS_DIR, "status.log")
    last = None
    pat = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) (\w+) (.+)$")
    try:
        for line in open(p, encoding="utf-8", errors="replace"):
            m = pat.match(line.rstrip("\n"))
            if m and (m.group(3) == name or m.group(3).startswith(name + " ") or ('"%s"' % name) in m.group(3)):
                last = time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
    except OSError:
        pass
    return last


def gruende(now, mem):
    out = []
    st = load(os.path.join(STATUS_DIR, "karte-state.json"), {})
    rows = st.get("rows", {})
    ruhig = set(st.get("waiting", {})) | set(st.get("paused", {})) | set(st.get("halt", []))
    aktiv = [n for n in rows if n not in ruhig]
    for n in aktiv:
        lp = last_progress(n)
        if lp and now - lp > STALE * 60:
            out.append(("HAENGT:" + n, t("Auftrag „%s“ ohne Fortschritt seit %d Min." % (n, (now - lp) // 60),
                                         "Job \"%s\" without progress for %d min." % (n, (now - lp) // 60))))
    if rows:
        sent = os.path.join(STATUS_DIR, "letzte_karte.txt")
        last = os.path.getmtime(sent) if os.path.exists(sent) else 0
        if now - last > TAKT * 60:
            out.append(("KARTE", t("Taskkarte fällig (%d offen)." % len(rows), "Task card due (%d open)." % len(rows))))
    marks = mem.setdefault("lesemarke", {})
    if os.path.isdir(POSTFACH_DIR):
        for fn in sorted(os.listdir(POSTFACH_DIR)):
            if not fn.endswith(".md"):
                continue
            size = os.path.getsize(os.path.join(POSTFACH_DIR, fn))
            if size > marks.get(fn, 0):
                out.append(("NEU:" + fn, t("Neue Zeilen in %s." % fn, "New lines in %s." % fn)))
            marks[fn] = size
    pd = os.environ.get("PROTOKOLL_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten", "protokoll")
    pm = mem.setdefault("protokoll", {})
    if os.path.isdir(pd):
        for fn in sorted(os.listdir(pd)):
            if not fn.endswith(".txt"):
                continue
            lines = open(os.path.join(pd, fn), encoding="utf-8", errors="replace").read().splitlines()
            ab = pm.get(fn, 0) if pm.get(fn, 0) <= len(lines) else 0
            wichtig = [l for l in lines[ab:] if re.search(r"\|\s*(FERTIG|FRAGE|FEHLER)\s*\|", l)]
            for l in wichtig:
                teile = [x.strip() for x in l.split("|")]
                out.append(("PROTOKOLL:%s:%s:%s" % (fn, teile[2] if len(teile) > 2 else "", teile[3] if len(teile) > 3 else ""),
                            "%s: %s" % (fn[:-4], " | ".join(teile[1:5]))))
            pm[fn] = len(lines)
    return out


def wecken(text):
    url = os.environ.get("WAECHTER_WEBHOOK_URL")
    if not url:
        print("WECKEN: " + text)
        return 2
    req = urllib.request.Request(url, data=json.dumps({"text": text}).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    sec = os.environ.get("WAECHTER_WEBHOOK_SECRET")
    if sec:
        req.add_header("Authorization", "Bearer " + sec)
    try:
        urllib.request.urlopen(req, timeout=15).read()
        print(t("Weckruf gesendet.", "Wake-up sent."))
        return 0
    except Exception as e:  # Fehler nur melden, Waechter laeuft weiter
        print(t("Weckruf fehlgeschlagen: ", "Wake-up failed: ") + type(e).__name__)
        return 3


def main(argv):
    trocken = "--trocken" in argv or "--dry-run" in argv
    os.makedirs(STATUS_DIR, exist_ok=True)
    now = int(time.time())
    mem = load(STATE, {})
    found = gruende(now, mem)
    sperre = mem.setdefault("sperre", {})
    faellig = [(k, txt) for k, txt in found if now - sperre.get(k, 0) >= SPERR * 60]
    rc = 0
    if faellig:
        text = " ".join(txt for _, txt in faellig)
        rc = 0 if trocken else wecken(text)
        if trocken:
            print(t("WÜRDE WECKEN: ", "WOULD WAKE: ") + text)
        else:
            for k, _ in faellig:
                sperre[k] = now
    leben = "%s %s %d %s, %d %s" % (now_iso(), t("Lebenszeichen:", "heartbeat:"), len(found),
                                    t("Gründe", "reasons"), len(faellig), t("gemeldet", "reported"))
    if not trocken:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(leben + "\n")
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(mem, f, ensure_ascii=False, indent=1)
    if not faellig:
        print(t("Nichts zu tun.", "Nothing to do."))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
