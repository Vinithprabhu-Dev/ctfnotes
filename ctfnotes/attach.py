"""Attach files, such as screenshots and scripts, to a challenge."""

import os
import shutil

from . import challenges as ch
from .store import DIRNAME, NotesError, now


def attach(root, data, name, source):
    """Copy `source` into .ctfnotes/files/<slug>/ and record it. Returns the stored relative path."""
    slug, chal = ch.get(data, name)
    if not os.path.isfile(source):
        raise NotesError("no such file: %s" % source)
    filename = os.path.basename(source)
    relative = os.path.join(DIRNAME, "files", slug, filename)
    target = os.path.join(root, relative)
    if os.path.exists(target):
        raise NotesError("%s is already attached to %r" % (filename, chal["name"]))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(source, target)
    chal.setdefault("files", []).append({"path": relative.replace(os.sep, "/"), "added": now()})
    return relative
