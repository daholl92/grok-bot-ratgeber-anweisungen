# -*- coding: utf-8 -*-
"""Mini-Hook: eine neue Postfachzeile kann die Taskkarte aktualisieren.

Erkennt den Kartennamen in dieser Reihenfolge und rät nicht bei Mehrdeutigkeit:
  1. --karte / karte="Name" / [karte:Name]
  2. --id / id=job-id gegen karte-state.json
  3. exakter offener Kartenname im Text (nur wenn eindeutig)

Ereignisse: START, FORTSCHRITT, FERTIG, FEHLER oder PROBLEM, FRAGE, plus freie Prozentangabe
neben einem bekannten Namen. Bei FERTIG: Anhang an karte-fertig-queue.jsonl
und optional ein HTTP-POST, wenn FERTIG_WEBHOOK_URL gesetzt ist.
POSTFACH_NO_WEBHOOK=1 oder das Fehlen der URL unterbindet den Versand.
Den Schlüssel nur aus FERTIG_WEBHOOK_SECRET lesen, nie protokollieren.
"""
from __future__ import annotations
HELP_EN = """
Mini hook: a new mailbox line can update the task card.

Finds the card name in this order and does not guess when ambiguous:
  1. --karte / karte="Name" / [karte:Name]
  2. --id / id=job-id against karte-state.json
  3. exact open card name in the text (only if unambiguous)

Events: START, FORTSCHRITT, FERTIG, FEHLER or PROBLEM, FRAGE, plus a free percentage
next to a known name. On FERTIG: append to karte-fertig-queue.jsonl
and optionally an HTTP POST if FERTIG_WEBHOOK_URL is set.
POSTFACH_NO_WEBHOOK=1 or a missing URL prevents sending.
Read the key only from FERTIG_WEBHOOK_SECRET, never log it.
"""
import sys as _sys  # noqa: E402
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

KARTE_FIELD_RE = re.compile(
    r"""(?i)(?:\[karte\s*:\s*([^\]]+)\]|\bkarte\s*=\s*(?:"([^"]+)"|'([^']+)'|(\S+)))"""
)
EVENT_RE = re.compile(
    r"(?i)\b(START|FERTIG|FORTSCHRITT|PROBLEM|FEHLER|FRAGE)\b"
)
PCT_RE = re.compile(r"(?i)(?:^|\s)(?:pct=)?(\d{1,3})\s*%")
ID_RE = re.compile(r"(?i)\bid=([a-z0-9][a-z0-9._-]{0,63})")


def _dir():
    return os.environ.get("STATUS_DIR") or HERE


def _state_path():
    return os.path.join(_dir(), "karte-state.json")


def _log(msg: str):
    path = os.path.join(_dir(), "postfach-karte.log")
    try:
        open(path, "a").write(f"{time.strftime('%F %T')} {msg}\n")
    except OSError:
        pass


def _load_state():
    p = _state_path()
    if not os.path.exists(p):
        return {"rows": {}, "ids": {}, "done": []}
    try:
        return json.load(open(p))
    except (OSError, json.JSONDecodeError):
        return {"rows": {}, "ids": {}, "done": []}


def parse_explicit(text: str, cli_karte=None, cli_id=None):
    out = {"karte": None, "id": cli_id, "karte_cli": bool(cli_karte)}
    if cli_karte:
        out["karte"] = cli_karte.strip()
    m = KARTE_FIELD_RE.search(text or "")
    if m and not out["karte"]:
        out["karte"] = next(g for g in m.groups() if g).strip()
    mid = ID_RE.search(text or "")
    if mid and not out["id"]:
        out["id"] = mid.group(1)
    return out


def parse_event(text: str):
    t = (text or "").strip()
    ev = EVENT_RE.search(t)
    event = ev.group(1).lower() if ev else None
    pct_m = PCT_RE.search(t)
    pct = int(pct_m.group(1)) if pct_m else None
    if pct is not None and not (0 <= pct <= 100):
        pct = None
    if event is None and pct is not None:
        event = "fortschritt"
    if event == "fertig":
        pct = 100 if pct is None else pct
    if event == "start" and pct is None:
        pct = 5
    return event, pct


