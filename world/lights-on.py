"""Draws lights-on.svg: one building per day, one lit window per contribution.

Reads world/lights-on.json, {"YYYY-MM-DD": count}, and draws the last 14 days.
Needs only Python's standard library.
"""
import json
import pathlib
import random
import re

HERE = pathlib.Path(__file__).parent
W, H, BASE = 300, 100, 89
SPAN, WIDE, LEFT = 21, 20, 3  # distance between buildings, their width, the first one's x
SECONDS, START, END = 28, -24, 345
COLUMNS, MAX_ROWS = 5, 12
FONT = {  # 3 x 5 pixels, one number per row, bits from left to right
    "0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7), "3": (7, 1, 7, 1, 7), "4": (5, 5, 7, 1, 1),
    "5": (7, 4, 7, 1, 7), "6": (7, 4, 7, 5, 7), "7": (7, 1, 1, 2, 2), "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 7),
}


def number(value, centre, y):
    text = str(value)
    x = round(centre - (len(text) * 4 - 1) / 2)
    return "".join(
        f"M{x + i * 4 + c} {y + r}h1v1h-1z"
        for i, ch in enumerate(text) for r, bits in enumerate(FONT[ch]) for c in range(3) if bits >> (2 - c) & 1)


def cat():
    source = (HERE.parent / "orbit" / "cat.svg").read_text(encoding="utf-8")
    body = re.search(r'<g class="body">.*?</g>\s*</g>\s*(?=<g class="sleep">)', source, re.S).group(0)
    return ('<g fill="#f5f5f2" stroke="#0a1220" stroke-width="1.4" stroke-linejoin="round" paint-order="stroke">'
            f"{body}</g>")


