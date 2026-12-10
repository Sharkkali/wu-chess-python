"""Détection des ouvertures officielles Lichess (openings-lichess.json)."""
import json
import os
import re

_INDEX = None


def _load():
    global _INDEX
    if _INDEX is not None:
        return _INDEX
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'openings-lichess.json')
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    _INDEX = {}
    for op in data:
        # PGN "1. e4 e5 2. Nf3 Nc6" -> supprimer les numéros de coups
        sans = [t for t in re.sub(r'\d+\.', ' ', op['m']).split() if t]
        key = ' '.join(sans)
        if key and (key not in _INDEX or len(sans) > _INDEX[key]['len']):
            _INDEX[key] = {'e': op['e'], 'n': op['n'], 'len': len(sans)}
    return _INDEX


def find_opening(history_san: list[str]) -> dict | None:
    """Retourne {'e': code ECO, 'n': nom} pour la plus longue correspondance."""
    idx = _load()
    for length in range(len(history_san), 0, -1):
        key = ' '.join(history_san[:length])
        if key in idx:
            return idx[key]
    return None
