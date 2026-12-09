# -*- coding: utf-8 -*-
"""Gemeinsame Kleinigkeiten für den Werkzeugkasten (Sprache, Datenordner, Zeit).

STARTER_LANG=de|en wählt die Sprache der Ausgaben (Standard: de).
STARTER_DIR legt den Datenordner fest (Standard: Unterordner daten/ neben den Skripten).
"""
HELP_EN = """
Small shared helpers for the toolbox (language, data folder, time).

STARTER_LANG=de|en selects the language of the output (default: de).
STARTER_DIR sets the data folder (default: subfolder daten/ next to the scripts).
"""
import os
from datetime import datetime

LANG = (os.environ.get("STARTER_LANG") or "de").lower()[:2]


def t(de, en):
    return en if LANG == "en" else de


def data_dir(*sub):
    base = os.environ.get("STARTER_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
    p = os.path.join(base, *sub)
    os.makedirs(p, exist_ok=True)
    return p


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")
