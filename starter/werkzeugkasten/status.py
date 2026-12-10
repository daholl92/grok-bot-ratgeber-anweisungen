# -*- coding: utf-8 -*-
"""Taskkarte: Zustand speichern und Bild zeichnen (PNG oder SVG).

Aufruf, Arbeitsverzeichnis gleichgültig, Pfade über STATUS_DIR (sonst der
Ordner dieses Skripts):

  python3 status.py start "Name" [Prozent] [id]
  python3 status.py set   "Name" Prozent
  python3 status.py note  "Name" "Phasentext"
  python3 status.py wait  "Name" ["wartet auf: …"]
  python3 status.py unwait "Name"
  python3 status.py halt  "Name"     # sichtbar pausiert
  python3 status.py weiter "Name"
  python3 status.py done  "Name"     # bleibt erledigt, kein erneutes Öffnen
  python3 status.py rename "Alt" "Neu"
  python3 status.py merge  "A" "B"   # A in B übernehmen
  python3 status.py show
  python3 status.py sent             # erst nach dem bestätigt zugestellten Bild
  python3 status.py ids
  python3 status.py help

Die letzte Zeile auf stdout ist der Bildpfad (PNG oder SVG; außer bei ids/sent/help).
Hinweise (STALE, Doppelzeilen) stehen auf stderr und in karte-hinweise.txt.
Unveränderter Inhalt: INHALT_UNVERAENDERT auf stderr – Versand dann nur
bei der Zehn-Minuten-Pflicht oder einer Warte-Erinnerung.

pause/resume blenden eine Zeile aus und sind nur noch aus Kompatibilitätsgründen vorhanden;
sichtbar anhalten mit halt/weiter.

Optional: beim start das Skript in WAECHTER_ENSURE ausführen (ein
Wächter-Startskript ohne Sprachmodell).
"""
from __future__ import annotations
HELP_EN = """
Task card: save the state and draw the image (PNG or SVG).

Usage (the working directory does not matter; paths are set via STATUS_DIR,
otherwise the folder of this script):

  python3 status.py start "Name" [percent] [id]
  python3 status.py set   "Name" percent
  python3 status.py note  "Name" "phase text"
  python3 status.py wait  "Name" ["waiting for: ..."]
  python3 status.py unwait "Name"
  python3 status.py halt  "Name"     # paused, still visible
  python3 status.py weiter "Name"    # resume
  python3 status.py done  "Name"     # stays done, no reopening
  python3 status.py rename "Old" "New"
  python3 status.py merge  "A" "B"   # merge A into B
  python3 status.py show
  python3 status.py sent             # only after the image was confirmed delivered
  python3 status.py ids
  python3 status.py help

The last line on standard output is the image path (PNG or SVG; except for ids/sent/help).
Notes (STALE, duplicate lines) go to standard error and to karte-hinweise.txt.
Unchanged content: INHALT_UNVERAENDERT on standard error; then send only
for the ten-minute obligation or a waiting reminder.

pause/resume hide a line and exist only for compatibility;
to pause visibly use halt/weiter.

Optional: on start, run the script in WAECHTER_ENSURE (a
watchdog start script without a language model).
"""
import sys as _sys  # noqa: E402
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gemeinsam import t  # noqa: E402

import hashlib
import json
import os
import re
import sys
import time
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import karte  # noqa: E402

DIR = os.environ.get("STATUS_DIR") or HERE
ST = os.path.join(DIR, "karte-state.json")
LOG = os.path.join(DIR, "status.log")
ERZEUGT = os.path.join(DIR, "karte_erzeugt.txt")
GESENDET = os.path.join(DIR, "letzte_karte.txt")
HINWEISE = os.path.join(DIR, "karte-hinweise.txt")
FP_PATH = os.path.join(DIR, "karte-inhalt.sha")

STALE_MINUTES = int(os.environ.get("STALE_MINUTES") or "10")

