"""JSON storage for one CTF event, kept in a .ctfnotes directory."""

import json
import os
import re
import tempfile
from datetime import datetime, timezone

DIRNAME = ".ctfnotes"
FILENAME = "event.json"


class NotesError(Exception):
    """A problem the user can fix, such as a missing event or unknown challenge."""


def slugify(name):
    slug = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise NotesError("challenge name has no usable characters")
    return slug


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def find_root(start=None):
    """Walk up from `start` to find a directory containing .ctfnotes."""
    current = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.isfile(os.path.join(current, DIRNAME, FILENAME)):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            raise NotesError("no event here, run 'ctfnotes init' first")
        current = parent


def path_for(root):
    return os.path.join(root, DIRNAME, FILENAME)


def create(root, name, flag_format=None):
    target = path_for(root)
    if os.path.exists(target):
        raise NotesError("an event already exists in %s" % root)
    data = {"event": name, "created": now(), "challenges": {}}
    if flag_format:
        data["flag_format"] = flag_format
    save(root, data)
    return data


def load(root):
    try:
        with open(path_for(root), encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        raise NotesError("event file is corrupt: %s" % exc)


def save(root, data):
    """Write atomically so a crash never leaves a half-written event file."""
    directory = os.path.join(root, DIRNAME)
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp, path_for(root))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
