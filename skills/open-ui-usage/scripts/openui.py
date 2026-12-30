#!/usr/bin/env python3
"""Search the Open UI library and turn its recordings into frames an agent can look at.

  openui.py tags
  openui.py apps [words] [--category C] [--tag T]
  openui.py search [words] [--tag T]... [--app A] [--category C] [--section S]
  openui.py show CODE
  openui.py frames CODE [--from S] [--to S] [--fps N] [--out DIR]

Reads the checkout this file lives in, or $OPENUI_ROOT. Without a checkout it
downloads only the files it needs from GitHub into ~/.cache/open-ui.
Needs Python 3.9+. `frames` also needs ffmpeg.
"""
import argparse
import collections
import json
import os
import shutil
import subprocess
import sys
import textwrap
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

REPO = os.environ.get("OPENUI_REPO", "miikeyanderson/open-ui")
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "open-ui" / REPO
SECTIONS = ("shots", "appsites", "motion")
SHEET_COLUMNS, SHEET_ROWS, TILE = 4, 3, 480
MAX_FRAMES = 120


def find_root():
    if os.environ.get("OPENUI_ROOT"):
        root = Path(os.environ["OPENUI_ROOT"]).expanduser()
        if not (root / "library/index").is_dir():
            sys.exit(f"OPENUI_ROOT={root} is not an Open UI checkout (no library/index).")
        return root
    for parent in Path(__file__).resolve().parents:
        if (parent / "library/index/shots.json").exists():
            return parent
    return None


ROOT = find_root()


def fetch(path):
    """Return a local copy of a repository file, downloading it if the checkout lacks it."""
    if ROOT and (ROOT / path).exists():
        return ROOT / path
    local = CACHE / path
    if not local.exists():
        url = f"https://raw.githubusercontent.com/{REPO}/main/{urllib.parse.quote(path)}"
        print(f"downloading {url}", file=sys.stderr)
        local.parent.mkdir(parents=True, exist_ok=True)
        partial = local.with_name(local.name + ".part")
        try:
            with urllib.request.urlopen(url, timeout=120) as response, partial.open("wb") as out:
                shutil.copyfileobj(response, out)
        except OSError as error:
            partial.unlink(missing_ok=True)
            sys.exit(f"Could not download {url}: {error}")
        partial.rename(local)
    return local


def load(section):
    return json.loads(fetch(f"library/index/{section}.json").read_text(encoding="utf-8"))