TRIVIAL_NOTE_RE = re.compile(
    r"^(läuft|laeuft|läuft\s+weiter|laeuft\s+weiter|in\s+arbeit|weiter|"
    r"ok|noch\s+aktiv|arbeitet|working|running)[\s.]*$",
    re.I,
)


def slugify(name: str) -> str:
    s = name.lower().strip()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return (s[:48] or "job")


def load():
    os.makedirs(DIR, exist_ok=True)
    s = None
    fremd = False
    if os.path.exists(ST):
        try:
            s = json.load(open(ST))
        except (ValueError, OSError):
            fremd = True
        if s is not None and (not isinstance(s, dict) or "rows" not in s):
            fremd = True
    if fremd:
        # Fremde oder unlesbare Statusdatei: erst sichern, dann deutlich warnen,
        # nie still überschreiben.
        import shutil
        sicherung = ST + ".bak-" + time.strftime("%Y%m%d-%H%M%S")
        shutil.copy2(ST, sicherung)
        print(
            t(
                "WARNUNG: Die vorhandene Statusdatei hat ein anderes Format als dieses Skript.\n"
                "  Gesichert als: " + sicherung + "\n"
                "  Die alten Aufträge stehen NICHT auf der Karte. Übernimm die offenen Aufträge mit\n"
                "  status.py start \"Name\" Prozent und prüfe, ob daneben ein zweites Kartenskript läuft.",
                "WARNING: The existing status file has a different format than this script.\n"
                "  Backed up as: " + sicherung + "\n"
                "  The old tasks are NOT on the card. Take over the open tasks with\n"
                "  status.py start \"name\" percent and check whether a second card script is running.",
            ),
            file=sys.stderr,
        )
        log("fremde-statusdatei", "gesichert: " + sicherung)
        if not isinstance(s, dict):
            s = {}
    if s is None:
        s = {"rows": {}, "done": [], "day": ""}
    day = time.strftime("%Y-%m-%d")
    if s.get("day") != day:
        s["done"] = []
        s["day"] = day
    for k, default in (
        ("rows", {}), ("done", []), ("paused", {}), ("waiting", {}),
        ("ids", {}), ("waiting_reason", {}), ("notes", {}), ("halt", []),
    ):
        s.setdefault(k, default)
    if fremd:
        save(s)  # ab jetzt im eigenen Format; die Sicherung bleibt liegen
    return s


def save(s):
    os.makedirs(DIR, exist_ok=True)
    json.dump(s, open(ST, "w"), ensure_ascii=False, indent=1)


def log(cmd, rest=""):
    open(LOG, "a").write(f"{time.strftime('%F %T')} {cmd} {rest}".rstrip() + "\n")


def register_id(s, name, explicit=None):
    ids = s.setdefault("ids", {})
    existing = [k for k, v in ids.items() if v == name]
    if explicit:
        for k in existing:
            if k != explicit:
                del ids[k]
        jid = explicit
    elif existing:
        return existing[0]
    else:
        jid = slugify(name)
    if jid in ids and ids[jid] != name:
        jid = f"{jid}-{abs(hash(name)) % 10000}"
    ids[jid] = name
    return jid


def rename_id(s, old, new):
    for k, v in list(s.setdefault("ids", {}).items()):
        if v == old:
            s["ids"][k] = new


def drop_ids_for(s, name):
    for k, v in list(s.get("ids", {}).items()):
        if v == name:
            del s["ids"][k]


def _umlaut(s: str) -> str:
    s = s.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    return s


def normalize_name(name: str) -> str:
    s = re.sub(r"\([^)]*\)", " ", _umlaut(name))
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def name_similarity(a: str, b: str) -> float:
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return 0.0
    return SequenceMatcher(None, na, nb).ratio()


def suggest_similar_names(query: str, names, limit: int = 5):
    seen = []
    for n in names:
        if n and n not in seen:
            seen.append(n)
    scored = sorted(((name_similarity(query, n), n) for n in seen), key=lambda x: (-x[0], x[1]))
    strong = [n for r, n in scored if r >= 0.35][:limit]
    return strong or [n for _, n in scored[: min(3, limit)]]


