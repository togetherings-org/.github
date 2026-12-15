"""Write the lists on the organization's profile page (profile/README.md) from the website's catalogue.

    python tools/make_profile.py                                   read https://faya.togetherings.org/catalogue.json
    python tools/make_profile.py --catalogue tests/fixtures/catalogue.json
    python tools/make_profile.py --check                           exit 1 if the page isn't up to date

The website (togetherings-org.github.io) is the one place that knows what's a lesson, a game, or a tool: its build
writes catalogue.json from each game's own manifest. This only rewrites the part of the page between the two
markers; everything else in profile/README.md is written by hand. Standard library only.
"""

import argparse
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGUE_URL = "https://faya.togetherings.org/catalogue.json"
START = "<!-- lists:start (written by tools/make_profile.py from the website's catalogue: don't edit by hand) -->"
END = "<!-- lists:end -->"

# Each category's table: its heading, the first column, what the second column says, and the word for its site link.
TABLES = [
    ("lesson", "Lessons", "Lesson", "What you learn", "Play"),
    ("game", "Games", "Game", "What you do", "Play"),
    ("tool", "Tools", "Tool", "What it does", "Try it"),
]


def read_catalogue(where):
    if where.startswith("http"):
        request = urllib.request.Request(where, headers={"User-Agent": "togetherings-profile"})
        with urllib.request.urlopen(request, timeout=30) as r:
            return json.load(r)
    with open(where, encoding="utf-8") as f:
        return json.load(f)


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def join(names):
    """A, B, and C (with the Oxford comma); A and B; A."""
    if len(names) < 3:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def lists(catalogue):
    """The Markdown between the markers."""
    items = catalogue["items"]
    out = []
    for category, heading, first, second, play in TABLES:
        mine = [i for i in items if i.get("category") == category]
        if not mine:
            continue
        out += ["## " + heading, "", "| %s | %s | |" % (first, second), "|---|---|---|"]
        for i in mine:
            links = []
            if i.get("site"):
                links.append("[%s](%s)" % ("Learn more" if i.get("kind") == "listing" else play, i["site"]))
            links.append("[Code](%s)" % i["repo_url"])
            out.append("| **%s** | %s | %s |" % (cell(i["title"]["en"]), cell(i["description"]["en"]), " · ".join(links)))
        server = [i["title"]["en"] for i in mine if i.get("type") == "server"]
        if server:
            out += ["", "%s %s on an Edugame Hub server." % (join(server), "plays" if len(server) == 1 else "play")]
        out.append("")
    make = [i for i in items if i.get("category") == "make"]
    if make:
        out += ["## Make your own", ""]
        for i in make:
            out.append("- **[%s](%s):** %s" % (i["title"]["en"], i["repo_url"], cell(i["description"]["en"])))
        out += ["", "Games made with Edugame Kit belong to the people who make them.", ""]
    return "\n".join(out).rstrip() + "\n"


def update(page, catalogue):
    """The page with its lists replaced. The markers must be there."""
    if START not in page or END not in page:
        raise SystemExit("profile/README.md needs the two markers:\n%s\n%s" % (START, END))
    before, rest = page.split(START, 1)
    _old, after = rest.split(END, 1)
    return before + START + "\n\n" + lists(catalogue) + "\n" + END + after


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the profile page's lists from the website's catalogue.")
    parser.add_argument("--catalogue", default=CATALOGUE_URL, help="the catalogue's address or file")
    parser.add_argument("--readme", default=os.path.join(ROOT, "profile", "README.md"))
    parser.add_argument("--check", action="store_true", help="only say whether the page is up to date")
    args = parser.parse_args(argv)
    with open(args.readme, encoding="utf-8") as f:
        page = f.read()
    new = update(page, read_catalogue(args.catalogue))
    if new == page:
        print("The profile page is up to date.")
        return 0
    if args.check:
        print("The profile page isn't up to date: run tools/make_profile.py.")
        return 1
    with open(args.readme, "w", encoding="utf-8") as f:
        f.write(new)
    print("Wrote %s." % args.readme)
    return 0


if __name__ == "__main__":
    sys.exit(main())
