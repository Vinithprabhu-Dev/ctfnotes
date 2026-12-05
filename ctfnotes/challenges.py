"""Operations on the challenges of an event. Pure functions over the loaded data."""

from .store import NotesError, now, slugify

STATUSES = ("todo", "working", "solved", "stuck")


def get(data, name):
    slug = slugify(name)
    try:
        return slug, data["challenges"][slug]
    except KeyError:
        raise NotesError("no challenge called %r" % name)


def add(data, name, category="misc", points=0):
    slug = slugify(name)
    if slug in data["challenges"]:
        raise NotesError("challenge %r already exists" % name)
    if points < 0:
        raise NotesError("points cannot be negative")
    data["challenges"][slug] = {
        "name": name.strip(), "category": category.strip().lower() or "misc",
        "points": points, "status": "todo", "flag": None,
        "notes": [], "added": now(), "solved_at": None,
    }
    return slug


def set_status(data, name, status):
    if status not in STATUSES:
        raise NotesError("status must be one of: %s" % ", ".join(STATUSES))
    _, chal = get(data, name)
    if chal["status"] == "solved" and status != "solved":
        raise NotesError("%r is already solved" % chal["name"])
    chal["status"] = status
    return chal



def rename(data, old, new):
    old_slug, chal = get(data, old)
    new_slug = slugify(new)
    if new_slug != old_slug and new_slug in data["challenges"]:
        raise NotesError("challenge %r already exists" % new)
    chal["name"] = new.strip()
    if new_slug != old_slug:
        data["challenges"][new_slug] = data["challenges"].pop(old_slug)
    return old_slug, new_slug

def flag_matches(flag_format, flag):
    """Check a flag against a format like 'picoCTF{...}' where ... stands for any text."""
    if "..." not in flag_format:
        return flag == flag_format
    prefix, _, suffix = flag_format.partition("...")
    return (flag.startswith(prefix) and flag.endswith(suffix)
            and len(flag) > len(prefix) + len(suffix))


def solve(data, name, flag):
    flag = flag.strip()
    if not flag:
        raise NotesError("flag is empty")
    _, chal = get(data, name)
    chal["flag"] = flag
    chal["status"] = "solved"
    chal["solved_at"] = now()
    return chal


def add_note(data, name, text):
    text = text.strip()
    if not text:
        raise NotesError("note is empty")
    _, chal = get(data, name)
    chal["notes"].append({"at": now(), "text": text})
    if chal["status"] == "todo":
        chal["status"] = "working"
    return chal


def add_tags(data, name, tags):
    """Add lowercase tags, skipping duplicates. Old files without tags still work."""
    _, chal = get(data, name)
    current = chal.setdefault("tags", [])
    for tag in tags:
        tag = tag.strip().lower()
        if tag and tag not in current:
            current.append(tag)
    return chal


def remove(data, name):
    slug, chal = get(data, name)
    del data["challenges"][slug]
    return chal


def stats(data):
    """Return totals per category and overall."""
    chals = data["challenges"].values()
    by_cat = {}
    for chal in chals:
        row = by_cat.setdefault(chal["category"], {"total": 0, "solved": 0, "points": 0, "earned": 0})
        row["total"] += 1
        row["points"] += chal["points"]
        if chal["status"] == "solved":
            row["solved"] += 1
            row["earned"] += chal["points"]
    overall = {key: sum(row[key] for row in by_cat.values()) for key in ("total", "solved", "points", "earned")}
    return {"categories": by_cat, "overall": overall}


def search(data, query):
    """Challenges whose name, category, tags, notes or flag contain the query.

    Returns [(slug, chal, matches)] where matches lists what hit, such as
    "name", "tag rsa" or "note: <text>". Matching is case-insensitive.
    """
    needle = query.strip().lower()
    if not needle:
        raise NotesError("search text is empty")
    rows = []
    for slug, chal in data["challenges"].items():
        matches = []
        if needle in chal["name"].lower() or needle in slug:
            matches.append("name")
        if needle in chal["category"].lower():
            matches.append("category")
        for tag in chal.get("tags", []):
            if needle in tag:
                matches.append("tag " + tag)
        for note in chal.get("notes", []):
            if needle in note["text"].lower():
                matches.append("note: " + note["text"])
        flag = chal.get("flag") or ""
        if needle in flag.lower():
            matches.append("flag")
        if matches:
            rows.append((slug, chal, matches))
    return rows


def listing(data, status=None, category=None, tag=None):
    """Challenges sorted by category then points (high first), optionally filtered."""
    rows = []
    for slug, chal in data["challenges"].items():
        if status and chal["status"] != status:
            continue
        if category and chal["category"] != category.lower():
            continue
        if tag and tag.lower() not in chal.get("tags", []):
            continue
        rows.append((slug, chal))
    return sorted(rows, key=lambda item: (item[1]["category"], -item[1]["points"], item[0]))