def last_progress_ts(name: str):
    if not os.path.exists(LOG):
        return None
    last = None
    pat = re.compile(
        r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) "
        r"(start|set|note|pause|resume|wait|unwait|done|rename|merge|weiter) (.+)$"
    )
    try:
        with open(LOG, "r", errors="replace") as f:
            for line in f:
                m = pat.match(line.rstrip("\n"))
                if not m:
                    continue
                rest = m.group(3)
                if rest == name or rest.startswith(name + " ") or f' "{name}"' in f" {rest}":
                    try:
                        last = time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
                    except ValueError:
                        pass
    except OSError:
        return None
    return last


def wait_kind(reason: str) -> str:
    r = (reason or "").lower()
    if re.search(r"entscheid|freigabe|okay|ihr okay|nutzer entscheidet|ihre entscheidung", r):
        return "entscheidung"
    if re.search(r"mail|e-mail|nachricht|antwort|rückmeldung|rueckmeldung", r):
        return "mail"
    return ""


def is_trivial_note(text: str) -> bool:
    t = (text or "").strip()
    if not t or TRIVIAL_NOTE_RE.match(t):
        return True
    if len(t) <= 12 and not re.search(r"[\d/%]|phase|kapitel|seite|absatz|wort", t, re.I):
        if not re.search(r"[/\\.]", t):
            return True
    return False


