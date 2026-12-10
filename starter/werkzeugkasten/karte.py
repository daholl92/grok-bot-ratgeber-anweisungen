# -*- coding: utf-8 -*-
"""Zeichnet eine kompakte Taskkarte als PNG (Pillow) oder SVG (nur Standardbibliothek).

Allgemeine Fassung ohne konkrete
Auftragstypen oder Dateinamen. Ausgabe über
den Parameter out. Schrift: DejaVu Sans, falls vorhanden, sonst Standard.
"""
HELP_EN = """
Draws a compact task card as PNG (Pillow) or SVG (standard library only).

General version without specific
job types or file names. Output via
the parameter out. Font: DejaVu Sans if available, otherwise default.
"""
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from gemeinsam import t
import os
from xml.sax.saxutils import escape

try:  # Pillow ist optional; ohne Pillow zeichnet draw() eine SVG-Datei
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    Image = ImageDraw = ImageFont = None

FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# Schriftsuche: erst Linux, dann Windows, dann macOS. Gesucht wird eine Schrift mit Umlauten.
# Jeder Eintrag: (normal, fett)
_SCHRIFTEN = [
    (FONT_DIR + "/DejaVuSans.ttf", FONT_DIR + "/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
    ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),
    ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Helvetica.ttc"),
]

def _titel():
    """Kartentitel; KARTE_TITEL ueberschreibt, sonst nach STARTER_LANG."""
    t = os.environ.get("KARTE_TITEL")
    if t:
        return t
    return "Open tasks" if (os.environ.get("STARTER_LANG") or "de").lower().startswith("en") else "Offene Tasks"

_OHNE_SCHRIFT = False
_UML = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"})


def _umlaute(text):
    return text.translate(_UML) if isinstance(text, str) else text


def _ersatz_zeichnen(draw):
    """Ohne passende Schrift Umlaute als ae, oe, ue, ss zeichnen statt als Kästchen."""
    text, laenge = draw.text, draw.textlength
    draw.text = lambda xy, t, *a, **k: text(xy, _umlaute(t), *a, **k)
    draw.textlength = lambda t, *a, **k: laenge(_umlaute(t), *a, **k)


def _font(size, bold=False):
    """Sucht eine Schrift mit Umlauten (siehe _SCHRIFTEN). Findet sich keine,
    nimmt Pillow seine eingebaute Schrift in der verlangten Größe (ab Pillow 10.1);
    nur bei älteren Pillow-Versionen bleibt die winzige Standardschrift."""
    for normal, fett in _SCHRIFTEN:
        path = fett if bold else normal
        if not os.path.exists(path):
            path = normal
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    global _OHNE_SCHRIFT
    _OHNE_SCHRIFT = True  # die eingebaute Schrift kann keine Umlaute: siehe _umlaute()
    try:
        return ImageFont.load_default(size)
    except TypeError:  # ältere Pillow-Version
        return ImageFont.load_default()


def _wrap_note(note, font, max_w, tmp, max_lines=4):
    note = (note or "").replace("\n", " ").strip()
    if not note:
        return []
    words = note.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tmp.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) >= max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines:
        used = " ".join(lines)
        if used != note and lines:
            while lines[-1] and tmp.textlength(lines[-1] + "…", font=font) > max_w:
                lines[-1] = lines[-1][:-1]
            if not lines[-1].endswith("…"):
                lines[-1] = lines[-1].rstrip() + "…"
    return lines


def draw_svg(done, rows, out="karte.svg", halt=(), wait=(), notes=None, reasons=None):
    """Reine Standardbibliothek: schreibt die Karte als SVG (Text, Balken).
    Gleiche Parameter wie draw()."""
    notes = notes or {}
    reasons = reasons or {}
    halt = set(halt or [])
    if not isinstance(wait, dict):
        wait = {n: "" for n in (wait or [])}
    W = 640
    y = 44
    parts = []
    parts.append(f'<text x="16" y="28" font-size="19" font-weight="bold" fill="#282828">{_titel()}: {len(rows)}</text>')
    for t in done:
        parts.append(f'<text x="16" y="{y + 12}" font-size="13" fill="#5a5a5a">\u2713 {escape(t)}</text>')
        y += 26
    y += 4
    for name, p in rows:
        mark = ""
        if name in halt:
            mark = "\u23f8 "
        elif name in wait:
            mark = "\u231b "
        p = max(0, min(100, int(p)))
        parts.append(f'<text x="16" y="{y + 12}" font-size="13" fill="#282828">{mark}{escape(name)}</text>')
        parts.append(f'<rect x="440" y="{y + 3}" width="120" height="10" rx="5" fill="#dcdcd8"/>')
        parts.append(f'<rect x="440" y="{y + 3}" width="{max(10, int(1.2 * p))}" height="10" rx="5" fill="#464646"/>')
        parts.append(f'<text x="568" y="{y + 12}" font-size="11" fill="#5a5a5a">{p}%</text>')
        y += 26
        note = (notes.get(name, "") or "").replace("\n", " ").strip()
        if name in wait and reasons.get(name) and reasons[name].strip() not in note:
            note = (reasons[name].strip() + (" \u00b7 " + note if note else "")).strip()
        if note:
            parts.append(f'<text x="34" y="{y + 10}" font-size="11" fill="#464646">{escape(note[:110])}</text>')
            y += 20
    H = y + 12
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'font-family="DejaVu Sans, Arial, sans-serif"><rect width="100%" height="100%" fill="#fafaf7"/>'
           + "".join(parts) + "</svg>\n")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    return out


