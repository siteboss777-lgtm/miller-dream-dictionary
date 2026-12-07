"""Gustavus Hindman Miller's *Ten Thousand Dreams Interpreted* (1901) as data.

>>> from miller_dream_dictionary import entries, interpretations, entry
>>> len(entries()), len(interpretations())
(2261, 5126)
>>> entry("Zoological Garden")["letter"]
'Z'
"""
import json
from functools import lru_cache
from importlib.resources import files

__all__ = ["entries", "interpretations", "entry"]
__version__ = "1.0.0"


@lru_cache(maxsize=None)
def _load(name):
    text = files(__name__).joinpath("data", f"{name}.jsonl").read_text(encoding="utf-8")
    return tuple(json.loads(line) for line in text.splitlines() if line.strip())


def entries():
    """The 2,261 headwords: id, headword, letter, page, text, paragraphs, see_also, notes, ..."""
    return [dict(e) for e in _load("entries")]


def interpretations():
    """The 5,126 paragraphs, usually one dream situation and its meaning each."""
    return [dict(p) for p in _load("interpretations")]


def entry(query):
    """Find an entry by id ("zoological-garden") or headword ("Zoological Garden"), case-insensitive; None if not found."""
    q = str(query).strip().lower()
    for e in _load("entries"):
        if e["id"] == q or e["headword"].lower() == q:
            return dict(e)
    return None