def content_fingerprint(s):
    payload = {
        "rows": s.get("rows", {}),
        "notes": s.get("notes", {}),
        "waiting": s.get("waiting", {}),
        "waiting_reason": s.get("waiting_reason", {}),
        "halt": s.get("halt", []),
        "paused": s.get("paused", {}),
        "done_tail": (s.get("done") or [])[-6:],
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def optimize(s):
    hints = []
    changed = False
    now = time.time()
    for n in list(s.get("rows", {})):
        if n in s.get("done", []):
            s["rows"].pop(n, None)
            s.get("waiting", {}).pop(n, None)
            s.get("waiting_reason", {}).pop(n, None)
            drop_ids_for(s, n)
            hints.append(f"AUTO: „{n}“ war offen und zugleich erledigt → aus rows entfernt")
            changed = True
    by_norm = {}
    for n in list(s.get("rows", {})):
        by_norm.setdefault(normalize_name(n), []).append(n)
    for norm, names in by_norm.items():
        if len(names) < 2 or not norm:
            continue
        names_sorted = sorted(names, key=lambda x: (-int(s["rows"].get(x, 0)), len(x), x))
        keep = names_sorted[0]
        for drop in names_sorted[1:]:
            pct_drop = int(s["rows"].pop(drop, 0))
            if pct_drop > int(s["rows"].get(keep, 0)):
                s["rows"][keep] = pct_drop
            if drop in s.get("waiting", {}):
                s.setdefault("waiting", {})[keep] = s["rows"][keep]
                s["waiting"].pop(drop, None)
            if drop in s.get("waiting_reason", {}) and keep not in s.get("waiting_reason", {}):
                s.setdefault("waiting_reason", {})[keep] = s["waiting_reason"].pop(drop)
            else:
                s.get("waiting_reason", {}).pop(drop, None)
            drop_ids_for(s, drop)
            register_id(s, keep)
            hints.append(f"AUTO: Duplikat „{drop}“ → in „{keep}“ zusammengeführt")
            changed = True
    names = list(s.get("rows", {})) + list(s.get("paused", {}))
    seen = set()
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            key = tuple(sorted((a, b)))
            if key in seen:
                continue
            if name_similarity(a, b) >= 0.80 and normalize_name(a) != normalize_name(b):
                seen.add(key)
                hints.append(f"DOPPEL?: „{a}“ ≈ „{b}“. Bitte prüfen, gegebenenfalls zusammenführen oder umbenennen")
    for n, pct in list(s.get("rows", {}).items()):
        if n in s.get("waiting", {}) or n in (s.get("halt") or []):
            continue
        ts = last_progress_ts(n)
        if ts is not None and (now - ts) >= STALE_MINUTES * 60:
            mins = int((now - ts) // 60)
            hints.append(
                f"STALE: „{n}“ seit {mins} Min ohne Fortschritt "
                f"(zuletzt {time.strftime('%H:%M', time.localtime(ts))}, {pct}%)"
            )
    for n in list(s.get("waiting", {})):
        reason = (s.get("waiting_reason") or {}).get(n, "")
        if not reason:
            hints.append(f"WARTE-OHNE-GRUND: „{n}“ wartet ohne Angabe")
        ts = last_progress_ts(n)
        if ts is not None and (now - ts) >= STALE_MINUTES * 60:
            mins = int((now - ts) // 60)
            hints.append(f"WARTE-LANGE: „{n}“ wartet seit {mins} Min. Bitte kontrollieren")
    body = [f"# karte-hinweise {time.strftime('%Y-%m-%d %H:%M:%S')}"]
    body.extend(hints or ["(keine Hinweise)"])
    try:
        open(HINWEISE, "w").write("\n".join(body) + "\n")
    except OSError:
        pass
    for h in hints:
        print(h, file=sys.stderr)
    return hints, changed


def draw_card(s):
    out = os.path.join(DIR, f"karte-{time.strftime('%H%M%S')}.png")
    halt = [n for n in s.get("halt", []) if n in s.get("rows", {})]
    s["halt"] = halt
    wait = {}
    for n in s.get("waiting", {}):
        if n in s.get("rows", {}) and n not in halt:
            wait[n] = wait_kind(s.get("waiting_reason", {}).get(n, ""))
    notes = {}
    for n in list(s.get("rows", {})) + list(s.get("paused", {})):
        t = (s.get("notes") or {}).get(n)
        if t:
            notes[n] = t
    fp = content_fingerprint(s)
    prev = ""
    try:
        prev = open(FP_PATH).read().strip()
    except OSError:
        pass
    out = karte.draw(
        s["done"][-6:],
        list(s["rows"].items()),
        out=out,
        halt=set(halt),
        wait=wait,
        notes=notes,
        reasons=s.get("waiting_reason") or {},
    )
    open(ERZEUGT, "w").write(f"{time.time():.3f}\n")
    open(FP_PATH, "w").write(fp + "\n")
    if prev and prev == fp:
        print(
            "INHALT_UNVERAENDERT: Karteninhalt gleich. "
            "Versand nur bei 10-Min-Pflicht oder Warte-Erinnerung",
            file=sys.stderr,
        )
    return out


def _maybe_ensure_watcher():
    script = os.environ.get("WAECHTER_ENSURE") or ""
    if not script or os.environ.get("STATUS_DIR"):
        # In Tests (STATUS_DIR gesetzt) den Wächter nie anfassen.
        return False
    try:
        import subprocess
        r = subprocess.run([script], capture_output=True, text=True, timeout=15, check=False)
        return r.returncode != 0
    except (OSError, subprocess.TimeoutExpired):
        return True


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    cmd = argv[1] if len(argv) > 1 else "show"
    rest = " ".join(argv[2:])
    skip_progress_log = False
    monitor_error = False

    if cmd in ("-h", "--help", "help"):
        print(t(__doc__, HELP_EN))
        return 0

    if cmd == "start" and not os.environ.get("STATUS_DIR"):
        monitor_error = _maybe_ensure_watcher()
        if monitor_error:
            print(
                "WARNUNG: Auftragsstart erfolgt, Statusüberwachung nicht bestätigt.",
                file=sys.stderr,
            )
            log("monitor-error", "start: Überwachung nicht bestätigt")

    s = load()

    if cmd in ("start", "set"):
        if len(argv) < 3:
            sys.exit(f"{cmd} braucht einen Namen")
        name = argv[2]
        pct = int(argv[3]) if len(argv) > 3 and str(argv[3]).isdigit() else (5 if cmd == "start" else None)
        explicit_id = None
        if len(argv) > 3 and not str(argv[3]).isdigit():
            explicit_id = argv[3]
            pct = int(argv[4]) if len(argv) > 4 else (5 if cmd == "start" else None)
        elif len(argv) > 4:
            explicit_id = argv[4]
        if pct is None:
            sys.exit("set braucht Prozent")
        if cmd == "set":
            known = name in s.get("rows", {}) or name in s.get("paused", {}) or name in s.get("done", [])
            if not known:
                pool = list(s.get("rows", {})) + list(s.get("paused", {})) + list(s.get("done", []))
                sims = suggest_similar_names(name, pool)
                msg = f"set: „{name}“ ist keine bekannte Zeile. Neue Zeilen legt nur start an."
                if sims:
                    msg += " Ähnliche Namen: " + ", ".join(f"„{n}“" for n in sims) + "."
                sys.exit(msg)
        if name in s.get("paused", {}):
            s["paused"][name] = pct
        elif name in s.get("done", []):
            log("fix-noreopen", f"{name} (already done)")
        else:
            s["rows"][name] = pct
            s.get("waiting", {}).pop(name, None)
            s.get("waiting_reason", {}).pop(name, None)
            register_id(s, name, explicit_id)
    elif cmd == "pause":
        n = argv[2]
        if n in s["rows"]:
            s.setdefault("paused", {})[n] = s["rows"].pop(n)
            s.get("waiting", {}).pop(n, None)
            s.get("waiting_reason", {}).pop(n, None)
    elif cmd == "resume":
        n = argv[2]
        s["rows"][n] = s.get("paused", {}).pop(n, 5)
        s.get("waiting", {}).pop(n, None)
        s.get("waiting_reason", {}).pop(n, None)
    elif cmd == "wait":
        n = argv[2]
        reason = argv[3] if len(argv) > 3 else ""
        if n in s["rows"]:
            s.setdefault("waiting", {})[n] = s["rows"][n]
            if reason:
                s.setdefault("waiting_reason", {})[n] = reason
            else:
                s.setdefault("waiting_reason", {})
    elif cmd == "unwait":
        n = argv[2]
        s.get("waiting", {}).pop(n, None)
        s.get("waiting_reason", {}).pop(n, None)
    elif cmd == "note":
        if len(argv) < 4:
            sys.exit("note braucht \"Name\" \"Phasentext\"")
        n, text = argv[2], argv[3].strip()
        if n not in s.get("rows", {}) and n not in s.get("paused", {}):
            sys.exit(f"note: „{n}“ ist keine offene/pausierte Zeile")
        prev_note = (s.get("notes") or {}).get(n, "")
        if not text:
            s.setdefault("notes", {}).pop(n, None)
        else:
            text = text[:240]
            if text == prev_note:
                save(s)
                out = draw_card(s)
                print("NOTE_UNVERAENDERT", file=sys.stderr)
                print(out)
                return 0
            s.setdefault("notes", {})[n] = text
            if is_trivial_note(text):
                skip_progress_log = True
                print("NOTE_TRIVIAL_KEIN_HANG", file=sys.stderr)
    elif cmd == "done":
        n = argv[2]
        s["rows"].pop(n, None)
        s.get("paused", {}).pop(n, None)
        s.get("waiting", {}).pop(n, None)
        s.get("waiting_reason", {}).pop(n, None)
        s.get("notes", {}).pop(n, None)
        if n in s.get("halt", []):
            s["halt"] = [x for x in s["halt"] if x != n]
        drop_ids_for(s, n)
        if n not in s["done"]:
            s["done"].append(n)
    elif cmd == "rename":
        if len(argv) < 4:
            sys.exit("rename braucht \"Alt\" \"Neu\"")
        old, new = argv[2], argv[3]
        if old != new:
            if old in s.get("rows", {}):
                s["rows"][new] = s["rows"].pop(old)
            if old in s.get("paused", {}):
                s["paused"][new] = s["paused"].pop(old)
            if old in s.get("waiting", {}):
                s["waiting"][new] = s["waiting"].pop(old)
            if old in s.get("waiting_reason", {}):
                s["waiting_reason"][new] = s["waiting_reason"].pop(old)
            if old in s.get("notes", {}):
                s["notes"][new] = s["notes"].pop(old)
            if old in s.get("halt", []):
                s["halt"] = [new if x == old else x for x in s["halt"]]
            rename_id(s, old, new)
            register_id(s, new)
    elif cmd == "merge":
        if len(argv) < 4:
            sys.exit("merge braucht \"A\" \"B\" (A wird in B übernommen)")
        a, b = argv[2], argv[3]
        if a != b:
            pct_a = s.get("rows", {}).pop(a, None)
            if pct_a is None:
                pct_a = s.get("paused", {}).pop(a, None)
            if b in s.get("paused", {}) and b not in s.get("rows", {}):
                if pct_a is not None and int(pct_a) > int(s["paused"].get(b, 0)):
                    s["paused"][b] = int(pct_a)
            else:
                cur = int(s.get("rows", {}).get(b, 0))
                if pct_a is not None:
                    s.setdefault("rows", {})[b] = max(cur, int(pct_a))
                elif b not in s.get("rows", {}) and b not in s.get("paused", {}):
                    s.setdefault("rows", {})[b] = 5
            if a in s.get("waiting", {}):
                s.setdefault("waiting", {})[b] = s["rows"].get(b, s.get("paused", {}).get(b, 5))
                s["waiting"].pop(a, None)
            if a in s.get("waiting_reason", {}) and b not in s.get("waiting_reason", {}):
                s.setdefault("waiting_reason", {})[b] = s["waiting_reason"][a]
            s.get("waiting_reason", {}).pop(a, None)
            if a in s.get("notes", {}) and b not in s.get("notes", {}):
                s.setdefault("notes", {})[b] = s["notes"][a]
            s.get("notes", {}).pop(a, None)
            s.get("paused", {}).pop(a, None)
            drop_ids_for(s, a)
            register_id(s, b)
    elif cmd == "halt":
        n = argv[2] if len(argv) > 2 else ""
        if n not in s.get("rows", {}):
            sys.exit(f"halt: „{n}“ ist keine aktive Zeile")
        if n not in s.setdefault("halt", []):
            s["halt"].append(n)
    elif cmd == "weiter":
        n = argv[2] if len(argv) > 2 else ""
        s["halt"] = [x for x in s.get("halt", []) if x != n]
    elif cmd == "ids":
        for jid, name in sorted(s.get("ids", {}).items()):
            print(f"{jid}\t{name}")
        return 0
    elif cmd == "sent":
        open(GESENDET, "w").write(f"{time.time():.3f}\n")
        log("sent", "")
        save(s)
        print(GESENDET)
        return 0
    elif cmd == "show":
        pass
    else:
        sys.exit(f"unbekannter Befehl: {cmd}")

    progress_cmds = {
        "set", "note", "start", "resume", "wait", "unwait", "pause",
        "done", "rename", "merge", "weiter",
    }
    logged_early = False
    if cmd in progress_cmds and not skip_progress_log:
        log(cmd, rest)
        logged_early = True

    optimize(s)
    save(s)
    out = draw_card(s)
    if not logged_early and cmd not in ("ids", "sent", "-h", "--help", "help") and not skip_progress_log:
        if cmd == "show" or cmd not in progress_cmds:
            log(cmd, rest)
    print(out)
    return 2 if monitor_error else 0


if __name__ == "__main__":
    sys.exit(main())
