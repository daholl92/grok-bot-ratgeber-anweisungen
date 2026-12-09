#!/usr/bin/env bash
# test_werkzeugkasten.sh - Selbsttest aller Werkzeuge im Starter (ohne Netz, ohne Sprachmodell).
# Aufruf: bash test_werkzeugkasten.sh     Erwartet am Ende: "Alle N Prüfungen bestanden." / "All N checks passed."
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
T="$(mktemp -d)"
export STATUS_DIR="$T/karte" STARTER_DIR="$T/daten" POSTFACH_DIR="$T/karte/postfaecher"
unset WAECHTER_WEBHOOK_URL WAECHTER_WEBHOOK_SECRET FERTIG_WEBHOOK_URL
export POSTFACH_NO_WEBHOOK=1
mkdir -p "$STATUS_DIR" "$STARTER_DIR"
P=0; F=0
ok(){ P=$((P+1)); echo "OK  $1"; }
no(){ F=$((F+1)); echo "$(L FEHLER FAIL)  $1"; }
chk(){ if eval "$2"; then ok "$1"; else no "$1"; fi; }
L(){ if [ "$(printenv STARTER_LANG || true)" = en ]; then printf '%s' "$2"; else printf '%s' "$1"; fi; }
py(){ f="$1"; shift; python3 "$HERE/$f" "$@"; }
alt(){ python3 - "$STATUS_DIR/status.log" <<'PY'
import sys,re,time
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
old=time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(time.time()-3600))
s=re.sub(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}', old, s, flags=re.M)
open(p,'w',encoding='utf-8').write(s)
PY
}

# 1 Taskkarte + Postfach
py status.py start "Testauftrag" 10 >/dev/null 2>&1
chk "$(L "status.py legt Auftrag an" "status.py creates a job")" "grep -q Testauftrag '$STATUS_DIR/karte-state.json'"
chk "$(L "Kartenbild erzeugt" "card image created")" "ls '$STATUS_DIR'/karte-*.png '$STATUS_DIR'/karte-*.svg 2>/dev/null | grep -q karte"
py postfach.py post team Testbot --karte "Testauftrag" "FORTSCHRITT 50 %" >/dev/null 2>&1
chk "$(L "postfach.py schreibt Zeile" "postfach.py writes a line")" "grep -q 'FORTSCHRITT 50' '$POSTFACH_DIR/team.md'"
# 2 Wächter
out=$(py waechter_klein.py --trocken 2>&1)
chk "$(L "Wächter erkennt fällige Karte (trocken)" "watchdog detects a due task card (dry run)")" "echo \"\$out\" | grep -q -E 'Taskkarte fällig|Task card due'"
chk "$(L "Wächter erkennt neue Postfachzeilen" "watchdog detects new mailbox lines")" "echo \"\$out\" | grep -q -E 'Neue Zeilen|New lines'"
py waechter_klein.py >/dev/null 2>&1; rc=$?
chk "$(L "Wächter weckt ohne Webhook mit Exit 2" "watchdog wakes without a webhook with exit 2")" "[ $rc -eq 2 ]"
chk "$(L "Wächter schreibt Lebenszeichen" "watchdog writes a heartbeat")" "grep -q -E 'Lebenszeichen|heartbeat' '$STATUS_DIR/waechter.log'"
py waechter_klein.py >/dev/null 2>&1; rc=$?
chk "$(L "Sperrfrist verhindert zweiten Weckruf" "lock period prevents a second wake-up")" "[ $rc -eq 0 ]"
alt
out=$(py waechter_klein.py --trocken 2>&1)
chk "$(L "Wächter erkennt Hänger" "watchdog detects a stuck job")" "echo \"\$out\" | grep -q -E 'ohne Fortschritt|without progress'"
py status.py wait "Testauftrag" "wartet auf: Freigabe" >/dev/null 2>&1
alt
out=$(py waechter_klein.py --trocken 2>&1)
chk "$(L "Wartender Auftrag zählt nicht als Hänger" "a waiting job does not count as stuck")" "! echo \"\$out\" | grep -q -E 'ohne Fortschritt|without progress'"
# 3 Prüfliste
printf 'Erster Absatz.\n\nZweiter Absatz.\n\nDritter Absatz.\n' > "$T/text.txt"
n=$(py pruefliste.py neu "$T/text.txt" 2>/dev/null | grep -c '^\[')
chk "$(L "Prüfliste: anfangs 3 offen" "checklist: initially 3 open")" "[ $n -eq 3 ]"
py pruefliste.py merken "$T/text.txt" >/dev/null
printf 'Erster Absatz.\n\nZweiter Absatz, geändert.\n\nDritter Absatz.\n' > "$T/text.txt"
n=$(py pruefliste.py neu "$T/text.txt" 2>/dev/null | grep -c '^\[')
chk "$(L "Prüfliste: nach Änderung nur 1 offen" "checklist: after a change only 1 open")" "[ $n -eq 1 ]"
# 4 Abschnitt lesen
printf '# Skill\nKopf\n## Regeln\nRegel A\nRegel B\n## Beispiele\nBeispiel\n' > "$T/SKILL.md"
out=$(py abschnitt_lesen.py "$T/SKILL.md" Regeln)
chk "$(L "abschnitt_lesen liefert nur den Abschnitt" "abschnitt_lesen returns only the section")" "echo \"\$out\" | grep -q 'Regel B' && ! echo \"\$out\" | grep -q Beispiel"
# 5 Fundstelle
printf 'Zeile eins\nDie Frist endet am 15. März.\nZeile drei\n' > "$T/brief.txt"
out=$(py fundstelle.py "Frist" "$T/brief.txt" 2>/dev/null)
chk "$(L "fundstelle findet Treffer mit Zeilennummer" "fundstelle finds the hit with line number")" "echo \"\$out\" | grep -q 'brief.txt:2:'"
# 6 Auftrag bauen
py auftrag_bauen.py --ziel "Z" >/dev/null 2>&1; rc=$?
chk "$(L "auftrag_bauen meldet fehlende Teile (Exit 2)" "auftrag_bauen reports missing parts (exit 2)")" "[ $rc -eq 2 ]"
out=$(py auftrag_bauen.py --ziel Z --kontext K --grenzen G --erfolg E --bausteine keine-mails 2>&1); rc=$?
chk "$(L "auftrag_bauen setzt vollständigen Auftrag zusammen" "auftrag_bauen builds a complete job")" "[ $rc -eq 0 ] && echo \"\$out\" | grep -q -E 'Meldung|Report'"
# 7 Zeitprotokoll
py zeitprotokoll.py start "Typografie Testkapitel" 20 >/dev/null
py zeitprotokoll.py ende "Typografie Testkapitel" >/dev/null
out=$(py zeitprotokoll.py vergleich "Typografie")
chk "$(L "zeitprotokoll liefert Vergleichswert" "zeitprotokoll returns a comparison value")" "echo \"\$out\" | grep -q -E 'Mittel IST|Mean actual'"
# 8 Spar sammeln
py postfach.py post team Testbot "SPAR: Routine Y findet nichts, Takt halbieren" >/dev/null 2>&1
n=$(py spar_sammeln.py 2>/dev/null | grep -c 'SPAR:')
chk "$(L "spar_sammeln findet neuen Vorschlag" "spar_sammeln finds a new proposal")" "[ $n -eq 1 ]"
n=$(py spar_sammeln.py 2>/dev/null | grep -c 'SPAR:')
chk "$(L "spar_sammeln meldet ihn kein zweites Mal" "spar_sammeln does not report it a second time")" "[ $n -eq 0 ]"

