"""Draws every picture in ../assets.

    pip install fonttools uharfbuzz brotli
    python tools/build.py

To add a project: write a scene_* function, give it a small_card() call at the
bottom, run this file, and add the picture to README.md.
"""
import math
import os

from svgkit import Svg, circle, g, measure, n, path, rect, wrap

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK, WHITE = "#15171E", "#FFFFFF"
GREEN, GREEN_2, GREEN_3 = "#17502B", "#22683A", "#3F8D57"
YELLOW, RED = "#FFD23F", "#FF5E4D"
SLIDE = "cubic-bezier(.55,0,.2,1)"


def save(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg.render())


# Banner -----------------------------------------------------------------------
# One piece of work goes from brief to live. The checks send it back once, then a
# person signs it off: the same steps the README lists under "How I build with AI".

def tick(size, colour, w=7):
    s = size
    return path(f"M{n(-s*.5)} 0L{n(-s*.12)} {n(s*.36)}L{n(s*.52)} {n(-s*.38)}",
                extra=f'stroke="{colour}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"')


def pipeline(s, xs, y, label, box=72):
    names = ["Brief", "Model", "Checks", "Sign-off", "Live"]
    s.add(rect(xs[0], y - 4, xs[-1] - xs[0], 8, GREEN_3, 4))
    half = box / 2
    done_at = [12, 53, 63, 76, None]
    for i, (x, name) in enumerate(zip(xs, names)):
        s.add(rect(x - half, y - half, box, box, GREEN_2, 18, f'stroke="{GREEN_3}" stroke-width="4"'))
        s.add(s.text(x, y + half + label * 1.55, name, label, WHITE, 600, 100, "middle"))
        if done_at[i]:
            s.add(g(tick(box * .5, YELLOW, box * .1), s.show(done_at[i], 97, scale=.2, grow=1.5), (x, y)))
    # gates after Checks and Sign-off lift only when the work passes
    for x, t in (((xs[2] + xs[3]) / 2, 62), ((xs[3] + xs[4]) / 2, 75)):
        up = f"transform:translate(0,{n(-box*.86)}px)"
        cls = s.anim([(0, "transform:none"), (t, "transform:none"), (t + 2, up), (97, up), (99, "transform:none"),
                      (100, "transform:none")], ease=SLIDE)
        bar = rect(-7, -box * .46, 14, box * .92, WHITE, 5) + "".join(
            rect(-7, -box * .46 + box * .92 * k, 14, box * .16, RED) for k in (.18, .56))
        # drawn lifted, so the still picture shows the work through
        s.add(f'<g transform="translate({n(x)} {n(y)})"><g class="{cls}" transform="translate(0 {n(-box*.86)})">{bar}</g></g>')
    # the work itself
    d = [x - xs[-1] for x in xs]
    X = lambda i: f"transform:translate({n(d[i])}px,0)"
    move = s.anim([(0, X(0)), (6, X(0)), (12, X(1)), (20, X(1)), (26, X(2)), (35, X(2)), (41, X(1)), (47, X(1)),
                   (53, X(2)), (62, X(2)), (67, X(3)), (75, X(3)), (81, X(4)), (100, X(4))], ease=SLIDE)
    shake = s.anim([(0, "transform:none"), (27.5, "transform:none")] +
                   [(28 + k * .6, f"transform:translate({(-1)**k*7}px,0)") for k in range(6)] +
                   [(31.8, "transform:none"), (100, "transform:none")], ease="linear")
    think = s.anim([(0, "transform:rotate(0)"), (13, "transform:rotate(0)"), (19, "transform:rotate(360deg)"),
                    (41.5, "transform:rotate(360deg)"), (46.5, "transform:rotate(720deg)"),
                    (100, "transform:rotate(720deg)")], ease=SLIDE)
    land = s.anim([(0, "transform:scale(0)"), (2, "transform:scale(1)"), (81, "transform:scale(1)"),
                   (83, "transform:scale(1.22)"), (85.5, "transform:scale(1)"), (97, "transform:scale(1)"),
                   (99, "transform:scale(0)"), (100, "transform:scale(0)")])
    p = box * .31
    def doc(fill, line):
        return rect(-p, -p, 2 * p, 2 * p, fill, 7) + "".join(
            rect(-p * .55, p * o, p * w, p * .2, line, 2) for o, w in ((-.45, 1.1), (-.05, 1.1), (.35, .7)))
    on = lambda a, b: s.anim([(0, "opacity:0"), (a, "opacity:0"), (a + .3, "opacity:1"), (b, "opacity:1"),
                              (b + .3, "opacity:0"), (100, "opacity:0")], ease="linear")
    plain = s.anim([(0, "opacity:1"), (62.5, "opacity:1"), (62.8, "opacity:0"), (100, "opacity:0")], ease="linear")
    good = s.anim([(0, "opacity:0"), (57, "opacity:0"), (57.3, "opacity:1"), (100, "opacity:1")], ease="linear")
    work = (f'<g opacity="0" class="{plain}">{doc(WHITE, GREEN_3)}</g>'
            f'<g opacity="0" class="{on(28, 41)}">{doc(RED, WHITE)}</g>'
            f'<g class="{good}">{doc(YELLOW, INK)}</g>')
    s.add(g(g(g(g(work, think), land), shake), move, (xs[-1], y)))
    # what the checks and the person say
    def say(x, words, a, b, fill, ink):
        w = measure(words, label, 700) + label * 1.3
        h = label * 1.75
        top = y - half - h - 16
        cls = s.anim([(0, "opacity:0;transform:translate(0,10px)"), (a, "opacity:0;transform:translate(0,10px)"),
                      (a + 1.2, "opacity:1;transform:none"), (b, "opacity:1;transform:none"),
                      (b + 1, "opacity:0;transform:none"), (100, "opacity:0;transform:none")])
        inner = (rect(x - w / 2, top, w, h, fill, 12) + path(f"M{n(x-10)} {n(top+h-1)}h20l-10 11z", fill) +
                 s.text(x, top + h * .68, words, label, ink, 700, 100, "middle"))
        s.add(f'<g opacity="0" class="{cls}">{inner}</g>')
    say(xs[2], "Not yet", 28, 35, RED, INK)
    say(xs[2], "Passed", 57, 63, YELLOW, INK)
    say(xs[3], "Approved", 70, 77, YELLOW, INK)


