"""Draws station.svg: contribution numbers on a departure board, languages as the wagons of a train.

Reads calendar.json, languages.json and glyphs.json. Needs only Python's standard library.
"""
import datetime
import json
import pathlib
import random
import re
import runpy

HERE = pathlib.Path(__file__).parent
W, H = 1200, 460
FONT = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
PIXELS = runpy.run_path(str(HERE / "lights-on.py"))["FONT"]  # the same digits as on the city
COLOURS = {"Python": "#4fb39b", "JavaScript": "#f2c94c", "TypeScript": "#5b9bea", "C#": "#9b7fe0", "CSS": "#ef7fae",
           "Rust": "#e8875a", "HTML": "#e4483a", "Java": "#d9a05b", "Other": "#8aa5b5"}


def width(text, size):
    return sum(FONT["glyphs"][ch][0] for ch in text) * size / FONT["em"]


def write(text, x, y, size, fill, anchor="start"):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(text, size)
    scale, out, pen = size / FONT["em"], "", 0
    for ch in text:
        advance, shape = FONT["glyphs"][ch]
        if shape:
            out += f'<path transform="translate({pen} 0)" d="{shape}"/>'
        pen += advance
    return f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({scale:.4f} {-scale:.4f})">{out}</g>'


def digit_shape(digit, x, y, dot=12):
    return '<path fill="#ffd27d" d="' + "".join(
        f"M{x + c * dot:.0f} {y + r * dot}h{dot}v{dot}h-{dot}z"
        for r, bits in enumerate(PIXELS[digit]) for c in range(3) if bits >> (2 - c) & 1) + '"/>'


def nice(day):
    day = datetime.date.fromisoformat(day)
    return f"{day.day} {day:%b}"


def plural(n):
    return "day" if n == 1 else "days"


def numbers(days):
    """Total, current streak, longest streak and busiest day. A quiet today does not end a streak."""
    order = sorted(days)
    run, longest, last = 0, 0, None
    for day in order:
        run = run + 1 if days[day] else 0
        if run > longest:
            longest, last = run, day
    recent = order[:-1] if order and not days[order[-1]] else order
    current = 0
    for day in reversed(recent):
        if not days[day]:
            break
        current += 1
    best = max(order, key=lambda d: days[d])
    when = "none yet"
    if longest:
        first = (datetime.date.fromisoformat(last) - datetime.timedelta(longest - 1)).isoformat()
        when = nice(first) if longest == 1 else f"{nice(first)} - {nice(last)}"
    return [("Contributions", sum(days.values()), "in the last year"), ("Streak now", current, plural(current)),
            ("Longest streak", longest, when), ("Biggest day", days[best], nice(best) if days[best] else "none yet")]


def cat():
    source = (HERE.parent / "orbit" / "cat.svg").read_text(encoding="utf-8")
    body = re.search(r'<g class="body">.*?</g>\s*</g>\s*(?=<g class="sleep">)', source, re.S).group(0)
    return ('<g fill="#f5f5f2" stroke="#0a1220" stroke-width="1.4" stroke-linejoin="round" paint-order="stroke" shape-rendering="crispEdges">'
            f"{body}</g>")