# 9 Gemeinsames Protokoll
export PROTOKOLL_DIR="$T/protokoll"
py protokoll.py schreiben recherche Recherche "Marktbericht" START - "Suche beginnt" >/dev/null
out=$(py waechter_klein.py --trocken 2>&1)
chk "$(L "START im Protokoll weckt niemanden" "START in the log wakes nobody")" "! echo \"\$out\" | grep -q 'Marktbericht'"
py waechter_klein.py >/dev/null 2>&1
py protokoll.py schreiben recherche Recherche "Marktbericht" FERTIG 100 "Bericht in gemeinsam/markt.md" >/dev/null
out=$(py waechter_klein.py --trocken 2>&1)
chk "$(L "FERTIG im Protokoll weckt den Hauptbot" "FERTIG in the log wakes the main bot")" "echo \"\$out\" | grep -q 'Marktbericht'"
py protokoll.py schreiben recherche Recherche "Marktbericht" PLAUDERN - "x" >/dev/null 2>&1; rc=$?
chk "$(L "Protokoll lehnt unbekannte Art ab" "log rejects an unknown type")" "[ $rc -eq 1 ]"
n=$(py protokoll.py neu 2>/dev/null | grep -c 'Marktbericht')
chk "$(L "protokoll neu liefert neue Zeilen" "protokoll neu returns new lines")" "[ $n -eq 2 ]"
n=$(py protokoll.py neu 2>/dev/null | grep -c 'Marktbericht')
chk "$(L "protokoll neu liefert sie nur einmal" "protokoll neu returns them only once")" "[ $n -eq 0 ]"
old=$(python3 -c "import datetime;print((datetime.datetime.now()-datetime.timedelta(days=9)).strftime('%d.%m. %H:%M'))")
printf '%s | Texter | Altauftrag | START | – | x\n%s | Texter | Altauftrag | FERTIG | 100 %% | fertig\n' "$old" "$old" >> "$PROTOKOLL_DIR/recherche.txt"
out=$(py protokoll.py archivieren 7)
chk "$(L "Archiv verschiebt erledigte alte Aufträge" "archive moves old finished jobs")" "echo \"\$out\" | grep -q -E '^2 '"
chk "$(L "Aktuelle Aufträge bleiben im Protokoll" "current jobs stay in the log")" "grep -q Marktbericht '$PROTOKOLL_DIR/recherche.txt' && ! grep -q Altauftrag '$PROTOKOLL_DIR/recherche.txt'"
n=$(py protokoll.py auftrag "Altauftrag" | grep -c Altauftrag)
chk "$(L "Suche findet Auftrag im Archiv" "search finds the job in the archive")" "[ $n -eq 2 ]"
# 10 Neu im Ordner
mkdir -p "$T/eingang"; py neu_im_ordner.py "$T/eingang" >/dev/null
echo x > "$T/eingang/rechnung.pdf"
out=$(py neu_im_ordner.py "$T/eingang"); rc=$?
chk "$(L "neu_im_ordner meldet neue Datei (Exit 2)" "neu_im_ordner reports a new file (exit 2)")" "[ $rc -eq 2 ] && echo \"\$out\" | grep -q rechnung.pdf"
py neu_im_ordner.py "$T/eingang" >/dev/null; rc=$?
chk "$(L "neu_im_ordner danach ruhig" "neu_im_ordner quiet on the next run")" "[ $rc -eq 0 ]"
# 11 Vollständigkeit
printf 'A1\nA2\nA3\n' > "$T/muss.txt"; printf 'A1\nA3\n' > "$T/plan.txt"
py vollstaendig.py "$T/muss.txt" "$T/plan.txt" >/dev/null; rc=$?
chk "$(L "vollstaendig erkennt fehlenden Eintrag" "vollstaendig detects a missing entry")" "[ $rc -eq 1 ]"
printf 'A1\nA2\nA3\n' > "$T/plan.txt"
py vollstaendig.py "$T/muss.txt" "$T/plan.txt" >/dev/null; rc=$?
chk "$(L "vollstaendig lässt vollständigen Plan durch" "vollstaendig lets a complete plan pass")" "[ $rc -eq 0 ]"
# 12 Werkzeugkiste
py werkzeugkiste.py neu zaehler "zählt Absätze" "python3 zaehler.py" >/dev/null
for i in 1 2 3; do py werkzeugkiste.py lauf zaehler ok >/dev/null; done
chk "$(L "Werkzeug nach drei fehlerfreien Läufen bewährt" "tool is proven after three error-free runs")" "py werkzeugkiste.py liste | grep -q -E 'bewährt|proven'"
chk "$(L "Werkzeugsuche findet vorhandenes Werkzeug" "tool search finds an existing tool")" "py werkzeugkiste.py suche Absätze | grep -q zaehler"
# 13 Zeichenbudget
python3 -c "print('x'*120)" > "$T/profil.md"
py zeichenbudget.py 50 "$T/profil.md" >/dev/null; rc=$?
chk "$(L "zeichenbudget meldet Überschreitung" "zeichenbudget reports an overrun")" "[ $rc -eq 1 ]"
# 14 Messprotokoll
py messprotokoll.py neubeginn >/dev/null; py messprotokoll.py eintragen 12 "Test" >/dev/null
chk "$(L "messprotokoll rechnet Zuwachs pro Tag" "messprotokoll calculates the increase per day")" "py messprotokoll.py bericht | grep -q -E 'pro Tag|per day'"
# 15 Break-even
chk "$(L "break_even rechnet" "break_even calculates")" "py break_even.py --pro-lauf-bot 2 --pro-lauf-werkzeug 0.2 --bauen 6 --pruefen 2 --laeufe-pro-woche 5 | grep -q 'Break-even'"
# 16 Regeln fällig
printf -- '- Regel A (Prüfdatum: 2020-01-01)\n- Regel B (Prüfdatum: 2999-01-01)\n' > "$T/hausregeln.md"
n=$(py regeln_faellig.py "$T/hausregeln.md" 2>/dev/null | grep -c 'Regel')
chk "$(L "regeln_faellig findet nur fällige Regel" "regeln_faellig finds only the due rule")" "[ $n -eq 1 ]"
# 17 Sparzeilen-Datei
echo "SPAR: Liste dreimal gelesen, Statistik per Skript: mittel" >> "$STARTER_DIR/spar-zeilen.log"
n=$(py spar_sammeln.py 2>/dev/null | grep -c 'SPAR:')
chk "$(L "spar_sammeln liest auch spar-zeilen.log" "spar_sammeln also reads spar-zeilen.log")" "[ $n -eq 1 ]"

# 18 Wächter-Schleife beendet sich ohne offene Aufträge
mkdir -p "$T/leer"
STATUS_DIR="$T/leer" INTERVALL=0 timeout 20 bash "$HERE/waechter_schleife.sh" vordergrund; rc=$?
chk "$(L "Wächter-Schleife endet ohne offene Aufträge" "watchdog loop ends when no jobs are open")" "[ $rc -eq 0 ] && grep -q -E 'Lebenszeichen|heartbeat' '$T/leer/waechter.log'"

rm -rf "$T"
echo
if [ $F -eq 0 ]; then
  if env | grep -q '^STARTER_LANG=en'; then echo "All $P checks passed."; else echo "Alle $P Prüfungen bestanden."; fi
  exit 0
else
  echo "$F / $((P+F)) $(L FEHLER FAILED)"; exit 1
fi