def name_in(s, x, y, words, size, first=0):
    """The name rises out of its own baseline once, a letter at a time."""
    clip = f"c{first}"
    s.defs.append(f'<clipPath id="{clip}"><rect x="0" y="{n(y-size)}" width="{s.w}" height="{n(size*1.04)}"/></clipPath>')
    out, cx = [], x
    for i, ch in enumerate(words):
        adv = measure(words[:i + 1], size, 850, 120) - measure(words[:i], size, 850, 120)
        if ch != " ":
            cls = s.anim([(0, f"transform:translate(0,{n(size*1.05)}px)"), (100, "transform:none")], dur=.7,
                         delay=.1 + (first + i) * .045, once=True, ease="cubic-bezier(.2,.9,.25,1)")
            out.append(g(s.text(cx, y, ch, size, WHITE, 850, 120), cls))
        cx += adv
    s.add(f'<g clip-path="url(#{clip})">{"".join(out)}</g>')


TITLE = ("Callum Saxon. Incoming Senior Developer at BioCorteX. Ex-CTO, Impact Investment Group. "
         "An animation shows work going from brief to model to checks, being sent back once, then signed off by a person and going live.")


def banner_wide():
    s = Svg(1240, 470, TITLE, 14)
    s.add(rect(0, 0, 1240, 470, GREEN))
    name_in(s, 57, 146, "Callum Saxon", 1121 / measure("Callum Saxon", 1, 850, 120))
    s.add(s.text(64, 200, "Incoming Senior Developer at BioCorteX", 33, WHITE, 600))
    s.add(s.text(1176, 200, "Ex-CTO, Impact Investment Group", 27, "#CDE6D3", 500, 100, "end"))
    pipeline(s, [110, 365, 620, 875, 1130], 344, 27)
    save("banner.svg", s)


