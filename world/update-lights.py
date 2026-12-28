"""Reads the public contribution calendar and redraws lights-on.svg.

If the page cannot be read, it stops with an error and leaves the old drawing alone.
"""
import json
import pathlib
import re
import runpy
import sys
import urllib.request

HERE = pathlib.Path(__file__).parent
URL = "https://github.com/users/5hivanshu/contributions"


def parse(page):
    dates = {}
    for cell in re.findall(r"<td\b[^>]*>", page):
        day, name = re.search(r'data-date="([\d-]+)"', cell), re.search(r'\bid="([^"]+)"', cell)
        if day and name:
            dates[name[1]] = day[1]
    counts = {}
    for name, text in re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>\s*([^<]*)', page):
        found = re.match(r"(No|[\d,]+) contributions?\b", text)
        if name in dates and found:
            counts[dates[name]] = 0 if found[1] == "No" else int(found[1].replace(",", ""))
    return dict(sorted(counts.items())[-14:])


if __name__ == "__main__":
    request = urllib.request.Request(URL, headers={"User-Agent": "5hivanshu-profile"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        days = parse(answer.read().decode("utf-8"))
    if len(days) != 14:
        sys.exit(f"Expected 14 days, found {len(days)}. The calendar page may have changed.")
    (HERE / "lights-on.json").write_text(json.dumps(days, indent=1) + "\n", encoding="utf-8")
    runpy.run_path(str(HERE / "lights-on.py"), run_name="__main__")
    print(days)
