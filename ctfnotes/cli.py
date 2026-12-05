"""Command line interface for ctfnotes."""

import argparse
import json
import os
import sys

from . import __version__
from . import challenges as ch
from . import attach, importer, store, timer
from .writeup import challenge_section, event_report


def _open():
    root = store.find_root()
    return root, store.load(root)


def cmd_init(args):
    store.create(os.getcwd(), args.name, args.flag_format)
    print("created event %r in %s" % (args.name, os.getcwd()))


def cmd_add(args):
    root, data = _open()
    slug = ch.add(data, args.name, args.category, args.points)
    store.save(root, data)
    print("added %s" % slug)


def cmd_note(args):
    root, data = _open()
    ch.add_note(data, args.name, " ".join(args.text))
    store.save(root, data)


def cmd_tag(args):
    root, data = _open()
    ch.add_tags(data, args.name, args.tags)
    store.save(root, data)


def cmd_status(args):
    root, data = _open()
    ch.set_status(data, args.name, args.status)
    store.save(root, data)


def cmd_solve(args):
    root, data = _open()
    fmt = data.get("flag_format")
    if fmt and not ch.flag_matches(fmt, args.flag.strip()):
        print("ctfnotes: warning: flag does not match the format %s" % fmt, file=sys.stderr)
    chal = ch.solve(data, args.name, args.flag)
    store.save(root, data)
    print("solved %s (+%d)" % (chal["name"], chal["points"]))


def cmd_rm(args):
    root, data = _open()
    ch.remove(data, args.name)
    store.save(root, data)



def cmd_rename(args):
    root, data = _open()
    old_slug, new_slug = ch.rename(data, args.old, args.new)
    store.save(root, data)
    if old_slug != new_slug:
        print("renamed %s -> %s" % (old_slug, new_slug))
    else:
        print("renamed to %s" % data["challenges"][new_slug]["name"])

def cmd_search(args):
    _, data = _open()
    rows = ch.search(data, " ".join(args.text))
    if args.json:
        print(json.dumps([{"slug": slug, "name": chal["name"], "matches": matches}
                          for slug, chal, matches in rows], indent=2))
        return 0
    if not rows:
        print("no challenges match")
        return 1
    for slug, chal, matches in rows:
        print("%-24s %s" % (slug, ", ".join(matches)))
    return 0


def cmd_list(args):
    _, data = _open()
    rows = ch.listing(data, args.status, args.category, args.tag)
    if args.json:
        print(json.dumps([dict(chal, slug=slug) for slug, chal in rows], indent=2))
        return
    for slug, chal in rows:
        spent = timer.fmt(chal["seconds"]) if chal.get("seconds") else ""
        print("%-8s %-8s %5d  %-24s %s" % (chal["status"], chal["category"], chal["points"], slug, spent))


def cmd_stats(args):
    _, data = _open()
    result = ch.stats(data)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    for name in sorted(result["categories"]):
        row = result["categories"][name]
        print("%-10s %d/%d solved, %d/%d points" % (name, row["solved"], row["total"], row["earned"], row["points"]))
    total = result["overall"]
    print("%-10s %d/%d solved, %d/%d points" % ("total", total["solved"], total["total"], total["earned"], total["points"]))


def cmd_report(args):
    _, data = _open()
    text = event_report(data, include_flags=not args.no_flags)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


def cmd_writeup(args):
    root, data = _open()
    slug, chal = ch.get(data, args.name)
    text = challenge_section(chal, include_flag=not args.no_flags)
    folder = os.path.join(root, "writeups")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, slug + ".md")
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(text)
    print("wrote %s" % os.path.relpath(target))


def cmd_import(args):
    root, data = _open()
    if args.file == "-":
        text = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()
    added, skipped = importer.import_into(data, importer.parse(text))
    store.save(root, data)
    print("added %d, skipped %d already present" % (len(added), len(skipped)))


def cmd_export(args):
    root, data = _open()
    text = json.dumps(data, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("wrote %s" % args.output)
    else:
        print(text, end="")


def cmd_start(args):
    root, data = _open()
    timer.start(data, args.name)
    store.save(root, data)


def cmd_stop(args):
    root, data = _open()
    chal, seconds = timer.stop(data)
    store.save(root, data)
    label = chal["name"] if chal else "removed challenge"
    print("%s: +%s" % (label, timer.fmt(seconds)))


def cmd_attach(args):
    root, data = _open()
    stored = attach.attach(root, data, args.name, args.file)
    store.save(root, data)
    print("attached as %s" % stored)


def build_parser():
    parser = argparse.ArgumentParser(prog="ctfnotes", description="Notes, flags and writeups for CTF events.")
    parser.add_argument("--version", action="version", version="ctfnotes " + __version__)
    sub = parser.add_subparsers(dest="command", metavar="<command>")

    p = sub.add_parser("init", help="start tracking an event in this directory")
    p.add_argument("name")
    p.add_argument("--flag-format", help="for example 'picoCTF{...}', used to warn about typos")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add", help="add a challenge")
    p.add_argument("name")
    p.add_argument("-c", "--category", default="misc")
    p.add_argument("-p", "--points", type=int, default=0)
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("note", help="add a note to a challenge")
    p.add_argument("name")
    p.add_argument("text", nargs="+")
    p.set_defaults(func=cmd_note)

    p = sub.add_parser("tag", help="add tags such as rsa or sqli to a challenge")
    p.add_argument("name")
    p.add_argument("tags", nargs="+")
    p.set_defaults(func=cmd_tag)

    p = sub.add_parser("status", help="set a challenge status")
    p.add_argument("name")
    p.add_argument("status", choices=ch.STATUSES)
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("solve", help="record the flag and mark a challenge solved")
    p.add_argument("name")
    p.add_argument("flag")
    p.set_defaults(func=cmd_solve)

    p = sub.add_parser("rm", help="remove a challenge")
    p.add_argument("name")
    p.set_defaults(func=cmd_rm)


    p = sub.add_parser("rename", help="rename a challenge, keeping its notes, flag and timer")
    p.add_argument("old")
    p.add_argument("new")
    p.set_defaults(func=cmd_rename)

    p = sub.add_parser("search", help="find challenges by text in names, notes, tags or flags")
    p.add_argument("text", nargs="+")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("list", help="list challenges")
    p.add_argument("--status", choices=ch.STATUSES)
    p.add_argument("--category")
    p.add_argument("--tag")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("stats", help="solved counts and points per category")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("report", help="print a Markdown report of the event")
    p.add_argument("-o", "--output", help="write to a file instead of stdout")
    p.add_argument("--no-flags", action="store_true", help="leave flags out, for sharing")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("writeup", help="write one challenge to writeups/<name>.md")
    p.add_argument("name")
    p.add_argument("--no-flags", action="store_true")
    p.set_defaults(func=cmd_writeup)

    p = sub.add_parser("import", help="add challenges from a JSON file (or - for stdin)")
    p.add_argument("file")
    p.set_defaults(func=cmd_import)

    p = sub.add_parser("export", help="dump the whole event as JSON (backup or sharing)")
    p.add_argument("-o", "--output", help="write to this file instead of stdout")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("start", help="start the timer on a challenge")
    p.add_argument("name")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("stop", help="stop the running timer")
    p.set_defaults(func=cmd_stop)

    p = sub.add_parser("attach", help="copy a file into the event and link it to a challenge")
    p.add_argument("name")
    p.add_argument("file")
    p.set_defaults(func=cmd_attach)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args) or 0
    except store.NotesError as exc:
        print("ctfnotes: %s" % exc, file=sys.stderr)
        return 1
    except BrokenPipeError:
        return 0
    return 0