def draw(days, languages):
    rnd = random.Random(3)
    board, css = "", ""
    stats = numbers(days)
    n = 0
    for column, (label, value, note) in enumerate(stats):
        middle = 40 + 280 * column + 140
        text = str(value)
        left = middle - (len(text) * 60 - 8) / 2
        for i, digit in enumerate(text):
            x = left + i * 60
            reel = [str(rnd.randrange(10)) for _ in range(5)] + [digit]
            strip = "".join(digit_shape(d, x + 8, 72 - 84 * (len(reel) - 1 - k)) for k, d in enumerate(reel))
            board += (f'<path fill="#141f2e" d="M{x} 60h52v84h-52z"/><clipPath id="d{n}"><path d="M{x} 60h52v84h-52z"/></clipPath>'
                      f'<g clip-path="url(#d{n})"><g class="reel" style="animation-delay:{n * .12 - 1:.2f}s">{strip}</g></g><path fill="#05090f" d="M{x} 101h52v2h-52z"/>')
            n += 1
        board += write(label, middle, 186, 32, "#f5f5f2", "middle") + write(note, middle, 218, 25, "#8aa5b5", "middle")
        if column:
            board += f'<path fill="#1c2b3d" d="M{40 + 280 * column - 2} 60h4v156h-4z"/>'

    share = languages["share"]
    names = list(share)
    room, least = 1000, 64  # wagons keep a minimum width so small languages stay visible
    small = [k for k in names if share[k] / 100 * room < least]
    rest = room - least * len(small)
    big = sum(share[k] for k in names if k not in small)
    x, train = 100, ""
    for name in names:
        w = least if name in small else round(rest * share[name] / big / 4) * 4
        colour = COLOURS.get(name, "#8aa5b5")
        body = w - 6
        train += f'<path fill="{colour}" d="M{x + 4} 292h{body - 8}v4h4v56h-{body}v-56h4z"/><path fill="#0a1220" opacity=".28" d="M{x} 340h{body}v12h-{body}z"/>'
        panes = max(1, (body - 16) // 40)
        gap = (body - panes * 24) / (panes + 1)
        train += '<path fill="#fff1d0" d="' + "".join(f"M{x + gap + i * (24 + gap):.0f} 306h24v20h-24z" for i in range(panes)) + '"/>'
        train += f'<path fill="#0a1220" d="M{x + 8} 352h16v8h-16zM{x + body - 24} 352h16v8h-16z"/>'
        x += w
    train += (f'<path fill="#e4483a" d="M{x} 292h40v4h8v8h8v12h8v36h-64z"/><path fill="#fff1d0" d="M{x + 28} 306h20v18h-20z"/>'
              f'<path fill="#fff6c8" d="M{x + 56} 332h8v10h-8z"/><path fill="#0a1220" d="M{x + 8} 352h16v8h-16zM{x + 40} 352h16v8h-16z"/>')

    size = 28
    entries = [(name, f"{name} {share[name]:g}%") for name in names]
    rows, legend = [entries[:4], entries[4:]], ""
    for r, row in enumerate(rows):
        widths = [26 + width(t, size) for _, t in row]
        space = 44
        pen = (W - sum(widths) - space * (len(row) - 1)) / 2
        for (name, t), w in zip(row, widths):
            y = 412 + r * 34
            legend += f'<path fill="{COLOURS.get(name, "#8aa5b5")}" d="M{pen:.0f} {y - 16}h16v16h-16z"/>' + write(t, pen + 26, y, size, "#f5f5f2")
            pen += w + space

    spoken = ", ".join(f"{label.lower()} {value} ({note})" for label, value, note in stats)
    mix = ", ".join(f"{k} {v:g}%" for k, v in share.items())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A railway departure board: {spoken}. Below it, a train whose wagons are languages: {mix}.">
<style>@keyframes reel{{0%{{transform:translateY(420px)}}7%,100%{{transform:translateY(0)}}}}@keyframes ride{{0%{{transform:translateX(-1240px)}}12%,90%{{transform:translateX(0)}}100%{{transform:translateX(1240px)}}}}@keyframes swish{{50%{{transform:translateY(2px)}}}}@keyframes blink{{0%,93%,100%{{opacity:0}}94%,99%{{opacity:1}}}}
.reel{{animation:reel 16s cubic-bezier(.2,.7,.3,1) infinite}}.ride{{animation:ride 24s cubic-bezier(.4,0,.3,1) infinite -3s}}.tail{{animation:swish 1.2s steps(2) infinite}}.blink{{opacity:0;animation:blink 3.2s steps(1) infinite}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="k"><path d="M12 0H1188V4H1196V12H1200V448H1196V456H1188V460H12V456H4V448H0V12H4V4H12z"/></clipPath><g clip-path="url(#k)">
<path fill="#0f1c2c" d="M0 0h{W}v{H}H0z"/><path fill="#16283c" d="M0 252h{W}v116H0z"/><path fill="#1e3750" d="M0 252h{W}v4H0z"/>
<path fill="#2c4258" d="M120 0h8v32h-8zM1072 0h8v32h-8zM28 28h1144v212H28z"/><path fill="#080e17" d="M36 36h1128v196H36z"/>{board}
<path fill="#3a5068" d="M0 360h{W}v4H0z"/><g class="ride">{train}<g transform="translate(150 236) scale(4)">{cat()}</g></g>
<path fill="#0a1220" d="M0 368h{W}v92H0z"/><path fill="#f2c94c" d="M0 368h{W}v4H0z"/>{legend}</g></svg>
'''


if __name__ == "__main__":
    load = lambda name: json.loads((HERE / name).read_text(encoding="utf-8"))
    (HERE / "station.svg").write_text(draw(load("calendar.json"), load("languages.json")), encoding="utf-8")
