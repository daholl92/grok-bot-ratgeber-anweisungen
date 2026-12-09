# -*- coding: utf-8 -*-
"""Mini-Postfach: eine Zeile je Meldung, optional mit --karte / --id.

  python3 postfach.py post <postfach> <Absender> --karte "Kartenname" [--id job-id] "TEXT"
  python3 postfach.py list
  python3 postfach.py read <postfach>

POSTFACH_DIR setzt den Ordner (sonst ./postfaecher unter STATUS_DIR oder hier).
Der Hook in postfach_hook.py aktualisiert die Taskkarte. Ein Fehler im Hook
darf das Schreiben der Zeile nicht verhindern.

Bei FERTIG legt der Hook einen Eintrag in karte-fertig-queue.jsonl an.
Einen Webhook löst dieses Beispiel nur aus, wenn FERTIG_WEBHOOK_URL gesetzt
ist. Den zugehörigen Schlüssel nie in Dateien dieses Pakets schreiben.
"""
from __future__ import annotations
HELP_EN = """
Mini mailbox: one line per report, optionally with --karte / --id.

  python3 postfach.py post <mailbox> <sender> --karte "Card name" [--id job-id] "TEXT"
  python3 postfach.py list
  python3 postfach.py read <mailbox>

POSTFACH_DIR sets the folder (otherwise ./postfaecher under STATUS_DIR or here).
The hook in postfach_hook.py updates the task card. An error in the hook
must not prevent the line from being written.

On FERTIG the hook adds an entry to karte-fertig-queue.jsonl.
This example triggers a webhook only if FERTIG_WEBHOOK_URL is set.
Never write the matching key into files of this package.
"""
import sys as _sys  # noqa: E402
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))


def _base():
    d = os.environ.get("POSTFACH_DIR")
    if d:
        return d
    status = os.environ.get("STATUS_DIR")
    return os.path.join(status or HERE, "postfaecher")


def _path(name: str) -> str:
    os.makedirs(_base(), exist_ok=True)
    safe = "".join(c if c.isalnum() or c in "-_." else "-" for c in name) or "allgemein"
    return os.path.join(_base(), safe + ".md")


def _now():
    # Ortszeit des Rechners, mit Offset
    local = datetime.now().astimezone()
    return local.isoformat(timespec="seconds")


def _next_nr(path: str) -> int:
    if not os.path.exists(path):
        return 1
    last = 0
    with open(path, "r", errors="replace") as f:
        for line in f:
            if line.startswith("#"):
                try:
                    last = int(line[1:].split()[0])
                except (ValueError, IndexError):
                    pass
    return last + 1


def _hook(pf, nr, absender, text, karte=None, job_id=None):
    try:
        from postfach_hook import on_post
        on_post(pf, nr, absender, text, cli_karte=karte, cli_id=job_id)
    except Exception as e:
        print(f"HOOK-FEHLER: {type(e).__name__}: {e}", file=sys.stderr)


def _peel(argv):
    out, karte, job_id, i = [], None, None, 0
    while i < len(argv):
        tok = argv[i]
        if tok == "--karte" and i + 1 < len(argv):
            karte = argv[i + 1]
            i += 2
            continue
        if tok.startswith("--karte=") and len(tok) > 8:
            karte = tok.split("=", 1)[1]
            i += 1
            continue
        if tok == "--id" and i + 1 < len(argv):
            job_id = argv[i + 1]
            i += 2
            continue
        if tok.startswith("--id=") and len(tok) > 5:
            job_id = tok.split("=", 1)[1]
            i += 1
            continue
        out.append(tok)
        i += 1
    return out, karte, job_id


def cmd_post(args):
    text = " ".join(args.text).strip()
    path = _path(args.postfach)
    nr = _next_nr(path)
    line = f"#{nr} {_now()} {args.absender} | {text}\n"
    with open(path, "a") as f:
        f.write(line)
    _hook(args.postfach, nr, args.absender, text, karte=args.karte, job_id=args.job_id)
    print(f"{path}:{nr}")


def cmd_list(_args):
    base = _base()
    if not os.path.isdir(base):
        return
    for fn in sorted(os.listdir(base)):
        if fn.endswith(".md"):
            print(os.path.join(base, fn))


def cmd_read(args):
    path = _path(args.postfach)
    if os.path.exists(path):
        sys.stdout.write(open(path).read())


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "post":
        rest, karte, job_id = _peel(argv[1:])
        p = argparse.ArgumentParser(prog="postfach.py post")
        p.add_argument("postfach")
        p.add_argument("absender")
        p.add_argument("text", nargs="+")
        a = p.parse_args(rest)
        a.karte, a.job_id = karte, job_id
        cmd_post(a)
        return 0
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(t(__doc__, HELP_EN).strip())
        return 0
    ap = argparse.ArgumentParser(description=t("Mini-Postfach", "Mini mailbox"))
    sub = ap.add_subparsers(dest="c", required=True)
    sub.add_parser("list")
    r = sub.add_parser("read")
    r.add_argument("postfach")
    a = ap.parse_args(argv)
    if a.c == "list":
        cmd_list(a)
    else:
        cmd_read(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