def draw(done, rows, out="karte.png", halt=(), wait=(), notes=None, reasons=None):
    """Zeichnet PNG (mit Pillow) oder, ohne Pillow, SVG. Gibt den tatsächlichen
    Dateipfad zurück (Endung .svg im Ausweichfall).
    done: Namensliste (Tageshaken). rows: Liste (Name, Prozent).
    halt: Namen mit Pause-Zeichen. wait: Name -> ''|'mail'|'entscheidung'.
    notes/reasons: Name -> Text.
    """
    if Image is None:
        return draw_svg(done, rows, os.path.splitext(out)[0] + ".svg", halt, wait, notes, reasons)
    notes = notes or {}
    reasons = reasons or {}
    halt = set(halt or [])
    if not isinstance(wait, dict):
        wait = {n: "" for n in (wait or [])}

    S, Sn = 18, 15
    font, font_b, font_n, font_p = _font(S), _font(24, True), _font(Sn), _font(Sn)
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    if _OHNE_SCHRIFT:
        _ersatz_zeichnen(tmp)
        print("HINWEIS: Keine Schrift mit Umlauten gefunden (gesucht: Linux, Windows, macOS). "
              "Umlaute werden als ae, oe, ue, ss gezeichnet. Mit einer Schriftdatei in _SCHRIFTEN in karte.py lässt sich das beheben.",
              file=_sys.stderr)

    tw = 100
    for t, _ in rows:
        extra = 18 if t in halt else (36 if t in wait else 0)
        tw = max(tw, tmp.textlength(t, font=font) + extra)
    for t in done:
        tw = max(tw, tmp.textlength(t, font=font) + 24)
    note_w_target = max(520, int(tw))
    for name, _ in rows:
        n = notes.get(name, "")
        if n:
            tw = max(tw, min(note_w_target, tmp.textlength(n[:80], font=font_n)) + 40)

    bx = int(16 + tw + 14)
    bw = 100
    H = 54 + 34 * len(done) + 4
    row_meta = []
    for name, p in rows:
        raw_note = notes.get(name, "") or ""
        if name in wait and reasons.get(name):
            wr = reasons.get(name, "").strip()
            if wr and wr not in raw_note:
                raw_note = (wr + (" · " + raw_note if raw_note else "")).strip()
        nlines = _wrap_note(raw_note, font_n, tw - 20, tmp, 4)
        row_meta.append((name, p, nlines))
        H += 34 + (20 * len(nlines) if nlines else 0) + (4 if nlines else 0)
    W = bx + bw + 56

    # Neutrales Hellgrau, drucktauglich auch in Graustufen
    bg, ink, muted, bar_bg, bar_fg = (250, 250, 247), (40, 40, 40), (90, 90, 90), (220, 220, 216), (70, 70, 70)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    if _OHNE_SCHRIFT:
        _ersatz_zeichnen(d)
    d.text((16, 12), f"{_titel()}: {len(rows)}", font=font_b, fill=ink)
    y = 54
    for t in done:
        d.text((16, y), t, font=font, fill=muted)
        x = 16 + d.textlength(t, font=font) + 10
        d.line([(x, y + 11), (x + 6, y + 17), (x + 17, y + 4)], fill=(50, 50, 50), width=3)
        y += 34
    for name, p, nlines in row_meta:
        tx = 16
        yy = y + 4
        if name in halt:
            d.rectangle([16, yy + 2, 19, yy + 14], fill=(40, 40, 40))
            d.rectangle([23, yy + 2, 26, yy + 14], fill=(40, 40, 40))
            tx = 34
        elif name in wait:
            c = (80, 80, 80)
            d.line([(15, yy + 1), (27, yy + 1)], fill=c, width=2)
            d.line([(15, yy + 15), (27, yy + 15)], fill=c, width=2)
            d.line([(17, yy + 2), (21, yy + 8), (17, yy + 14)], fill=c, width=1)
            d.line([(25, yy + 2), (21, yy + 8), (25, yy + 14)], fill=c, width=1)
            d.polygon([(18, yy + 4), (24, yy + 4), (21, yy + 7)], fill=c)
            d.polygon([(21, yy + 10), (24, yy + 14), (18, yy + 14)], fill=c)
            tx = 34
            kind = wait.get(name, "") or ""
            g = (70, 70, 70)
            ix = 33
            if kind == "mail":
                d.rectangle([ix, yy + 3, ix + 14, yy + 13], outline=g, width=1)
                d.line([(ix, yy + 3), (ix + 7, yy + 9), (ix + 14, yy + 3)], fill=g, width=1)
                tx = ix + 21
            elif kind == "entscheidung":
                d.line([(ix + 7, yy + 15), (ix + 7, yy + 8)], fill=g, width=2)
                d.line([(ix + 7, yy + 8), (ix + 1, yy + 2)], fill=g, width=2)
                d.line([(ix + 7, yy + 8), (ix + 13, yy + 2)], fill=g, width=2)
                d.polygon([(ix, yy + 1), (ix + 4, yy + 1), (ix, yy + 5)], fill=g)
                d.polygon([(ix + 14, yy + 1), (ix + 10, yy + 1), (ix + 14, yy + 5)], fill=g)
                tx = ix + 21
        d.text((tx, y), name, font=font, fill=ink)
        d.rounded_rectangle([bx, y + 7, bx + bw, y + 19], radius=6, fill=bar_bg)
        fill_w = max(10, int(bw * max(0, min(100, int(p))) / 100))
        d.rounded_rectangle([bx, y + 7, bx + fill_w, y + 19], radius=6, fill=bar_fg)
        d.text((bx + bw + 8, y + 3), f"{int(p)}%", font=font_p, fill=muted)
        y += 34
        for ln in nlines:
            d.text((34, y), ln, font=font_n, fill=(70, 70, 70))
            y += 20
        if nlines:
            y += 4
    img.save(out)
    return out
