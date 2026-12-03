"""Turn the notes for an event into Markdown writeups."""

from . import challenges as ch
from .timer import fmt


def challenge_section(chal, include_flag=True):
    lines = ["## %s" % chal["name"], "",
             "- Category: %s" % chal["category"],
             "- Points: %d" % chal["points"],
             "- Status: %s" % chal["status"]]
    if chal.get("seconds"):
        lines.append("- Time spent: %s" % fmt(chal["seconds"]))
    if chal.get("tags"):
        lines.append("- Tags: %s" % ", ".join(chal["tags"]))
    if chal["status"] == "solved" and include_flag and chal["flag"]:
        lines.append("- Flag: `%s`" % chal["flag"])
    lines.append("")
    if chal.get("files"):
        lines.append("### Files")
        lines.append("")
        for item in chal["files"]:
            lines.append("- [%s](%s)" % (item["path"].rsplit("/", 1)[-1], item["path"]))
        lines.append("")
    if chal["notes"]:
        lines.append("### Notes")
        lines.append("")
        for note in chal["notes"]:
            lines.append("- %s (%s)" % (note["text"], note["at"][:10]))
    else:
        lines.append("_No notes yet._")
    lines.append("")
    return "\n".join(lines)


def event_report(data, include_flags=True):
    """A full Markdown report: summary table, then one section per challenge."""
    totals = ch.stats(data)
    overall = totals["overall"]
    lines = ["# %s" % data["event"], "",
             "Solved %d of %d challenges, %d of %d points." % (
                 overall["solved"], overall["total"], overall["earned"], overall["points"]),
             "", "| Category | Solved | Points |", "| --- | --- | --- |"]
    for name in sorted(totals["categories"]):
        row = totals["categories"][name]
        lines.append("| %s | %d/%d | %d/%d |" % (name, row["solved"], row["total"], row["earned"], row["points"]))
    lines.append("")
    for _, chal in ch.listing(data):
        lines.append(challenge_section(chal, include_flags))
    return "\n".join(lines).rstrip() + "\n"
