"""Import challenges from JSON, including the shape of a CTFd challenge list."""

import json

from . import challenges as ch
from .store import NotesError


def parse(text):
    """Return a list of (name, category, points) from JSON text.

    Accepts a bare list, {"challenges": [...]}, the {"challenges": {...}}
    mapping written by `export`, or CTFd's {"data": [...]}.
    Each item needs a name; category defaults to misc, points may be
    called points or value.
    """
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise NotesError("not valid JSON: %s" % exc)
    if isinstance(raw, dict):
        raw = raw.get("challenges", raw.get("data"))
    if isinstance(raw, dict):
        # the shape written by `export`: challenges keyed by slug
        raw = list(raw.values())
    if not isinstance(raw, list):
        raise NotesError("expected a list of challenges")
    found = []
    for index, item in enumerate(raw, 1):
        if not isinstance(item, dict) or not str(item.get("name", "")).strip():
            raise NotesError("item %d has no name" % index)
        points = item.get("points", item.get("value", 0))
        if not isinstance(points, int) or isinstance(points, bool) or points < 0:
            raise NotesError("item %d (%s) has bad points" % (index, item["name"]))
        found.append((str(item["name"]), str(item.get("category") or "misc"), points))
    return found


def import_into(data, items):
    """Add new challenges, skip ones that exist. Returns (added, skipped) lists of names."""
    added, skipped = [], []
    for name, category, points in items:
        try:
            ch.add(data, name, category, points)
            added.append(name)
        except NotesError:
            skipped.append(name)
    return added, skipped
