"""Track time spent on challenges. One timer runs at a time, stored in the event."""

from datetime import datetime, timezone

from . import challenges as ch
from .store import NotesError, now


def _parse(stamp):
    return datetime.fromisoformat(stamp)


def start(data, name, at=None):
    slug, chal = ch.get(data, name)
    running = data.get("timer")
    if running:
        raise NotesError("timer already running for %r, stop it first" % running["challenge"])
    data["timer"] = {"challenge": slug, "started": at or now()}
    if chal["status"] == "todo":
        chal["status"] = "working"
    return chal


def stop(data, at=None):
    """Stop the running timer, add the seconds to the challenge, return (chal, seconds)."""
    running = data.get("timer")
    if not running:
        raise NotesError("no timer is running")
    seconds = int((_parse(at or now()) - _parse(running["started"])).total_seconds())
    seconds = max(seconds, 0)
    chal = data["challenges"].get(running["challenge"])
    if chal is not None:
        chal["seconds"] = chal.get("seconds", 0) + seconds
    del data["timer"]
    return chal, seconds


def total_seconds(data):
    return sum(c.get("seconds", 0) for c in data["challenges"].values())


def fmt(seconds):
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return "%dh %02dm" % (hours, minutes)
    if minutes:
        return "%dm %02ds" % (minutes, secs)
    return "%ds" % secs