def draw(days):
    days = sorted(days.items())[-14:]
    rnd = random.Random(4)
    per_window = max(1, -(-max(n for _, n in days) // (COLUMNS * MAX_ROWS)))
    windows = [-(-n // per_window) for _, n in days]
    roofs = [BASE - 5 - 4 * -(-w // COLUMNS) for w in windows]

    def roof(i):
        return roofs[min(max(i, 0), len(roofs) - 1)]

    def cat_y(centre):  # walks on each roof and hops across the edges
        i = round((centre - LEFT - WIDE / 2) / SPAN)
        edge = LEFT + WIDE / 2 + (i + (0.5 if centre > LEFT + WIDE / 2 + i * SPAN else -0.5)) * SPAN
        a, b = (i, i + 1) if edge > LEFT + WIDE / 2 + i * SPAN else (i - 1, i)
        u = (centre - edge + 6) / 12
        if not 0 < u < 1:
            return roof(i)
        smooth = u * u * (3 - 2 * u)
        return roof(a) + (roof(b) - roof(a)) * smooth - 4 * (5 + abs(roof(b) - roof(a)) * 0.22) * u * (1 - u)

    steps = 220
    walk = "".join(
        f"{100 * s / steps:.2f}%{{transform:translate({x:.1f}px,{cat_y(x + 10) - 14:.1f}px)}}"
        for s in range(steps + 1) for x in [START + (END - START) * s / steps])

    towers, dark, groups, css = "", "", "", ""
    for i, ((day, count), lit, top) in enumerate(zip(days, windows, roofs)):
        x = LEFT + i * SPAN
        towers += f"M{x} {top}h{WIDE}V{BASE}h-{WIDE}z"
        shape = ""
        for k in range(lit):
            shape += f"M{x + 1 + k % COLUMNS * 4} {top + 3 + k // COLUMNS * 4}h2v2h-2z"
        dark += shape
        at = 100 * (x + WIDE / 2 - 10 - START) / (END - START)
        css += f"@keyframes l{i}{{0%,{at:.1f}%{{opacity:0}}{at + .1:.1f}%,97%{{opacity:1}}100%{{opacity:0}}}}.l{i}{{animation:l{i} {SECONDS}s linear infinite}}"
        if count:
            late = at + 5
            css += f"@keyframes n{i}{{0%,{late:.1f}%{{opacity:0}}{late + .8:.1f}%,97%{{opacity:1}}100%{{opacity:0}}}}.n{i}{{animation:n{i} {SECONDS}s linear infinite}}"
            colour = ("#ffd27d", "#ffe9b0", "#ffb454")[i % 3]
            groups += f'<path class="l{i}" fill="{colour}" d="{shape}"/><path class="n{i}" fill="#f5f5f2" d="{number(count, x + WIDE / 2, top - 8)}"/>'

    labels = "".join(number(int(day[-2:]), LEFT + i * SPAN + WIDE / 2, 93) for i, (day, _) in enumerate(days))
    bands = ("#081226", "#0a1730", "#0d1f3a", "#112945", "#173650", "#20465a")
    sky = ""
    for i, colour in enumerate(bands):
        y = i * 15
        sky += f'<path fill="{colour}" d="M0 {y}h{W}v{H - y}H0z"/>'
        if i:  # a checkered edge between two bands of sky
            sky += f'<path fill="{colour}" d="' + "".join(f"M{x} {y - 1}h1v1h-1z" for x in range(0, W, 2)) + "".join(f"M{x} {y - 3}h1v1h-1z" for x in range(1, W, 4)) + '"/>'
    stars = "".join(f'<path class="s s{i % 3}" d="M{rnd.randrange(3, 297)} {rnd.randrange(3, 60)}h1v1h-1z"/>' for i in range(60))
    far, x = "", 0
    while x < W:
        w = rnd.randrange(8, 19)
        far += f"M{x} {BASE - rnd.randrange(6, 26)}h{w}V{BASE}h-{w}z"
        x += w
    moon = "".join(f"M{38 - w} {y}h{2 * w}v1h-{2 * w}z" for y in range(8, 27) for w in [round((9.5 ** 2 - (y - 17) ** 2) ** .5)])
    total = sum(n for _, n in days)
    title = f"A city at night, one building for each of the last 14 days. A white cat jumps across the roofs and one window lights up for each of {total} contributions."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="1200" height="400" shape-rendering="crispEdges" role="img" aria-label="{title}">
<style>@keyframes walk{{{walk}}}@keyframes tw{{50%{{opacity:.15}}}}@keyframes step{{50%{{transform:translateX(2px)}}}}@keyframes swish{{50%{{transform:translateY(2px)}}}}@keyframes blink{{0%,93%,100%{{opacity:0}}94%,99%{{opacity:1}}}}
.cat{{transform:translate({LEFT + 13 * SPAN}px,{roofs[13] - 14}px);animation:walk {SECONDS}s linear infinite}}.s{{fill:#dff3ef;animation:tw 3s steps(4) infinite}}.s1{{animation-delay:-1s}}.s2{{animation-delay:-2s;animation-duration:4.4s}}
.feet{{animation:step .44s steps(1) -.22s infinite}}.legs{{animation:step .44s steps(1) infinite}}.tail{{animation:swish 1.2s steps(2) infinite}}.blink{{opacity:0;animation:blink 3.2s steps(1) infinite}}
{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="k"><path d="M3 0H297V1H299V3H300V97H299V99H297V100H3V99H1V97H0V3H1V1H3z"/></clipPath><g clip-path="url(#k)">
{sky}{stars}<path fill="#ffe9b0" d="{moon}"/><path fill="#f0d08f" d="M33 13h3v2h-3zM40 19h4v3h-4zM34 21h2v1h-2z"/><path fill="#1b3a50" d="{far}"/>
<path fill="#0a1220" stroke="#2c4258" stroke-width=".5" d="{towers}"/><path fill="#1a2c42" d="{dark}"/>{groups}
<path fill="#060c16" d="M0 {BASE}h{W}v{H - BASE}H0z"/><path fill="#2c4258" d="M0 {BASE}h{W}v1H0z"/><path fill="#8aa5b5" d="{labels}"/><g class="cat">{cat()}</g></g></svg>
'''


if __name__ == "__main__":
    counts = json.loads((HERE / "lights-on.json").read_text(encoding="utf-8"))
    (HERE / "lights-on.svg").write_text(draw(counts), encoding="utf-8")
