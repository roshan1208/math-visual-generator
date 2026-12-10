"""Polished set-pieces for scenes: the reusable 'designed objects' layer above Kit's primitives.

Why: asking the art director to build every object from rectangles and circles gave flat, uneven results.
Here each object is hand-crafted once (gradients, bevels, shadows, details, animation progress `p`) and the
art director only composes and times them. Every method takes `p` (0..1 reveal/progress) and `alpha`, is a
pure function of its arguments, and returns the useful rectangle so other objects can be anchored to it.
Mixed into Kit (see scene_kit.Kit).
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from reel_generator import procedural as P


class Parts:
    # ---------- helpers ----------
    def _tilted(self, w, h, cx, cy, angle, alpha, painter, pad=40):
        """Paint on a transparent tile via painter(draw, w, h), rotate it, composite at (cx, cy)."""
        tile = Image.new("RGBA", (int(w + pad * 2), int(h + pad * 2)), (0, 0, 0, 0))
        painter(ImageDraw.Draw(tile, "RGBA"), pad, pad, pad + w, pad + h)
        if angle:
            tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
        if alpha < 0.999:
            tile.putalpha(tile.getchannel("A").point(lambda v: int(v * alpha)))
        self.img.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def _grad(self, x0, y0, x1, y1, top, bottom, radius=24, alpha=1.0, outline=None, width=2):
        self.gradient_rect(x0, y0, x1, y1, top, bottom, radius=radius, alpha=alpha)
        if outline is not None:
            self.d.rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=P.rgba(self.colour(outline), alpha), width=width)
        # top specular edge: makes flat gradients read as lit objects
        self.d.line([x0 + radius, y0 + 2, x1 - radius, y0 + 2], fill=(255, 255, 255, int(46 * alpha)), width=2)

    def lit(self, c, f):
        """Colour c brightened (f>0) or darkened (f<0) toward white/black."""
        c = self.colour(c)
        return P.mix(c, (255, 255, 255), f) if f > 0 else P.mix(c, (0, 0, 0), -f)

    # ---------- devices & containers ----------
    def phone(self, cx, cy, w=430, alpha=1.0, glow=0.0):
        """Smartphone with bezel, notch and glossy screen. Returns the screen rect (x0, y0, x1, y1)."""
        h = w * 2.0
        if glow > 0.02:
            self.glow(cx, cy, w * 1.1, "accent", 0.35 * glow * alpha)
        self._grad(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, self.lit(self.panel, 0.18), self.lit(self.panel, -0.3),
                   radius=int(w * 0.14), alpha=alpha, outline=self.border, width=3)
        m = w * 0.045
        sx0, sy0, sx1, sy1 = cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m
        self._grad(sx0, sy0, sx1, sy1, self.lit(self.bg, 0.10), self.lit(self.bg, -0.1), radius=int(w * 0.11), alpha=alpha)
        self.rect(cx - w * 0.16, sy0 + 10, cx + w * 0.16, sy0 + 10 + w * 0.05, fill=(0, 0, 0), radius=int(w * 0.03),
                  alpha=alpha, shadow=False)
        return sx0, sy0 + w * 0.12, sx1, sy1

    def window(self, cx, cy, w, h, title="", alpha=1.0, accent=False):
        """App/browser window with traffic lights and a title bar. Returns the content rect."""
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        self._grad(x0, y0, x1, y1, self.lit(self.panel, 0.12), self.lit(self.panel, -0.15), radius=26, alpha=alpha,
                   outline="accent" if accent else self.border, width=3 if accent else 2)
        bar = 66
        self.d.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + bar], radius=24, fill=(0, 0, 0, int(70 * alpha)))
        for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            self.circle(x0 + 38 + i * 36, y0 + bar / 2, 10, fill=col, alpha=alpha)
        if title:
            self.text(title, cx, y0 + bar / 2, 36, "dim", alpha, bold=False)
        return x0 + 24, y0 + bar + 10, x1 - 24, y1 - 24

    def bubble(self, cx, cy, w, h, text="", side="left", hot=False, alpha=1.0, size=48, p=1.0):
        """Chat message bubble with a tail. side='left' = other party, 'right' = user. p scales it in."""
        if p <= 0.01 or alpha <= 0.01:
            return None
        s = self.ease_back(p)
        w, h = w * s, h * s
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        top = self.lit("accent", 0.15) if hot else self.lit(self.blue if side == "right" else self.panel, 0.15)
        bot = self.lit("accent", -0.25) if hot else self.lit(self.blue if side == "right" else self.panel, -0.3)
        self._grad(x0, y0, x1, y1, top, bot, radius=int(min(h / 2, 40)), alpha=alpha,
                   outline=None if side == "right" or hot else self.border)
        tx = x0 + 40 if side == "left" else x1 - 40
        sgn = 1 if side == "left" else -1
        self.poly([(tx, y1 - 6), (tx - sgn * 8, y1 + 34), (tx + sgn * 44, y1 - 6)], fill=bot, alpha=alpha)
        if text and p > 0.8:
            self.text(text, cx, cy, size, "bg" if hot else "text", alpha * self.clamp((p - 0.8) * 6), shadow=not hot)
        return x0, y0, x1, y1

    def doc(self, cx, cy, w=300, h=400, lines=6, angle=0.0, alpha=1.0, mark=None, title=True, seed=1):
        """Paper page with a header block and text lines; mark in {None,'check','cross','flag'} stamps a badge.
        Rotated by `angle` degrees. Returns the centre."""
        rng = self.rng(100 + seed)
        widths = [rng.uniform(0.55, 1.0) for _ in range(lines)]

        def paint(d, x0, y0, x1, y1):
            for i in range(4):
                d.rounded_rectangle([x0 - i * 2, y0 + 4 + i * 4, x1 + i * 2, y1 + 8 + i * 5], radius=14 + i, fill=(0, 0, 0, 30))
            d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=(228, 218, 194, 255), outline=(176, 166, 140, 255), width=2)
            pad = w * 0.12
            if title:
                d.rounded_rectangle([x0 + pad, y0 + pad, x0 + pad + w * 0.5, y0 + pad + h * 0.05], radius=6, fill=(38, 44, 70, 255))
            top = y0 + pad + (h * 0.12 if title else 0)
            gap = (y1 - pad - top) / max(lines, 1)
            for i, f in enumerate(widths):
                yy = top + i * gap
                d.rounded_rectangle([x0 + pad, yy, x0 + pad + (w - 2 * pad) * f, yy + max(6, h * 0.022)], radius=4,
                                    fill=(96, 100, 122, 255))
            if mark:
                col = {"check": (46, 190, 120), "cross": (235, 80, 80), "flag": (255, 179, 71)}[mark]
                r = w * 0.17
                bx, by = x1 - r * 0.9, y1 - r * 0.9
                d.ellipse([bx - r, by - r, bx + r, by + r], fill=col + (255,))
                if mark == "check":
                    d.line([bx - r * .45, by, bx - r * .1, by + r * .4, bx + r * .5, by - r * .4], fill=(255, 255, 255, 255), width=int(r * .28), joint="curve")
                elif mark == "cross":
                    d.line([bx - r * .4, by - r * .4, bx + r * .4, by + r * .4], fill=(255, 255, 255, 255), width=int(r * .26))
                    d.line([bx - r * .4, by + r * .4, bx + r * .4, by - r * .4], fill=(255, 255, 255, 255), width=int(r * .26))
                else:
                    d.rectangle([bx - r * .08, by - r * .5, bx + r * .08, by + r * .15], fill=(255, 255, 255, 255))
                    d.ellipse([bx - r * .1, by + r * .28, bx + r * .1, by + r * .48], fill=(255, 255, 255, 255))
        self._tilted(w, h, cx, cy, angle, alpha, paint)
        return cx, cy

    def stamp(self, text, cx, cy, angle=-12, alpha=1.0, size=72, color="accent", p=1.0):
        """Rubber-stamp label that slams in (scale-down + fade) at p 0..1."""
        if p <= 0.01:
            return
        s = 1 + (1 - self.ease_out(p)) * 0.9
        col = self.colour(color)
        f = P.font(int(size * s), "bold")
        meas = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        tw = meas.textlength(text, font=f)
        w, h = tw + 70 * s, size * s * 1.7

        def paint(d, x0, y0, x1, y1):
            d.rounded_rectangle([x0, y0, x1, y1], radius=int(14 * s), outline=col + (255,), width=int(9 * s), fill=col + (28,))
            d.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=f, fill=col + (255,), anchor="mm")
        self._tilted(w, h, cx, cy, angle, alpha * min(1, p * 3), paint)

    def tag(self, text, cx, cy, size=46, hot=False, alpha=1.0, p=1.0):
        """Small glossy word-chip (used for tokens/words/labels). Returns its rect."""
        if p <= 0.01 or alpha <= 0.01:
            return None
        size = max(int(size), 44)
        f = P.font(size, "bold")
        tw = self.d.textlength(text, font=f)
        s = self.ease_back(p)
        w, h = (tw + 60) * s, size * 1.7 * s
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        top = self.lit("accent", 0.2) if hot else self.lit(self.blue, -0.05)
        bot = self.lit("accent", -0.2) if hot else self.lit(self.blue, -0.45)
        self._grad(x0, y0, x1, y1, top, bot, radius=int(h / 2), alpha=alpha)
        if s > 0.7:
            self.text(text, cx, cy, size, "bg" if hot else "text", alpha, shadow=False)
        return x0, y0, x1, y1

    # ---------- data ----------
    def bars(self, cx, cy, w, h, values, p=1.0, hot=None, labels=None, alpha=1.0, stagger=0.12):
        """Animated bar chart on a baseline. `hot` = index drawn in accent. Returns baseline y."""
        n = len(values)
        mx = max(values) or 1
        slot = w / n
        bw = slot * 0.62
        base = cy + h / 2
        self.rect(cx - w / 2 - 10, base, cx + w / 2 + 10, base + 6, fill=self.border, alpha=alpha, shadow=False)
        for i, v in enumerate(values):
            g = self.ease_out(self.clamp((p - i * stagger) / max(1 - (n - 1) * stagger, 0.2)))
            bh = h * (v / mx) * g
            x = cx - w / 2 + slot * (i + 0.5)
            col = "accent" if i == hot else self.blue
            if i == hot:
                self.glow(x, base - bh / 2, bw * 1.6, "accent", 0.35 * g * alpha)
            if bh > 6:
                self._grad(x - bw / 2, base - bh, x + bw / 2, base, self.lit(col, 0.18), self.lit(col, -0.3),
                           radius=int(min(18, bw / 3)), alpha=alpha)
            if labels:
                self.text(labels[i], x, base + 46, 40, "dim", alpha, bold=False)
        return base

    def line_chart(self, cx, cy, w, h, values, p=1.0, alpha=1.0, color="accent", dot=True):
        """Smooth-ish line that draws itself left to right with a glowing leading dot."""
        n = len(values)
        lo, hi = min(values), max(values)
        rngv = (hi - lo) or 1
        pts = [(cx - w / 2 + w * i / (n - 1), cy + h / 2 - h * (v - lo) / rngv) for i, v in enumerate(values)]
        for k in range(1, 4):
            y = cy - h / 2 + h * k / 4
            self.line(cx - w / 2, y, cx + w / 2, y, self.border, 2, 0.5 * alpha)
        reach = p * (n - 1)
        full = int(reach)
        drawn = pts[:full + 1]
        if full < n - 1:
            f = reach - full
            drawn.append((pts[full][0] + (pts[full + 1][0] - pts[full][0]) * f, pts[full][1] + (pts[full + 1][1] - pts[full][1]) * f))
        if len(drawn) >= 2:
            self.d.line(drawn, fill=P.rgba(self.colour(color), 0.25 * alpha), width=18, joint="curve")
            self.d.line(drawn, fill=P.rgba(self.colour(color), alpha), width=8, joint="curve")
        if dot and drawn:
            self.glow(drawn[-1][0], drawn[-1][1], 70, color, 0.6 * alpha)
            self.circle(drawn[-1][0], drawn[-1][1], 14, fill="text", alpha=alpha)
        return drawn[-1] if drawn else pts[0]

    def counter(self, cx, cy, to, frm=0, p=1.0, size=200, prefix="", suffix="", color="accent", alpha=1.0):
        """Big count-up number (eased). p 0..1."""
        v = frm + (to - frm) * self.ease_out(self.clamp(p))
        s = f"{prefix}{int(round(v)):,}{suffix}"
        self.glow(cx, cy, size * 1.6, color, 0.22 * alpha)
        self.text(s, cx, cy, size, color, alpha)

    def ring(self, cx, cy, r, value=0.75, p=1.0, label=None, alpha=1.0, color="accent", width=34):
        """Progress ring that sweeps to `value`; optional centre label."""
        self.d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=P.rgba(self.border, alpha), width=width)
        sweep = 360 * value * self.ease_out(self.clamp(p))
        if sweep > 1:
            self.d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + sweep, fill=P.rgba(self.colour(color), alpha), width=width)
            a = math.radians(-90 + sweep)
            self.glow(cx + r * math.cos(a), cy + r * math.sin(a), width * 2.4, color, 0.5 * alpha)
        if label:
            self.text(label, cx, cy, int(r * 0.55), color, alpha)

    # ---------- networks, flow ----------
    def node(self, cx, cy, label=None, icon=None, r=90, hot=False, alpha=1.0, p=1.0):
        """Round labelled node (gradient disc, optional icon, label below)."""
        if p <= 0.01 or alpha <= 0.01:
            return
        r = r * self.ease_back(p)
        col = "accent" if hot else self.blue
        if hot:
            self.glow(cx, cy, r * 2.4, "accent", 0.5 * alpha)
        for i in range(3):
            self.circle(cx + 2, cy + 8 + i * 4, r + i * 3, fill=(0, 0, 0), alpha=0.12 * alpha)
        self.circle(cx, cy, r, fill=self.lit(col, -0.35), outline=self.lit(col, 0.25), width=4, alpha=alpha)
        self.circle(cx, cy - r * 0.22, r * 0.78, fill=self.lit(col, -0.1), alpha=0.35 * alpha)
        if icon:
            self.icon(icon, cx, cy, r * 1.05, "bg" if hot else "text", alpha)
        if label:
            self.text(label, cx, cy + r + 46, 42, "accent" if hot else "text", alpha)

    def link(self, x0, y0, x1, y1, p=1.0, t=0.0, color="accent", alpha=1.0, flow=True):
        """Connection that draws itself, with a bright packet travelling along it."""
        if p <= 0.01:
            return
        ex, ey = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        self.line(x0, y0, ex, ey, self.border, 7, 0.9 * alpha)
        self.line(x0, y0, ex, ey, color, 3, 0.8 * alpha)
        if flow and p > 0.98:
            f = (t * 0.8) % 1.0
            px, py = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            self.glow(px, py, 36, color, 0.8 * alpha)
            self.circle(px, py, 8, fill="text", alpha=alpha)

    def network(self, cx, cy, w, h, layers=(3, 5, 5, 3), p=1.0, t=0.0, hot_path=None, alpha=1.0):
        """Layered neural-net: nodes, links, and pulses flowing left->right. hot_path = list of node idx per layer."""
        cols = len(layers)
        pos = []
        for li, n in enumerate(layers):
            x = cx - w / 2 + w * li / max(cols - 1, 1)
            pos.append([(x, cy - h / 2 + h * (j + 0.5) / n) for j in range(n)])
        for li in range(cols - 1):
            for a in pos[li]:
                for b in pos[li + 1]:
                    self.line(a[0], a[1], b[0], b[1], self.border, 2, 0.55 * alpha * p)
        if hot_path:
            for li in range(cols - 1):
                a, b = pos[li][hot_path[li]], pos[li + 1][hot_path[li + 1]]
                g = self.clamp(p * cols - li)
                self.link(a[0], a[1], b[0], b[1], g, t + li * 0.25, "accent", alpha)
        for li, col in enumerate(pos):
            for j, (x, y) in enumerate(col):
                hot = hot_path and hot_path[li] == j
                g = self.ease_back(self.clamp(p * cols - li * 0.6))
                if hot:
                    self.glow(x, y, 70, "accent", 0.5 * alpha * g)
                self.circle(x, y, 26 * g, fill="accent" if hot else self.lit(self.blue, -0.2),
                            outline="text" if hot else self.lit(self.blue, 0.3), width=3, alpha=alpha)

    def crowd(self, cx, cy, cols, rows, size=110, hot=None, p=1.0, alpha=1.0, gap=1.45):
        """Grid of person icons that pop in with a ripple; `hot` = (col,row) drawn in accent with a glow."""
        for r_ in range(rows):
            for c_ in range(cols):
                x = cx + (c_ - (cols - 1) / 2) * size * gap
                y = cy + (r_ - (rows - 1) / 2) * size * gap
                g = self.ease_back(self.clamp(p * 1.6 - (c_ + r_) / (cols + rows) * 0.6))
                if g <= 0.01:
                    continue
                is_hot = hot == (c_, r_)
                if is_hot:
                    self.glow(x, y, size * 1.5, "accent", 0.55 * alpha)
                self.icon("person", x, y + size * 0.1, size * g * (1.25 if is_hot else 1), "accent" if is_hot else "dim",
                          alpha * (1 if is_hot else 0.8))

    # ---------- lenses, light ----------
    def magnifier(self, x, y, r=130, alpha=1.0, color="accent"):
        """Transparent glass lens with glint and a handle (never hides what it covers)."""
        c = self.colour(color)
        a = math.radians(45)
        hx, hy = x + math.cos(a) * r, y + math.sin(a) * r
        self.line(hx, hy, x + math.cos(a) * (r + r * 0.95), y + math.sin(a) * (r + r * 0.95), color, int(r * 0.2), alpha)
        self.circle(x, y, r, outline=color, width=int(r * 0.14), alpha=alpha)
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=(*c, int(28 * alpha)))
        self.d.arc([x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72], 200, 260, fill=(255, 255, 255, int(160 * alpha)), width=int(r * 0.08))

    def rays(self, cx, cy, r=760, n=18, t=0.0, alpha=0.10, color="accent"):
        """Slowly rotating light rays behind a hero: instant cinematic depth."""
        c = self.colour(color)
        for i in range(n):
            a0 = t * 0.12 + i * math.tau / n
            a1 = a0 + math.tau / n * 0.16
            pts = [(cx, cy), (cx + math.cos(a0) * r, cy + math.sin(a0) * r), (cx + math.cos(a1) * r, cy + math.sin(a1) * r)]
            self.d.polygon(pts, fill=(*c, int(255 * alpha * 0.35)))
        self.glow(cx, cy, r * 0.5, color, alpha * 1.4)

    def flow_dots(self, x0, y0, x1, y1, t=0.0, n=6, color="accent", alpha=1.0, r=9):
        """Particles streaming along a line (data flowing)."""
        for i in range(n):
            f = (t * 0.45 + i / n) % 1.0
            self.circle(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r, fill=color, alpha=alpha * math.sin(f * math.pi))


PARTS_DOC = """
POLISHED PARTS (prefer these over raw rectangles; all take alpha, most take p=0..1 progress; they return rects):
K.phone(cx,cy,w=430,glow=0) -> screen rect (put content inside)      K.window(cx,cy,w,h,title,accent=False) -> content rect
K.bubble(cx,cy,w,h,text,side='left'|'right',hot=False,p=1)          K.tag(text,cx,cy,size=46,hot=False,p=1)  glossy word chip
K.doc(cx,cy,w=300,h=400,lines=6,angle=0,mark=None|'check'|'cross'|'flag',seed=1)  paper page, rotate with angle (degrees)
K.stamp(text,cx,cy,angle=-12,size=72,color='accent',p=1)  slam-in rubber stamp (e.g. FALSE, VERIFIED, WRONG)
K.bars(cx,cy,w,h,values,p=1,hot=None,labels=None)                  K.line_chart(cx,cy,w,h,values,p=1)  self-drawing line + glowing dot
K.counter(cx,cy,to,frm=0,p=1,size=200,prefix='',suffix='')           K.ring(cx,cy,r,value=.75,p=1,label=None) progress ring
K.node(cx,cy,label=None,icon=None,r=90,hot=False,p=1)               K.link(x0,y0,x1,y1,p=1,t=t)  self-drawing line with travelling packet
K.network(cx,cy,w,h,layers=(3,5,5,3),p=1,t=t,hot_path=[1,2,2,1])    K.crowd(cx,cy,cols,rows,size=110,hot=(col,row),p=1)
K.magnifier(x,y,r=130)  transparent lens, centre (x,y)                K.rays(cx,cy,t=t)  rotating light rays behind a hero
K.flow_dots(x0,y0,x1,y1,t=t)  particles streaming along a line         K.lit(colour, +/-0..1) lighter/darker variant of a colour
"""
