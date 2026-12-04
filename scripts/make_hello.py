#!/usr/bin/env python3
"""Write the profile hero: assets/hello.svg (plays once in about 5 s, then holds)
and assets/hello-still.svg (its final frame). Stdlib only.

    python scripts/make_hello.py
"""
import random
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDLE = "whoisnaisu"
USER = "naisu@andromeda"
PROJECTS = ["glance", "openidea-wakatime", "protein-cal"]
W, H = 855, 292
P = 13                      # pitch of one pixel of the big word, px
Y0 = 84                     # top of the big word
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
INK = ["#a78bfa", "#60a5fa", "#f0abfc"]
EASE_OUT = "0.2 0.8 0.3 1"
STAR = "M0-10C1-3 3-1 10 0C3 1 1 3 0 10C-1 3-3 1-10 0C-3-1-1-3 0-10Z"

# timeline, seconds
TYPE1, FLY, LAND, TYPE2, LIST, READY, T_END = 0.4, 1.0, 2.75, 3.3, 4.2, 4.5, 4.9

# 7-row pixel font, only the letters the handle needs
GLYPHS = {
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "h": ["#....", "#....", "#.##.", "##..#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "i": [".#.", "...", "##.", ".#.", ".#.", ".#.", "###"],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "n": [".....", ".....", "#.##.", "##..#", "#...#", "#...#", "#...#"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
}


def layout():
    cells, x = [], 0
    for ch in HANDLE:
        rows = GLYPHS[ch]
        assert len(rows) == 7 and len({len(r) for r in rows}) == 1, f"bad glyph {ch!r}"
        cells += [(x + c, r) for r, row in enumerate(rows) for c, v in enumerate(row) if v == "#"]
        x += len(rows[0]) + 1
    return cells, x - 1


CELLS, COLS = layout()
X0 = (W - COLS * P) / 2
X1 = X0 + COLS * P


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def show(at):
    return f'<set attributeName="visibility" to="visible" begin="{n(at)}s"/>'


def fade_in(at, dur=0.3):
    return f'<animate attributeName="opacity" values="0;1" begin="{n(at)}s" dur="{n(dur)}s" fill="freeze"/>'


def typed(text, at, step):
    return "".join(f'<tspan visibility="hidden">{show(at + i * step)}{escape(c)}</tspan>'
                   for i, c in enumerate(text))


def line(y, body, at=None):
    hidden = f' visibility="hidden">{show(at)}' if at is not None else ">"
    return f'<text x="24" y="{y}" xml:space="preserve"{hidden}{body}</text>'


def prompt(cmd):
    return f'<tspan fill="#a78bfa">{USER}</tspan><tspan fill="#64748b">:~$ </tspan><tspan fill="#e2e8f0">{cmd}</tspan>'


def cursor(blink, at=0):
    # starts at `at`: before that the cursor inherits its line's hidden state
    a = (f'<animate attributeName="visibility" values="visible;hidden" begin="{n(at)}s" dur="1.1s" '
         'calcMode="discrete" repeatCount="indefinite"/>') if blink else ""
    return f'<tspan class="blink" fill="#a78bfa">█{a}</tspan>'


def pixel(c, r, anim=""):
    return (f'<rect x="{n(X0 + c * P + 1)}" y="{n(Y0 + r * P + 1)}" width="{P - 2}" height="{P - 2}" rx="2.5"'
            + (f' opacity="0">{anim}</rect>' if anim else "/>"))


def flying_pixels():
    rng, out = random.Random(11), []
    for c, r in CELLS:
        dx = rng.uniform(20, W - 20) - (X0 + c * P)
        dy = rng.uniform(40, H - 20) - (Y0 + r * P)
        at = FLY + c * 0.012 + rng.uniform(0, 0.25)
        out.append(pixel(c, r, fade_in(at) +
            f'<animateTransform attributeName="transform" type="translate" values="{n(dx)} {n(dy)};0 0" '
            f'begin="{n(at)}s" dur="0.75s" calcMode="spline" keyTimes="0;1" keySplines="{EASE_OUT}" fill="freeze"/>'))
    return "".join(out)


def stars(anim):
    rng, out = random.Random(7), []
    for i in range(70):
        # draw every value on every run so the still and the animation share one sky
        x, y, r, o = rng.uniform(8, W - 8), rng.uniform(42, H - 8), rng.choice([0.6, 0.8, 1, 1.3]), rng.uniform(0.2, 0.75)
        dur, begin = rng.uniform(2.2, 4.5), rng.uniform(0, 3)
        tw = anim and i % 6 == 0
        a = (f'<animate attributeName="opacity" values="{n(o)};0.06;{n(o)}" dur="{n(dur)}s" '
             f'begin="{n(begin)}s" repeatCount="indefinite"/>') if tw else ""
        out.append(f'<circle{" class=\"tw\"" if tw else ""} cx="{n(x)}" cy="{n(y)}" r="{r}" opacity="{n(o)}">{a}</circle>')
    return f'<g fill="#cbd5ff">{"".join(out)}</g>'


SPARKS = [(X1 + 16, Y0 + 4, 1.0), (X1 + 30, Y0 + 22, 0.5), (X0 - 16, Y0 + 7 * P - 6, 0.6)]


def sparkles(anim):
    out = []
    for k, (x, y, s) in enumerate(SPARKS):
        if not anim:
            out.append(f'<path transform="translate({n(x)} {n(y)}) scale({s})" d="{STAR}"/>')
            continue
        out.append(f'<g transform="translate({n(x)} {n(y)})"><g transform="scale(0)">'
                   f'<animateTransform attributeName="transform" type="scale" values="0;{n(s * 1.4)};{s}" '
                   f'keyTimes="0;0.6;1" begin="{n(LAND + 0.1 + k * 0.15)}s" dur="0.45s" fill="freeze"/>'
                   f'<path d="{STAR}"/></g></g>')
    return f'<g fill="#f0abfc">{"".join(out)}</g>'


SHADOW = '<use href="#word" transform="translate(3 3)" fill="#2e1065"/>'
GLOW = '<use href="#word" fill="url(#ink)" filter="url(#glow)" opacity="0.5"/>'
LIST_TEXT = "  ".join(PROJECTS)


def final_frame(blink):
    return (SHADOW + GLOW + '<use href="#word" fill="url(#ink)"/>' + sparkles(False)
            + line(64, prompt("whoami"))
            + line(212, prompt("ls ~/projects"))
            + line(236, f'<tspan fill="#38bdf8">{LIST_TEXT}</tspan>')
            + line(266, prompt("") + cursor(blink)))


def scene():
    glint = '<use href="#word" fill="url(#glint)"/>'
    return (f'<g opacity="0">{fade_in(LAND - 0.1, 0.4)}{SHADOW}{GLOW}</g>'
            + f'<g fill="url(#ink)">{flying_pixels()}</g>' + glint + sparkles(True)
            + line(64, prompt(typed("whoami", TYPE1, 0.08)))
            + line(212, prompt(typed("ls ~/projects", TYPE2 + 0.15, 0.05)), TYPE2)
            + line(236, f'<tspan fill="#38bdf8">{LIST_TEXT}</tspan>', LIST)
            + line(266, prompt("") + cursor(True, READY), READY))


def svg(anim):
    g0 = X0 - 200
    glint_anim = (f'<animate attributeName="x1" values="{n(g0)};{n(X1 + 80)}" begin="{LAND + 0.25}s" dur="0.9s" fill="freeze"/>'
                  f'<animate attributeName="x2" values="{n(g0 + 120)};{n(X1 + 200)}" begin="{LAND + 0.25}s" dur="0.9s" fill="freeze"/>')
    defs = (
        f'<defs>'
        f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0f1e"/><stop offset="1" stop-color="#160f33"/></linearGradient>'
        f'<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="{n(X0)}" y1="0" x2="{n(X1)}" y2="0">'
        + "".join(f'<stop offset="{k / (len(INK) - 1)}" stop-color="{c}"/>' for k, c in enumerate(INK)) +
        f'</linearGradient>'
        f'<linearGradient id="glint" gradientUnits="userSpaceOnUse" x1="{n(g0)}" y1="{Y0}" x2="{n(g0 + 120)}" y2="{Y0 + 60}">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.85"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/>{glint_anim if anim else ""}</linearGradient>'
        f'<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="6"/></filter>'
        f'<g id="word">{"".join(pixel(c, r) for c, r in CELLS)}</g>'
        f'</defs>')
    frame = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="url(#bg)" stroke="#2a2f4a"/>'
             f'<path d="M1 34.5H{W - 1}" stroke="#2a2f4a"/>'
             + "".join(f'<circle cx="{20 + 20 * k}" cy="17.5" r="6" fill="{c}"/>' for k, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
             + f'<text x="{W / 2}" y="22" text-anchor="middle" font-size="12" fill="#7d849b">{USER}: ~</text>')
    if anim:
        body = (f'<g id="final"><set attributeName="opacity" to="0" begin="0s"/>'
                f'<set attributeName="opacity" to="1" begin="{T_END}s"/>{final_frame(True)}</g>'
                f'<g id="scene" opacity="0"><set attributeName="opacity" to="1" begin="0s"/>'
                f'<set attributeName="opacity" to="0" begin="{T_END}s"/>{scene()}</g>')
    else:
        body = final_frame(False)
    # !important outranks SVG animation, so reduced motion gets the finished frame from the start
    style = ("<style>@media (prefers-reduced-motion:reduce){#scene{display:none!important}"
             "#final{opacity:1!important}.blink{visibility:visible!important}.tw{opacity:.4!important}}</style>") if anim else ""
    desc = (f"A terminal window in a starfield. {USER} types whoami, and stars fly together into the pixel word "
            f"{HANDLE}, which glows and sparkles. It then lists the projects {', '.join(PROJECTS)} and waits at a prompt.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'font-family="{MONO}" font-size="15"><title>{HANDLE}</title><desc>{desc}</desc>{style}{defs}{frame}{stars(anim)}{body}</svg>')


def main():
    animated, still = svg(True), svg(False)
    for doc in (animated, still):
        ET.fromstring(doc)  # well-formed XML, or this raises
    assert "<animate" not in still and "<set" not in still, "still frame must not move"
    assert len(animated.encode()) < 300_000, "keep the hero light"
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)
    (out / "hello.svg").write_text(animated, encoding="utf-8")
    (out / "hello-still.svg").write_text(still, encoding="utf-8")
    print(f"hello.svg {len(animated.encode()) // 1024} KB, hello-still.svg {len(still.encode()) // 1024} KB, {len(CELLS)} pixels")


if __name__ == "__main__":
    main()
