# ctfnotes

Keep notes, flags and writeups for a CTF event in one small file, from the
command line. No dependencies, Python 3.10 or newer.

[![tests](https://github.com/Vinithprabhu-Dev/ctfnotes/actions/workflows/tests.yml/badge.svg)](https://github.com/Vinithprabhu-Dev/ctfnotes/actions/workflows/tests.yml)

## Install

```
git clone https://github.com/Vinithprabhu-Dev/ctfnotes
cd ctfnotes
pip install .
```

## Use

```
mkdir picoctf && cd picoctf
ctfnotes init "picoCTF 2026"
ctfnotes add "Baby RSA" -c crypto -p 100
ctfnotes note "baby rsa" n is tiny, try factoring
ctfnotes solve "baby rsa" "flag{example}"
ctfnotes list
ctfnotes stats
ctfnotes report -o writeup.md
ctfnotes report --no-flags -o shareable.md
```

Challenge names are matched case-insensitively, so `"Baby RSA"` and
`baby-rsa` are the same challenge. Commands work from any subdirectory of the
event folder. Data lives in `.ctfnotes/event.json`, written atomically.

## Commands

| Command | What it does |
| --- | --- |
| `init NAME [--flag-format F]` | Start an event; with a format like `picoCTF{...}`, `solve` warns on typos |
| `add NAME -c CATEGORY -p POINTS` | Add a challenge |
| `note NAME TEXT...` | Add a note, moves `todo` to `working` |
| `status NAME STATUS` | todo, working, solved or stuck |
| `solve NAME FLAG` | Record the flag and mark solved |
| `tag NAME TAG...` | Add tags such as rsa or sqli |
| `writeup NAME [--no-flags]` | Write one challenge to `writeups/<name>.md` |
| `import FILE` | Add challenges from JSON (plain list or CTFd export), skips existing |
| `export [-o FILE]` | Dump the whole event as JSON, the counterpart to `import` |
| `attach NAME FILE` | Copy a file into the event and link it in the writeup |
| `start NAME` / `stop` | Time a challenge, shown in `list` and writeups |
| `rm NAME` | Remove a challenge |
| `rename OLD NEW` | Rename a challenge, keeping its notes, flag and timer |
| `search TEXT... [--json]` | Find challenges by text in names, notes, tags or flags |
| `list [--status S] [--category C] [--tag T] [--json]` | List challenges |
| `stats [--json]` | Solved counts and points per category |
| `report [-o FILE] [--no-flags]` | Markdown report of the whole event |

## Tests

```
python3 -m unittest
```

## Licence

MIT