def resolve_name(exp, state, text):
    rows = list((state.get("rows") or {}).keys())
    if exp.get("karte"):
        wanted = exp["karte"]
        if wanted in rows or wanted in (state.get("done") or []) or wanted in (state.get("paused") or {}):
            return wanted
        # Prefix: längster offener Name, der mit wanted beginnt oder umgekehrt
        hits = [n for n in rows if n == wanted or n.startswith(wanted) or wanted.startswith(n)]
        if len(hits) == 1:
            return hits[0]
        if exp.get("karte_cli"):
            return wanted  # neuer Name, start darf ihn anlegen
        if hits:
            _log(f"UNSICHER: karte={wanted!r} trifft mehrere Zeilen: {hits}")
            return None
        return wanted if exp.get("karte_cli") or exp.get("karte") else None
    if exp.get("id"):
        ids = state.get("ids") or {}
        name = ids.get(exp["id"])
        if name:
            return name
        _log(f"UNSICHER: id={exp['id']} nicht in ids")
        return None
    exact = [n for n in sorted(rows, key=len, reverse=True) if n and n in (text or "")]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        _log(f"UNSICHER: mehrere Kartennamen im Text: {exact}")
    return None


def _run_status(args):
    import subprocess
    env = os.environ.copy()
    cmd = [sys.executable, os.path.join(HERE, "status.py"), *args]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode not in (0, 2) and r.returncode != 0:
        _log(f"status.py {' '.join(args)} exit={r.returncode} {r.stderr[-200:]}")
    return r


def _enqueue_fertig(rec: dict):
    path = os.path.join(_dir(), "karte-fertig-queue.jsonl")
    rec = dict(rec)
    rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(path, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    open(os.path.join(_dir(), "karte-fertig.flag"), "w").write("1\n")
    if os.environ.get("POSTFACH_NO_WEBHOOK") == "1":
        return
    url = (os.environ.get("FERTIG_WEBHOOK_URL") or "").strip()
    if not url:
        return
    secret = os.environ.get("FERTIG_WEBHOOK_SECRET") or ""
    body = json.dumps({"event": "karte_fertig", "karte": rec.get("karte"), "id": rec.get("id")}).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    if secret:
        req.add_header("Authorization", "Bearer " + secret)
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            _log(f"webhook {resp.status}")
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        _log(f"webhook Fehler: {type(e).__name__}")


def on_post(pf, nr, absender, text, cli_karte=None, cli_id=None):
    if os.environ.get("POSTFACH_NO_KARTE_HOOK"):
        return
    event, pct = parse_event(text)
    exp = parse_explicit(text, cli_karte, cli_id)
    if event is None and not exp.get("karte") and not exp.get("id"):
        return
    state = _load_state()
    name = resolve_name(exp, state, text)
    if not name:
        if event:
            _log(f"#{nr} {event} ohne eindeutigen Kartennamen, übersprungen")
        return
    if event is None:
        event = "fortschritt"
    if event == "start":
        args = ["start", name]
        if pct is not None:
            args.append(str(pct))
        if exp.get("id"):
            args.append(exp["id"])
        _run_status(args)
    elif event == "fertig":
        # note zuletzt, dann done
        _run_status(["note", name, (text or "FERTIG")[:240]])
        _run_status(["done", name])
        _enqueue_fertig({"karte": name, "id": exp.get("id"), "postfach": pf, "nr": nr, "absender": absender})
    elif event in ("problem", "fehler"):
        note = (text or event.upper())[:240]
        if name in (state.get("rows") or {}) or name in (state.get("paused") or {}):
            _run_status(["note", name, note])
        else:
            args = ["start", name, str(pct if pct is not None else 5)]
            _run_status(args)
            _run_status(["note", name, note])
    else:
        # fortschritt
        if name not in (state.get("rows") or {}) and name not in (state.get("paused") or {}) and name not in (state.get("done") or []):
            args = ["start", name]
            if pct is not None:
                args.append(str(pct))
            if exp.get("id"):
                args.append(exp["id"])
            _run_status(args)
        elif pct is not None and name not in (state.get("done") or []):
            _run_status(["set", name, str(pct)])
        if text and name not in (state.get("done") or []):
            # kurze Phasennotiz, ohne den ganzen Rohtext, wenn er nur den Namen wiederholt
            note = text[:240]
            _run_status(["note", name, note])
    _log(f"#{nr} {event} karte={name} pct={pct}")