def fold(text):
    """Lowercase without accents, so 'pokemon' finds 'Pokémon' however it is encoded."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()


def tags(record):
    return record["Interaction"] + record["motion_tags"]


def description(record):
    fields = record["fields"]
    return fields.get("Long Description") or fields.get("Short Description") or fields.get("Intro") or ""


def video(record):
    return next(m for m in record["media"] if m["file"].endswith(".mp4"))


def score(record, words):
    """Every word must appear somewhere. Title and app hits outrank tags, tags outrank prose."""
    places = (
        (4, fold(f"{record['title']} {record['app']}")),
        (2, fold(" ".join(tags(record)))),
        (1, fold(description(record))),
    )
    total = 0
    for word in words:
        best = max((weight for weight, text in places if word in text), default=0)
        if not best:
            return 0
        total += best
    return total


def stems(words):
    """'streaks' should find 'streak'."""
    lowered = [w for phrase in words for w in fold(phrase).split()]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in lowered]


def check_tags(wanted, records):
    known = {t.lower(): t for r in records for t in tags(r)}
    for tag in wanted:
        if tag.lower() not in known:
            close = [name for key, name in sorted(known.items()) if tag.lower() in key or key in tag.lower()]
            hint = f" Close: {', '.join(close)}." if close else ""
            sys.exit(f"No tag '{tag}'.{hint} Run `tags` for the full list.")


def keep(record, args):
    have = {t.lower() for t in tags(record)}
    return all(t.lower() in have for t in args.tag) and (
        not args.category or (record["Category"] or "").lower() == args.category.lower()
    )


def check_category(category, records):
    names = sorted({r["Category"] for r in records if r["Category"]})
    if category and category.lower() not in {n.lower() for n in names}:
        sys.exit(f"No category '{category}'. Choose from: {', '.join(names)}.")


def cmd_tags(_):
    counts = collections.Counter(t for r in load("shots") for t in set(tags(r)))
    print(" · ".join(f"{t} {n}" for t, n in counts.most_common()))


def cmd_apps(args):
    shots, apps = load("shots"), load("apps")
    check_tags(args.tag, shots)
    check_category(args.category, apps)
    clips = collections.Counter(r["app"] for r in shots if keep(r, argparse.Namespace(tag=args.tag, category=None)))
    words = stems(args.words)
    hits = [
        r for r in apps
        if (not args.category or (r["Category"] or "").lower() == args.category.lower())
        and (not args.tag or clips[r["app"]])
        and all(w in fold(f"{r['app']} {r['Category']} {description(r)}") for w in words)
    ]
    hits.sort(key=lambda r: (-clips[r["app"]], r["app"].lower()))
    label = f"clips tagged {' + '.join(args.tag)}" if args.tag else "clips"
    for r in hits[: args.limit]:
        print(f"{r['reference_code']}  {r['app']}  ({r['Category']}, {clips[r['app']]} {label})\n    {description(r)}")
    print(f"\n{min(len(hits), args.limit)} of {len(hits)} apps")


def cmd_search(args):
    records = [r for s in (SECTIONS if args.section == "all" else (args.section,)) for r in load(s)]
    check_tags(args.tag, records)
    check_category(args.category, records)
    if args.app:
        exact = [r for r in records if fold(r["app"]) == fold(args.app)]
        records = exact or [r for r in records if fold(args.app) in fold(r["app"])]
        if not records:
            sys.exit(f"No clips for app '{args.app}'. Try `apps {args.app}`.")
    words = stems(args.words)
    ranked = [(score(r, words) if words else 1, r) for r in records if keep(r, args)]
    ranked = [pair for pair in ranked if pair[0]]
    ranked.sort(key=lambda pair: (-pair[0], -(pair[1]["fields"].get("Created") or 0)))
    for _, r in ranked[args.offset : args.offset + args.limit]:
        watch = " · Apple Watch" if r["fields"].get("is it a Watch?") else ""
        print(f"{r['reference_code']}  {r['title']}  ({r['app']}, {float(video(r)['quality']['duration']):.1f} s{watch})")
        print(f"    {textwrap.shorten(description(r), 160, placeholder=' …')}")
        print(f"    {', '.join(tags(r))}")
    shown = len(ranked[args.offset : args.offset + args.limit])
    print(f"\n{shown} of {len(ranked)} clips" + (f", from {args.offset}" if args.offset else ""))
    if not ranked:
        print("Every word must match. Drop a word, or use one --tag instead.")


def lookup(code):
    for section in SECTIONS:
        for record in load(section):
            if record["reference_code"] == code:
                return record
    if any(r["reference_code"] == code for r in load("apps")):
        sys.exit(f"{code} is an app, not a recording. Use `show {code}`, then pick a clip from its guide.")
    sys.exit(f"No Open UI reference {code}.")


def cmd_show(args):
    guide = fetch(f"guides/references/{args.code}/DESIGN.md")
    print(guide.read_text(encoding="utf-8"))
    print(f"\nGuide: {guide}")


def cmd_frames(args):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required for frames (macOS: brew install ffmpeg).")
    record = lookup(args.code)
    clip = video(record)
    length = float(clip["quality"]["duration"])
    end = min(args.end if args.end is not None else length, length)
    if not 0 <= args.start < end:
        sys.exit(f"Pick a range inside the clip: 0 to {length:.2f} s.")
    if args.fps is None:
        args.fps = min(4, int(MAX_FRAMES / (end - args.start) * 10) / 10)
    if args.fps <= 0:
        sys.exit("--fps must be above 0.")
    if args.zoom < 1:
        sys.exit("--zoom must be 1 or more.")
    count = max(1, int((end - args.start) * args.fps + 1e-6))
    if count > MAX_FRAMES:
        sys.exit(f"{count} frames is too many to study at once (limit {MAX_FRAMES}). Narrow --from/--to or lower --fps.")
    source = fetch("library/" + clip["file"])
    out = Path(args.out) / args.code
    out.mkdir(parents=True, exist_ok=True)
    name = f"{args.start:.2f}-{end:.2f}s-{args.fps:g}fps" + (f"-{args.zoom:g}x" if args.zoom != 1 else "")
    for old in out.glob(f"{name}-*.png"):
        old.unlink()
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", str(args.start), "-t", str(end - args.start), "-i", str(source),
         "-vf", f"fps={args.fps}:round=down,crop=iw/{args.zoom}:ih/{args.zoom},scale={TILE}:{TILE}:force_original_aspect_ratio=decrease,"
                f"pad={TILE}:{TILE}:(ow-iw)/2:(oh-ih)/2,tile={SHEET_COLUMNS}x{SHEET_ROWS}:padding=4:color=red",
         "-frames:v", str(-(-count // (SHEET_COLUMNS * SHEET_ROWS))), str(out / f"{name}-%02d.png")],
        check=True,
    )
    numerator, denominator = map(int, clip["quality"]["avg_frame_rate"].split("/"))
    print(f"{record['title']} · {length:.2f} s · recorded at {numerator / denominator:g} fps")
    print(f"Read each sheet left to right, top to bottom. One tile = {1000 / args.fps:.0f} ms.")
    per_sheet = SHEET_COLUMNS * SHEET_ROWS
    for i, sheet in enumerate(sorted(out.glob(f"{name}-*.png"))):
        rows = [args.start + (i * per_sheet + r * SHEET_COLUMNS) / args.fps for r in range(SHEET_ROWS)]
        print(f"{sheet}  rows start at " + ", ".join(f"{t:.2f} s" for t in rows if t < end))
    print(f"Video: {source}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("tags", help="every interaction tag with its clip count").set_defaults(run=cmd_tags)

    apps = commands.add_parser("apps", help="find apps, most clips first")
    apps.add_argument("words", nargs="*")
    apps.set_defaults(run=cmd_apps)

    search = commands.add_parser("search", help="find recordings")
    search.add_argument("words", nargs="*")
    search.add_argument("--app")
    search.add_argument("--section", choices=(*SECTIONS, "all"), default="shots")
    search.add_argument("--offset", type=int, default=0)
    search.set_defaults(run=cmd_search)

    for command in (apps, search):
        command.add_argument("--tag", action="append", default=[], help="repeat to require several tags")
        command.add_argument("--category")
        command.add_argument("--limit", type=int, default=20)

    show = commands.add_parser("show", help="print one design guide")
    show.add_argument("code")
    show.set_defaults(run=cmd_show)

    frames = commands.add_parser("frames", help="write contact sheets of a recording")
    frames.add_argument("code")
    frames.add_argument("--from", dest="start", type=float, default=0)
    frames.add_argument("--to", dest="end", type=float)
    frames.add_argument("--fps", type=float, help="default 4, lower for clips over 30 s")
    frames.add_argument("--zoom", type=float, default=1, help="crop to the center, 2 = middle half")
    frames.add_argument("--out", default="research/open-ui")
    frames.set_defaults(run=cmd_frames)

    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.stderr.close()