def banner_small():
    s = Svg(600, 610, TITLE, 14)
    s.add(rect(0, 0, 600, 610, GREEN))
    name_in(s, 34, 132, "Callum", 126)
    name_in(s, 34, 246, "Saxon", 126, 6)
    s.add(s.text(38, 306, "Incoming Senior Developer at BioCorteX", 27.5, WHITE, 600))
    s.add(s.text(38, 344, "Ex-CTO, Impact Investment Group", 25, "#CDE6D3", 500))
    pipeline(s, [66, 183, 300, 417, 534], 484, 23, 64)
    save("banner-small.svg", s)


# Undertone --------------------------------------------------------------------
# The app's own colours: dark panel, blue cards for answers, pink for explanations.

LAV = "#B9AEFF"
U_BG, U_RAISED, U_INK, U_BLUE, U_PINK, U_ORANGE = "#0A0918", "#1C1A34", "#ECEBF6", "#4FAFF8", "#E472E1", "#F5A623"
U_ABOUT = ("A meeting assistant that runs on your own computer. It suggests answers while people talk, "
           "explains the jargon, then writes the notes and the action plan.")


def undertone_panel(s, x, y, w, h):
    pad = 26
    s.add(rect(x, y, w, h, U_BG, 26))
    ix, iw = x + pad, w - 2 * pad
    # recording pill
    s.add(rect(ix, y + 24, iw, 58, U_RAISED, 29))
    blink = s.anim([(0, "opacity:1"), (50, "opacity:.25"), (100, "opacity:1")], dur=1.6, ease="ease-in-out")
    rec = s.anim([(0, "opacity:1"), (66, "opacity:1"), (67, "opacity:0"), (98, "opacity:0"), (99, "opacity:1"), (100, "opacity:1")])
    fin = s.anim([(0, "opacity:0"), (66.5, "opacity:0"), (68, "opacity:1"), (97.5, "opacity:1"), (98.5, "opacity:0"), (100, "opacity:0")])
    cy = y + 53
    bars, bx0 = [], ix + 176
    count = int((iw - 176 - 24) // 10)
    for i in range(count):
        top = 10 + 28 * abs(math.sin(i * 1.7) * math.cos(i * .61))
        lo = .22 + .12 * ((i * 7) % 5) / 5
        cls = s.anim([(0, f"transform:scale(1,{n(lo)})"), (50, "transform:scale(1,1)"), (100, f"transform:scale(1,{n(lo)})")],
                     dur=.8 + ((i * 5) % 7) * .11, ease="ease-in-out", delay=-((i * 3) % 11) * .13) if i < 9 else None
        # nine different rhythms, shared across the bars
        bars.append((cls, bx0 + i * 10, top))
    kinds = [b[0] for b in bars[:9]]
    wave = "".join(g(rect(-2.5, -t / 2, 5, t, U_BLUE if i % 4 else U_PINK, 2.5), kinds[(i * 4) % 9], (bx, cy))
                   for i, (_, bx, t) in enumerate(bars))
    s.add(f'<g opacity="0" class="{rec}">' + g(circle(ix + 30, cy, 9, "#FF4A40"), blink) +
          s.text(ix + 50, cy + 8, "Recording", 23, U_INK, 600) + wave + "</g>")
    s.add(g(g(tick(20, "#5ED6A0", 5), at=(ix + 32, cy)) + s.text(ix + 54, cy + 8, "Notes and action plan written", 23, U_INK, 600), fin))
    # what was said, a word at a time
    ty = y + 122
    s.add(g(s.text(ix, ty, "Speaker 1", 21, U_ORANGE, 700), s.show(3, 97)))
    size, lead = 27, 36
    lines = ["Churn went up last month.", "When do we launch?"]
    k, spots = 0, {}
    for li, line in enumerate(lines):
        words = line.split()
        for wi, word in enumerate(words):
            wx = ix + measure(" ".join(words[:wi]) + (" " if wi else ""), size, 500)
            wy = ty + 38 + li * lead
            s.add(g(s.text(wx, wy, word, size, U_INK, 500), s.show(5 + k * 1.7, 97, grow=.8)))
            spots[word] = (wx, wy, measure(word, size, 500))
            k += 1
    def under(a, b, colour, t):
        (xa, ya, _), (xb, _, wb) = spots[a], spots[b]
        length = xb + wb - xa
        cls = s.anim([(0, "transform:scale(0,1)"), (t, "transform:scale(0,1)"), (t + 2.5, "transform:none"),
                      (97, "transform:none"), (98, "transform:scale(0,1)"), (100, "transform:scale(0,1)")], ease=SLIDE)
        s.add(g(rect(0, 0, length, 4, colour, 2), cls, (xa, ya + 7)))
    under("Churn", "Churn", U_PINK, 13)
    under("When", "launch?", U_BLUE, 24)
    # cards
    cy0 = ty + 38 + len(lines) * lead + 2
    def card(top, height, fill, head, head_fill, inner, t):
        s.add(g(rect(ix, top, iw, height, fill, 16) + s.text(ix + 20, top + 34, head, 21, head_fill, 700) + inner,
                s.show(t, 97, dy=34)))
    body = wrap("The share of customers lost in a period because people stop paying.", 23, iw - 40, 500)
    h1 = 52 + 31 * len(body)
    card(cy0, h1, "#331A3F", "Churn", U_PINK,
         "".join(s.text(ix + 20, cy0 + 66 + i * 31, l, 23, U_INK, 500) for i, l in enumerate(body)), 16)
    c2 = cy0 + h1 + 14
    card(c2, 88, "#10304E", "You could say", U_BLUE,
         s.text(ix + 20, c2 + 68, "The launch is planned for spring.", 26, WHITE, 650), 30)
    c3 = c2 + 102
    done = s.anim([(0, "opacity:0"), (78, "opacity:0"), (79, "opacity:1"), (97, "opacity:1"), (98, "opacity:0"), (100, "opacity:0")])
    box = (rect(ix + 21, c3 + 49, 22, 22, "none", 5, 'stroke="#5ED6A0" stroke-width="3"') +
           g(tick(15, "#5ED6A0", 4), done, (ix + 32, c3 + 60)))
    card(c3, 88, "#17352F", "Action plan", "#5ED6A0", box + s.text(ix + 56, c3 + 68, "Alex: send the deck", 25, U_INK, 500), 70)
    return c3 + 88


def undertone_wide():
    s = Svg(1240, 600, "Undertone. " + U_ABOUT + " For Windows and Mac, in C# and Swift.", 14)
    s.add(rect(0, 0, 1240, 600, LAV))
    s.add(s.text(58, 132, "Undertone", 82, INK, 800, 116))
    s.add(s.para(62, 194, U_ABOUT, 30, 42, 500, INK, 500))
    s.add(s.text(62, 540, "Windows and Mac. C# and Swift.", 25, INK, 700))
    undertone_panel(s, 632, 34, 560, 600)
    save("undertone.svg", s)


def undertone_small():
    s = Svg(600, 984, "Undertone. " + U_ABOUT + " For Windows and Mac, in C# and Swift.", 14)
    s.add(rect(0, 0, 600, 984, LAV))
    undertone_panel(s, 26, 26, 548, 580)
    s.add(s.text(34, 690, "Undertone", 66, INK, 800, 116))
    s.add(s.para(36, 744, U_ABOUT, 29, 40, 530, INK, 500))
    s.add(s.text(36, 944, "Windows and Mac. C# and Swift.", 25, INK, 700))
    save("undertone-small.svg", s)


# Small cards ------------------------------------------------------------------

def small_card(file, title, about, meta, bg, ink, scene, dur=11):
    s = Svg(600, 546, f"{title}. {about} {meta}", dur)
    s.add(rect(0, 0, 600, 546, bg))
    scene(s)
    s.add(s.text(33, 392, title, 43, ink, 750, 110))
    s.add(s.para(35, 434, about, 26, 35, 530, ink, 500))
    s.add(s.text(35, 512, meta, 23, ink, 700))
    save(file, s)


def scene_trails(s):
    """A walk drawn across Sneinton, ending at the windmill."""
    s.defs.append('<clipPath id="map"><rect x="26" y="26" width="548" height="300" rx="20"/></clipPath>')
    road = 'stroke="#FFFFFF" stroke-linecap="round"'
    m = [rect(26, 26, 548, 300, "#FFE8D2")]
    m.append(path("M380 20C430 60 470 60 590 40V-10H380Z M404 330C430 240 520 230 590 236V340H404Z", "#BFE0AE"))
    m.append(path("M10 96C90 120 120 60 210 40S300 10 320 0", extra='stroke="#9FD6EE" stroke-width="26"'))
    for d, w in (("M0 210L600 150", 15), ("M150 0L230 340", 13), ("M330 0L360 340", 15), ("M20 300L330 250L600 290", 11),
                 ("M470 0L440 340", 11), ("M0 130L170 110L340 90L600 96", 11)):
        m.append(path(d, extra=f'{road} stroke-width="{w}"'))
    route = "M78 292L213 268L190 191L344 173L352 251L454 268L462 150"
    draw = s.anim([(0, "stroke-dashoffset:1"), (6, "stroke-dashoffset:1"), (52, "stroke-dashoffset:0"), (97, "stroke-dashoffset:0"),
                   (97.1, "stroke-dashoffset:1"), (100, "stroke-dashoffset:1")], ease="linear")
    s.defs.append(f'<mask id="walk" maskUnits="userSpaceOnUse" x="0" y="0" width="600" height="340"><path class="{draw}" d="{route}" '
                  'fill="none" stroke="#fff" stroke-width="22" pathLength="1" stroke-dasharray="1"/></mask>')
    m.append(f'<g mask="url(#walk)">' + path(route, extra=f'stroke="{INK}" stroke-width="8" stroke-linecap="round" '
             'stroke-linejoin="round" stroke-dasharray=".1 16"') + "</g>")
    m.append(circle(78, 292, 11, INK) + circle(78, 292, 4.5, WHITE))
    # windmill: tower, cap and turning sails
    turn = s.anim([(0, "transform:rotate(0)"), (100, "transform:rotate(360deg)")], dur=9, ease="linear")
    sail = lambda a: (f'<g transform="rotate({a})">' + rect(-2.5, -62, 5, 62, INK, 2) +
                      rect(2.5, -60, 15, 42, WHITE, 2, f'stroke="{INK}" stroke-width="3"') + "</g>")
    mill = (path("M-22 76L-14 6H14L22 76Z", "#C4452D") + path("M-17 7C-17 -14 17 -14 17 7Z", INK) + rect(-6, 54, 12, 22, INK, 2) +
            rect(-4, 24, 8, 10, "#FFE8D2", 2) + g("".join(sail(a) for a in (45, 135, 225, 315)), turn) + circle(0, 0, 5, WHITE))
    m.append(g(mill, at=(496, 118)))
    s.add(f'<g clip-path="url(#map)">{"".join(m)}</g>')
    def stop(x, y, words, t, lx, ly):
        w = measure(words, 21, 650) + 26
        pin = path("M0 0C-4 -12 -17 -18 -17 -33A17 17 0 0 1 17 -33C17 -18 4 -12 0 0Z", "#00806A") + circle(0, -33, 6.5, WHITE)
        s.add(g(pin, s.show(t, 97, dy=-46), (x, y)))
        s.add(g(rect(lx, ly, w, 37, INK, 10) + s.text(lx + 13, ly + 26, words, 21, WHITE, 650), s.show(t + 2, 97)))
    stop(190, 191, "Sneinton Market", 21, 212, 138)
    stop(352, 251, "The Dragon", 36, 222, 270)
    w = measure("Green's Windmill", 21, 650) + 26
    s.add(g(rect(566 - w, 204, w, 37, INK, 10) + s.text(579 - w, 230, "Green’s Windmill", 21, WHITE, 650), s.show(53, 97, dy=14)))


def scene_netmap(s):
    """One page, then the pages it links to, then theirs."""
    cx, cy, soft = 300, 176, "#8FA0FF"
    sway = s.anim([(0, "transform:rotate(-2.2deg)"), (50, "transform:rotate(2.2deg)"), (100, "transform:rotate(-2.2deg)")],
                  dur=11, ease="ease-in-out")
    def page(w, h, fill):
        return (rect(-w / 2, -h / 2, w, h, fill, 6) + rect(-w / 2 + 6, -h / 2 + 6, w - 12, h * .16, "#2A3BE0", 2) +
                rect(-w / 2 + 6, h * .02, w * .55, h * .1, soft, 2) + rect(-w / 2 + 6, h * .22, w * .38, h * .1, soft, 2))
    lines, dots = [], []
    def link(x1, y1, x2, y2, t, w, colour):
        cls = s.anim([(0, "stroke-dashoffset:1"), (t, "stroke-dashoffset:1"), (t + 4, "stroke-dashoffset:0"), (96, "stroke-dashoffset:0"),
                      (98, "stroke-dashoffset:1"), (100, "stroke-dashoffset:1")], ease=SLIDE)
        lines.append(f'<path class="{cls}" d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{colour}" stroke-width="{w}" pathLength="1" stroke-dasharray="1"/>')
    def pop(inner, x, y, t):
        cls = s.anim([(0, "transform:scale(0)"), (t, "transform:scale(0)"), (t + 1.6, "transform:scale(1.25)"), (t + 3, "transform:scale(1)"),
                      (96, "transform:scale(1)"), (98, "transform:scale(0)"), (100, "transform:scale(0)")])
        dots.append(g(inner, cls, (x, y)))
    beat = s.anim([(0, "transform:scale(1)"), (4, "transform:scale(1)"), (6, "transform:scale(1.14)"), (9, "transform:scale(1)"), (100, "transform:scale(1)")])
    dots.append(g(page(84, 64, WHITE), beat))
    angles = [-152, -98, -38, 18, 82, 146]
    kids = [3, 2, 3, 3, 2, 3]
    for i, (a, k) in enumerate(zip(angles, kids)):
        r = math.radians(a)
        x, y, t = 138 * math.cos(r), 88 * math.sin(r), 9 + i * 1.6
        link(0, 0, x, y, t, 4, WHITE)
        pop(page(46, 36, WHITE), x, y, t + 3)
        for j in range(k):
            b = math.radians(a + (j - (k - 1) / 2) * (17 if k == 3 else 24))
            far = 1 if j % 2 else .9
            x2, y2, t2 = 252 * far * math.cos(b), 146 * far * math.sin(b), 26 + (i * 3 + j) * .9
            link(x, y, x2, y2, t2, 3, soft)
            pop(circle(0, 0, 10, YELLOW if (i + j) % 4 == 0 else soft), x2, y2, t2 + 3)
    s.add(g(g("".join(lines) + "".join(dots), sway), at=(cx, cy)))


def scene_bowls(s):
    """Out of the small bowl, into the bigger one, and back."""
    s.add(rect(0, 316, 600, 8, INK))
    def bowl(x, y, r, water):
        a = math.radians(50)
        dx, dy = r * math.sin(a), r * math.cos(a)
        ry = r * .28
        wx = math.sqrt(r * r - ry * ry) - 5
        back = path(f"M{n(x-dx)} {n(y-dy)}A{r} {r} 0 1 0 {n(x+dx)} {n(y-dy)}Z", "#D9F7F2")
        back += path(f"M{n(x-wx)} {n(y-ry)}A{r-4} {r-4} 0 1 0 {n(x+wx)} {n(y-ry)}Z", water)
        front = path(f"M{n(x-dx)} {n(y-dy)}A{r} {r} 0 1 0 {n(x+dx)} {n(y-dy)}", extra=f'stroke="{INK}" stroke-width="7"')
        front += rect(x - dx - 9, y - dy - 6, 2 * dx + 18, 11, INK, 5.5)
        front += path(f"M{n(x-r*.72)} {n(y+r*.05)}A{n(r*.74)} {n(r*.74)} 0 0 0 {n(x-r*.4)} {n(y+r*.6)}", extra='stroke="#FFFFFF" stroke-width="7" stroke-linecap="round"')
        return back, front
    lb, lf = bowl(136, 246, 70, "#4CBDE0")
    rb, rf = bowl(424, 196, 120, "#4CBDE0")
    weed = lambda x, h, c, k: g(path(f"M0 0C-16 {n(-h*.3)} 14 {n(-h*.6)} 0 {n(-h)}", extra=f'stroke="{c}" stroke-width="10" stroke-linecap="round"'), k, (x, 304))
    w1 = s.anim([(0, "transform:rotate(-6deg)"), (50, "transform:rotate(7deg)"), (100, "transform:rotate(-6deg)")], dur=3.6, ease="ease-in-out")
    w2 = s.anim([(0, "transform:rotate(7deg)"), (50, "transform:rotate(-5deg)"), (100, "transform:rotate(7deg)")], dur=4.3, ease="ease-in-out")
    s.add(lb, rb, weed(388, 74, "#1E7F5C", w1), weed(462, 104, "#1E7F5C", w2), weed(484, 56, "#2FA277", w1))
    # fish: drawn at home in the big bowl, facing right
    L, R = -282, 0
    fx = s.anim([(0, f"transform:translate({L}px,0)"), (16, f"transform:translate({L}px,0)"), (28, f"transform:translate({R}px,0)"),
                 (36, "transform:translate(34px,0)"), (45, "transform:translate(34px,0)"), (54, "transform:translate(-40px,0)"),
                 (62, "transform:translate(-40px,0)"), (66, "transform:translate(0,0)"), (70, "transform:translate(0,0)"),
                 (82, f"transform:translate({L}px,0)"), (100, f"transform:translate({L}px,0)")], ease="linear")
    up, down = "animation-timing-function:cubic-bezier(.2,.7,.5,1)", "animation-timing-function:cubic-bezier(.5,0,.8,.3)"
    fy = s.anim([(0, "transform:translate(0,46px)"), (8, "transform:translate(0,40px)"), (16, f"transform:translate(0,48px);{up}"),
                 (22, f"transform:translate(0,-150px);{down}"), (28, "transform:translate(0,24px)"), (36, "transform:translate(0,-6px)"),
                 (45, "transform:translate(0,14px)"), (54, "transform:translate(0,-10px)"), (62, "transform:translate(0,16px)"),
                 (70, f"transform:translate(0,10px);{up}"), (76, f"transform:translate(0,-150px);{down}"),
                 (82, "transform:translate(0,62px)"), (90, "transform:translate(0,40px)"), (100, "transform:translate(0,46px)")], ease="ease-in-out")
    fr = s.anim([(0, "transform:rotate(0)"), (15, "transform:rotate(0)"), (17, "transform:rotate(-58deg)"), (22, "transform:rotate(0)"),
                 (27, "transform:rotate(56deg)"), (31, "transform:rotate(0)"), (69, "transform:rotate(0)"), (71, "transform:rotate(58deg)"),
                 (76, "transform:rotate(0)"), (81, "transform:rotate(-56deg)"), (85, "transform:rotate(0)"), (100, "transform:rotate(0)")], ease="linear")
    ff = s.anim([(0, "transform:scale(1,1)"), (45, "transform:scale(1,1)"), (47, "transform:scale(-1,1)"), (92, "transform:scale(-1,1)"),
                 (94, "transform:scale(1,1)"), (100, "transform:scale(1,1)")], ease="linear")
    tail = s.anim([(0, "transform:scale(1,1)"), (50, "transform:scale(.62,1)"), (100, "transform:scale(1,1)")], dur=.5, ease="ease-in-out")
    o = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round"'
    fish = (g(path("M0 0C-14 -4 -26 -24 -34 -20C-30 -8 -30 8 -34 20C-26 24 -14 4 0 0Z", "#FFB23E", o), tail, (-24, 0)) +
            path("M-8 -16C-4 -30 10 -30 14 -15Z", "#FFB23E", o) + path("M-30 0C-16 -24 18 -26 34 0C18 24 -16 22 -30 0Z", "#FF6A2B", o) +
            circle(17, -4, 4.5, INK) + path("M-2 4C-4 12 -12 14 -16 12", extra=f'stroke="{INK}" stroke-width="4" stroke-linecap="round"'))
    s.add(g(g(g(g(fish, ff), fr), fy), fx, (424, 196)))
    s.add(lf, rf)
    def splash(x, y, t):
        for k, (dx, h) in enumerate(((-34, 40), (-14, 62), (12, 58), (32, 36))):
            a = s.anim([(0, "opacity:0;transform:translate(0,0)"), (t, "opacity:0;transform:translate(0,0)"),
                        (t + .4, f"opacity:1;transform:translate({dx*.3:.0f}px,{-h*.6:.0f}px)"), (t + 2.6, f"opacity:1;transform:translate({dx*.8:.0f}px,{-h}px)"),
                        (t + 6, f"opacity:0;transform:translate({dx*1.3:.0f}px,6px)"), (100, "opacity:0;transform:translate(0,0)")], ease="ease-out")
            s.add(f'<g transform="translate({x} {y})"><g opacity="0" class="{a}">' + circle(0, 0, 6 - k % 2 * 1.5, "#2B9CC4") + "</g></g>")
    for x, y, t in ((136, 196, 16.6), (424, 116, 26.6), (424, 116, 70.6), (136, 196, 80.6)):
        splash(x, y, t)


def scene_drawer(s):
    """Folders pop up from a drawer with their names blacked out."""
    folders = [(74, WHITE, 74), (156, "#FF7F5A", 92), (238, "#7FDCCF", 66), (320, "#B9AEFF", 92), (392, WHITE, 78)]
    s.defs.append('<clipPath id="drawer"><rect x="0" y="0" width="600" height="300"/></clipPath>')
    out = []
    for i, (x, fill, bar) in enumerate(folders):
        lift = 118 + (i % 2) * 26
        t = 3 + i * 3.2
        down = f"transform:translate(0,{lift}px)"
        cls = s.anim([(0, down), (t, down), (t + 5, "transform:translate(0,-12px)"), (t + 8, "transform:none"),
                      (76 + i * 1.6, "transform:none"), (82 + i * 1.6, down), (100, down)], ease="cubic-bezier(.4,0,.2,1)")
        top = 196 - lift
        o = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round"'
        out.append(g(path(f"M{x} 330V{top+10}q0 -10 10 -10h{bar+18}l16 20H{x+136}q10 0 10 10V330Z", fill, o) +
                rect(x + 16, top + 34, bar, 14, INK, 3) + rect(x + 16, top + 58, bar * .6, 14, INK, 3), cls))
    s.add(f'<g clip-path="url(#drawer)">{"".join(out)}</g>')
    s.add(rect(56, 192, 488, 136, INK, 16))
    s.add(rect(70, 206, 460, 108, "none", 8, 'stroke="#FFD23F" stroke-width="3" opacity=".35"'))
    s.add(rect(205, 222, 190, 44, WHITE, 8), s.text(300, 253, "Private", 27, INK, 700, 100, "middle"))
    s.add(rect(245, 284, 110, 14, YELLOW, 7))


def button(file, words):
    w = round(measure(words, 30, 650) + 64)
    s = Svg(w, 72, words)
    s.add(rect(0, 0, w, 72, GREEN), s.text(w / 2, 46.5, words, 30, WHITE, 650, 100, "middle"))
    with open(os.path.join(OUT, file), "w") as f:
        f.write(s.render(18))
    print(file, w)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    banner_wide()
    banner_small()
    undertone_wide()
    undertone_small()
    small_card("nottingham-trails.svg", "Nottingham Trails",
               "The website for an app of Nottingham tours, with quizzes and an AI guide called Robin.",
               "React, 2024", "#FF7F5A", INK, scene_trails)
    small_card("net-map.svg", "Net-Map",
               "Follows the links out from a web page and draws what it finds as a map you can explore.",
               "Python, 2023", "#2A3BE0", WHITE, scene_netmap)
    small_card("out-of-house.svg", "out-of-house.dev",
               "The site for my software studio, delivering mobile apps and backend systems.",
               "React, 2024", "#86E0D3", INK, scene_bowls)
    small_card("private-work.svg", "Private work",
               "Most of my recent work lives in private repositories. I’m happy to walk you through it.",
               "Get in touch", YELLOW, INK, scene_drawer)
    button("button-linkedin.svg", "LinkedIn")
    button("button-email.svg", "Email me")
