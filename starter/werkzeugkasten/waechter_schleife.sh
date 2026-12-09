#!/usr/bin/env bash
# waechter_schleife.sh - lässt waechter_klein.py im Hintergrund alle INTERVALL Sekunden laufen (Standard 300).
# Kein Sprachmodell, keine Tokens. Die Schleife beendet sich selbst, wenn dreimal hintereinander
# kein Auftrag offen ist (Band 2, Abschnitt 1.2: der Wächter läuft nur, solange Aufträge offen sind).
#   bash waechter_schleife.sh start    # startet im Hintergrund (nur einmal, PID-Datei)
#   bash waechter_schleife.sh stop
#   bash waechter_schleife.sh status
#   bash waechter_schleife.sh vordergrund   # zum Testen
HERE="$(cd "$(dirname "$0")" && pwd)"
SD="$(printenv STATUS_DIR || true)"; [ -n "$SD" ] || SD="$HERE"
IV="$(printenv INTERVALL || true)"; [ -n "$IV" ] || IV=300
A="$1"; [ -n "$A" ] || A=status
PIDF="$SD/waechter.pid"
offen(){ python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(len(d.get('rows',{})))" "$SD/karte-state.json" 2>/dev/null || echo 0; }
schleife(){
  leer=0
  while [ $leer -lt 3 ]; do
    python3 "$HERE/waechter_klein.py" >/dev/null 2>&1
    if [ "$(offen)" = "0" ]; then leer=$((leer+1)); else leer=0; fi
    sleep "$IV"
  done
  rm -f "$PIDF"
}
case "$A" in
  start)
    if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; then echo "läuft schon / already running (PID $(cat "$PIDF"))"; exit 0; fi
    mkdir -p "$SD"; nohup bash "$0" vordergrund >/dev/null 2>&1 & echo $! > "$PIDF"; echo "gestartet / started (PID $!)";;
  stop)
    [ -f "$PIDF" ] && kill "$(cat "$PIDF")" 2>/dev/null; rm -f "$PIDF"; echo "gestoppt / stopped";;
  vordergrund|foreground) schleife;;
  *) if [ -f "$PIDF" ] && kill -0 "$(cat "$PIDF")" 2>/dev/null; then echo "läuft / running (PID $(cat "$PIDF"))"; else echo "läuft nicht / not running"; fi;;
esac
