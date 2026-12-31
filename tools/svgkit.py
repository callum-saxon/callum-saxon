"""Small helpers for hand-made animated SVGs that work inside a GitHub README.

GitHub shows README pictures as plain images: no scripts, no web fonts. So text is
drawn as outlines, and all motion is CSS inside the file. Whatever is drawn
without its animation is the finished picture, which is what people who ask for
reduced motion see.
"""
import os
from functools import lru_cache

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "archivo.woff2")


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


@lru_cache(None)
def face(weight, width):
    import io
    f = instantiateVariableFont(TTFont(FONT), {"wght": weight, "wdth": width})
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    return f, f.getGlyphSet(), f.getGlyphOrder(), hb.Font(hb.Face(buf.getvalue()))


@lru_cache(None)
def shape(text, weight, width):
    _, _, order, font = face(weight, width)
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, {"kern": True, "liga": True})
    out, x = [], 0
    if not text:
        return out, 0
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        out.append((order[info.codepoint], x + pos.x_offset, info.cluster))
        x += pos.x_advance
    return out, x


def measure(text, size, weight=500, width=100):
    return shape(text, weight, width)[1] * size / 1000


def wrap(text, size, max_w, weight=500, width=100):
    lines, cur = [], ""
    for word in text.split():
        t = f"{cur} {word}".strip()
        if cur and measure(t, size, weight, width) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


class Svg:
    def __init__(self, w, h, title, dur=12):
        self.w, self.h, self.title, self.dur = w, h, title, dur
        self.body, self.css, self.glyphs, self.defs = [], [], {}, []
        self.k = 0

    def add(self, *parts):
        self.body.extend(parts)
        return self

    # text ------------------------------------------------------------------
    def text(self, x, y, s, size, fill, weight=500, width=100, anchor="start", cls=""):
        run, adv = shape(s, weight, width)
        scale = size / 1000
        if anchor == "middle":
            x -= adv * scale / 2
        elif anchor == "end":
            x -= adv * scale
        uses = []
        for g, gx, _ in run:
            gid = self._glyph(g, weight, width)
            if gid:
                uses.append(f'<use href="#{gid}" x="{n(gx)}"/>')
        c = f' class="{cls}"' if cls else ""
        return (f'<g{c}><g fill="{fill}" transform="translate({n(x)} {n(y)}) '
                f'scale({scale:.4f})">{"".join(uses)}</g></g>')

    def _glyph(self, name, weight, width):
        key = (name, weight, width)
        if key not in self.glyphs:
            _, gs, _, _ = face(weight, width)
            pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
            gs[name].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
            d = pen.getCommands()
            self.glyphs[key] = (f"g{len(self.glyphs)}", d)
        gid, d = self.glyphs[key]
        return gid if d else None

    def para(self, x, y, s, size, lead, max_w, fill, weight=500, width=100):
        return "".join(self.text(x, y + i * lead, l, size, fill, weight, width)
                       for i, l in enumerate(wrap(s, size, max_w, weight, width)))

    # motion ----------------------------------------------------------------
    def anim(self, frames, dur=None, ease="cubic-bezier(.3,.7,.2,1)", delay=0, once=False, origin=None):
        """frames: [(percent, "css; css"), ...]. Returns a class name."""
        self.k += 1
        name = f"a{self.k}"
        steps = "".join(f"{n(p)}%{{{css}}}" for p, css in frames)
        self.css.append(f"@keyframes {name}{{{steps}}}")
        loop = "both" if once else "infinite"
        d = f" {n(delay)}s" if delay else ""
        o = f";transform-origin:{origin}" if origin else ""
        self.css.append(f".{name}{{animation:{name} {n(dur or self.dur)}s {ease}{d} {loop}{o}}}")
        return name

    def show(self, start, end=96, dy=0, scale=None, grow=2.5):
        """Appear at `start`% of the loop and leave at `end`%."""
        t0 = f"transform:translate(0,{dy}px)" + (f" scale({scale})" if scale else "")
        t1 = "transform:translate(0,0)" + (" scale(1)" if scale else "")
        fr = [(0, f"opacity:0;{t0}")]
        if start > 0:
            fr.append((start, f"opacity:0;{t0}"))
        fr += [(start + grow, f"opacity:1;{t1}"), (end, f"opacity:1;{t1}"),
               (min(end + 2, 100), f"opacity:0;{t1}")]
        if end + 2 < 100:
            fr.append((100, f"opacity:0;{t0}"))
        return self.anim(fr)

    # output ----------------------------------------------------------------
    def render(self, radius=28):
        body = "".join(self.body)
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.values() if d)
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        t = self.title.replace("&", "&amp;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-label="{t}">'
                f'<style>{css}</style><defs>{glyphs}{"".join(self.defs)}'
                f'<clipPath id="card"><rect width="{self.w}" height="{self.h}" rx="{radius}"/></clipPath></defs>'
                f'<g clip-path="url(#card)">{body}</g></svg>\n')


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}" {extra}/>'


def path(d, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def g(inner, cls="", at=None):
    """Group. The position sits on an outer group because a CSS transform replaces the attribute."""
    if cls:
        inner = f'<g class="{cls}">{inner}</g>'
    if at:
        inner = f'<g transform="translate({n(at[0])} {n(at[1])})">{inner}</g>'
    return inner if cls or at else f"<g>{inner}</g>"
