"""Hand-built complete scene layouts. The art director picks one per narration line and fills in the words.

Why: letting a model invent whole layouts gave uneven quality (some scenes great, some sparse or cluttered).
Each template here is a finished, art-directed composition built from scene_parts: it fills the hero zone
(y=300..1280), has background / mid / hero layers, staggered entrances, idle motion and a payoff beat, and
tolerates any text (sizes are auto-fitted, long text wraps). Mixed into Kit as `K.tpl_<name>(t, u, p)`;
`p` is a plain dict of parameters. Scene code generated from a template is a one-line call, so it is cached,
validated and hand-editable like any other scene.
"""
from __future__ import annotations

import math

from reel_generator import procedural as P


def _s(p, key, default=""):
    v = p.get(key, default)
    return default if v is None else str(v)


class Templates:
    # ---------- shared helpers ----------
    def _fit(self, text, size, maxw, lo=44):
        plain = str(text).replace("*", "")
        while size > lo and self.d.textlength(plain, font=P.font(size, "bold")) > maxw:
            size -= 4
        return max(size, lo)

    def _msg(self, text, edge_x, y_top, maxw, side="left", hot=False, p=1.0, size=46):
        """Chat message sized to its text (wraps). edge_x is the bubble's left edge (side='left') or right edge
        ('right'). Returns the bottom y so messages can be stacked."""
        lines = self.wrap(text, size, maxw - 70)
        f = P.font(size, "bold")
        w = max(self.d.textlength(ln, font=f) for ln in lines) + 70
        h = len(lines) * size * 1.28 + 46
        cx = edge_x + w / 2 if side == "left" else edge_x - w / 2
        cy = y_top + h / 2
        self.bubble(cx, cy, w, h, "", side=side, hot=hot, p=p)
        if p > 0.8:
            a = self.clamp((p - 0.8) * 6)
            for i, ln in enumerate(lines):
                self.text(ln, cx, cy + (i - (len(lines) - 1) / 2) * size * 1.28, size, "bg" if hot else "text", a, shadow=not hot)
        return y_top + h + 44

    def _typing_dots(self, x, y, t, alpha=1.0):
        self.bubble(x + 70, y, 140, 80, "", side="left", alpha=alpha)
        for i in range(3):
            self.circle(x + 32 + i * 38, y, 11, fill="text", alpha=alpha * (0.35 + 0.65 * self.pulse(t - i * 0.15, 1.6)))

    def _headline(self, text, u, a=0.02, b=0.14, y=345, size=62):
        if text:
            self.text(text, self.CX, y, self._fit(text, size, 940), "text", self.step(u, a, b))

    # ---------- 1. chat reply ----------
    def tpl_chat_reply(self, t, u, p):
        """Phone chat: question, typing dots, confident reply, optional stamp + floating badge."""
        K = self
        K.rays(K.CX, K.CY, t=t)
        sx0, sy0, sx1, sy1 = K.phone(K.CX, 790, w=510, glow=K.step(u, 0.0, 0.15))
        pad = 34
        y = sy0 + 30
        y = K._msg(_s(p, "q", "Is that true?"), sx1 - pad, y, 400, "right", p=K.step(u, 0.06, 0.2))
        gap = K.step(u, 0.2, 0.3) * (1 - K.step(u, 0.36, 0.4))
        if gap > 0.02:
            K._typing_dots(sx0 + pad, y + 40, t, gap)
        y = K._msg(_s(p, "a", "Absolutely!"), sx0 + pad, y, 410, "left", hot=True, p=K.step(u, 0.36, 0.5), size=48)
        if p.get("note"):
            K.tag(_s(p, "note"), K.CX, y + 40, size=44, p=K.step(u, 0.5, 0.62))
        K.node(150, 420, None, _s(p, "icon", "chip"), r=84, hot=True, p=K.step(u, 0.1, 0.3))
        K.flow_dots(150 + 90, 430, sx0 + 30, 520, t=t, alpha=K.step(u, 0.3, 0.4))
        if p.get("stamp"):
            K.stamp(_s(p, "stamp"), K.CX, 1130, angle=-10, size=96, p=K.step(u, 0.72, 0.84))
        K.doc(930, 1010, 230, 300, angle=9, mark=_s(p, "mark", "flag"), seed=2, alpha=K.step(u, 0.55, 0.7))

    # ---------- 2. document check ----------
    def tpl_doc_check(self, t, u, p):
        """Fan of documents scanned by a magnifier; verdict marks land; optional stamp."""
        K = self
        K.rays(K.CX, K.CY, t=t)
        K._headline(_s(p, "title"), u)
        marks = list(p.get("marks") or ["cross", "check", "cross"])[:3] + ["flag"] * 3
        spec = [(-262, 840, -9, 330, 440, 0.10), (262, 840, 9, 330, 440, 0.18), (0, 730, 0, 440, 580, 0.02)]
        for i, (dx, cy, ang, w, h, a0) in enumerate(spec):
            g = K.ease_out(K.step(u, a0, a0 + 0.2))
            K.doc(K.CX + dx, cy + (1 - g) * 500, w, h, lines=7, angle=ang * g, alpha=g, seed=i + 1,
                  mark=marks[i] if K.step(u, 0.45 + 0.09 * i, 0.55 + 0.09 * i) > 0.5 else None)
        m = K.step(u, 0.22, 0.9)
        mx = K.CX + math.sin(m * math.pi * 2.2) * 230
        my = 700 + math.sin(m * math.pi * 3.1) * 130
        K.magnifier(mx, my, 105, alpha=K.step(u, 0.2, 0.3) * (1 - K.step(u, 0.9, 0.97)))
        if p.get("stamp"):
            K.stamp(_s(p, "stamp"), K.CX, 1215, angle=-8, size=88, p=K.step(u, 0.78, 0.9))

    # ---------- 3. next-word prediction ----------
    def tpl_predict(self, t, u, p):
        """Window with a typed sentence + ranked candidate words with probability bars; the chosen one lights up."""
        K = self
        K.rays(K.CX, 760, t=t, alpha=0.07)
        cx0, cy0, cx1, cy1 = K.window(K.CX, 560, 920, 430, _s(p, "title", "next word"), alpha=K.step(u, 0, 0.1), accent=True)
        sent = _s(p, "sentence", "The cat sat on the")
        size = K._fit(sent, 72, 820)
        K.typed(sent, K.CX, 560, start=0.35, cps=max(8, len(sent) / max(1.6, 0.4 * 6)), size=size)
        opts = (p.get("options") or [["mat", 42], ["sofa", 23], ["floor", 17], ["moon", 6]])[:4]
        chosen = int(p.get("chosen", 0))
        y0 = 905
        for i, (word, pct) in enumerate(opts):
            g = K.step(u, 0.40 + i * 0.07, 0.52 + i * 0.07)
            if g <= 0.01:
                continue
            y = y0 + i * 108
            hot = i == chosen and K.step(u, 0.72, 0.8) > 0.5
            K.rect(110, y - 40, 970, y + 40, fill=K.panel, outline=K.border, width=2, radius=40, alpha=g, shadow=False)
            K.text(str(word), 150, y, 50, "accent" if hot else "text", g, anchor="lm")
            full = 360 * float(pct) / 100 * 2.2
            bw = max(14, min(360, full)) * g
            if hot:
                K.glow(430 + bw / 2, y, 200, "accent", 0.35)
            K._grad(430, y - 18, 430 + bw, y + 18, K.lit("accent" if hot else K.blue, 0.15),
                    K.lit("accent" if hot else K.blue, -0.3), radius=18, alpha=g)
            K.text(f"{int(pct)}%", 940, y, 44, "accent" if hot else "dim", g, anchor="rm")

    # ---------- 4. network flow ----------
    def tpl_network(self, t, u, p):
        """Source node -> glowing neural net -> result node, with data pulses and an optional verdict tag."""
        K = self
        K.rays(K.CX, K.CY, t=t, alpha=0.08)
        K.node(K.CX, 400, _s(p, "src", "You"), _s(p, "src_icon", "person"), r=82, p=K.step(u, 0.0, 0.14))
        K.link(K.CX, 545, K.CX, 600, K.step(u, 0.12, 0.26), t)
        K.network(K.CX, 790, 860, 330, layers=(3, 5, 6, 5, 3), p=K.step(u, 0.14, 0.6), t=t, hot_path=[1, 3, 2, 3, 1])
        K.link(K.CX, 970, K.CX, 1035, K.step(u, 0.6, 0.72), t)
        K.node(K.CX, 1120, _s(p, "dst", "Answer"), _s(p, "dst_icon", "chat"), r=82, hot=True, p=K.step(u, 0.66, 0.8))
        if p.get("tag"):
            K.tag(_s(p, "tag"), K.CX, 1250, size=46, hot=True, p=K.step(u, 0.8, 0.92))

    # ---------- 5. stat reveal ----------
    def tpl_stat(self, t, u, p):
        """Giant count-up number with a label and a supporting chart (bars | line | ring)."""
        K = self
        K.rays(K.CX, 560, t=t)
        K.counter(K.CX, 560, int(p.get("number", 87)), p=K.step(u, 0.04, 0.5), size=270,
                  prefix=_s(p, "prefix"), suffix=_s(p, "suffix", "%"))
        K.text(_s(p, "label", "of the time"), K.CX, 745, K._fit(_s(p, "label", "of the time"), 62, 900), "text", K.step(u, 0.3, 0.45))
        kind = _s(p, "kind", "bars")
        vals = list(p.get("values") or [3, 5, 4, 8, 6, 9])
        g = K.step(u, 0.35, 0.85)
        if kind == "line":
            K.line_chart(K.CX, 1040, 840, 330, vals, p=g)
        elif kind == "ring":
            K.ring(K.CX, 1040, 190, min(1.0, float(p.get("number", 87)) / 100), p=g, width=44)
        else:
            K.bars(K.CX, 1050, 800, 300, vals, p=g, hot=int(p.get("hot", len(vals) - 1)))

    # ---------- 6. versus ----------
    def tpl_versus(self, t, u, p):
        """Two stacked cards (A vs B) with a VS badge; the winner glows with a check, the loser dims with a cross."""
        K = self
        K.rays(K.CX, K.CY, t=t, alpha=0.07)
        a, b = p.get("a") or {}, p.get("b") or {}
        win = _s(p, "win", "a")
        v = K.step(u, 0.62, 0.78)
        for key, d, cy, sgn in (("a", a, 520, -1), ("b", b, 1040, 1)):
            g = K.ease_out(K.step(u, 0.04 if key == "a" else 0.16, 0.26 if key == "a" else 0.38))
            x = K.CX + sgn * (1 - g) * 700
            hot = win == key and v > 0.5
            dim = (win != key) and v > 0.5
            al = (0.55 if dim else 1.0) * g
            if hot:
                K.glow(x, cy, 520, "accent", 0.35)
            K._grad(x - 440, cy - 170, x + 440, cy + 170, K.lit("accent" if hot else K.panel, 0.12 if hot else 0.2),
                    K.lit("accent" if hot else K.panel, -0.35), radius=40, alpha=al, outline="accent" if hot else K.border, width=4)
            K.icon(_s(d, "icon", "person"), x - 300, cy, 150, "bg" if hot else "text", al)
            tc = "bg" if hot else "text"
            K.text(_s(d, "title", "A"), x + 70, cy - 52, K._fit(_s(d, "title", "A"), 62, 560), tc, al)
            K.text(_s(d, "line", ""), x + 70, cy + 40, K._fit(_s(d, "line", ""), 46, 580), tc if hot else "dim", al, bold=False)
            if v > 0.2:
                K.icon("check" if hot else "cross" if dim else "star", x + 380, cy - 110, 90 * K.ease_back(v),
                       "bg" if hot else "accent", 1.0 if (hot or dim) else 0.0)
        K.node(K.CX, 780, None, None, r=70, hot=True, p=K.step(u, 0.4, 0.55))
        K.text("VS", K.CX, 780, 60, "bg", K.step(u, 0.45, 0.58))

    # ---------- 7. steps ----------
    def tpl_steps(self, t, u, p):
        """Vertical pipeline of 3-4 steps, connected; each lights up in turn."""
        K = self
        K.rays(K.CX, K.CY, t=t, alpha=0.07)
        steps = (p.get("steps") or [["Ask", "chat"], ["Predict", "chip"], ["Answer", "check"]])[:4]
        n = len(steps)
        ys = [420 + i * (820 / max(n - 1, 1) if n > 1 else 0) for i in range(n)]
        if n == 3:
            ys = [440, 780, 1120]
        for i in range(n - 1):
            K.link(250, ys[i] + 85, 250, ys[i + 1] - 85, K.step(u, 0.12 + i * 0.22, 0.3 + i * 0.22), t)
        for i, (label, icon) in enumerate(steps):
            a0 = 0.04 + i * 0.22
            g = K.step(u, a0, a0 + 0.14)
            on = K.step(u, a0 + 0.14, a0 + 0.24) > 0.5
            last = i == n - 1
            if g <= 0.01:
                continue
            K.rect(130 + (1 - g) * 600, ys[i] - 78, 960 + (1 - g) * 600, ys[i] + 78, fill=K.panel,
                   outline="accent" if on else K.border, width=3 if on else 2, radius=78, alpha=g, shadow=False)
            K.node(250, ys[i], None, str(icon), r=78, hot=on, p=g)
            K.text(str(label), 380, ys[i], K._fit(label, 60, 540), "accent" if on else "text", g, anchor="lm")
            if on and last:
                K.glow(250, ys[i], 260, "accent", 0.4)

    # ---------- 8. one in a crowd ----------
    def tpl_crowd_one(self, t, u, p):
        """Grid of people; a spotlight scans, then locks onto one with a callout."""
        K = self
        K.rays(K.CX, 800, t=t, alpha=0.07)
        cols, rows = 4, 4
        lock = K.step(u, 0.55, 0.7) > 0.5
        target = (2, 1)
        if lock:
            hot = target
        else:
            k = int(u * 26) % (cols * rows)
            hot = (k % cols, k // cols)
        K.crowd(K.CX, 790, cols, rows, size=148, hot=hot, p=K.step(u, 0.0, 0.4))
        if lock:
            x = K.CX + (target[0] - 1.5) * 148 * 1.45
            y = 790 + (target[1] - 1.5) * 148 * 1.45
            K.circle(x, y, 150 + 14 * K.pulse(t, 1.2), outline="accent", width=5, alpha=0.8)
            K.tag(_s(p, "tag", "this one"), x, y - 190, size=46, hot=True, p=K.step(u, 0.7, 0.82))
        K.text(_s(p, "label", ""), K.CX, 345, K._fit(_s(p, "label", ""), 62, 940), "text", K.step(u, 0.02, 0.14))

    # ---------- 9. kinetic statement ----------
    def tpl_bigword(self, t, u, p):
        """Huge stacked words that slam in one after another; *accent* words glow. A giant ghost icon sits behind."""
        K = self
        lines = list(p.get("lines") or ["THE AI", "*DOESN'T KNOW*"])[:3]
        K.rays(K.CX, K.CY, t=t, alpha=0.12)
        icon = _s(p, "icon", "chip")
        K.icon(icon, K.CX, 790, 760, "dim", 0.10 + 0.04 * K.pulse(t, 0.5))
        n = len(lines)
        gapy = 230
        y0 = 790 - (n - 1) * gapy / 2
        for i, ln in enumerate(lines):
            a0 = 0.05 + i * 0.2
            g = K.step(u, a0, a0 + 0.12)
            if g <= 0.01:
                continue
            size = K._fit(ln, 170, 940, lo=70)
            sc = 1 + (1 - K.ease_back(g)) * 0.5
            hot = "*" in ln
            if hot:
                K.glow(K.CX, y0 + i * gapy, 520, "accent", 0.30 * g)
            K.text(ln, K.CX, y0 + i * gapy + (1 - g) * 60, int(size * sc), "text", g)
            if hot and g > 0.9:
                w = K.d.textlength(ln.replace("*", ""), font=P.font(size, "bold"))
                K.rect(K.CX - w / 2, y0 + i * gapy + size * 0.62, K.CX - w / 2 + w * K.step(u, a0 + 0.12, a0 + 0.3),
                       y0 + i * gapy + size * 0.62 + 12, fill="accent", radius=6, shadow=False)

    # ---------- 10. call to action ----------
    def tpl_cta(self, t, u, p):
        """Glowing avatar orb with expanding rings, a Follow button that gets pressed and turns to Following,
        a ringing bell and hearts floating up."""
        K = self
        K.rays(K.CX, 640, t=t, alpha=0.13)
        for i in range(3):
            f = (t * 0.45 + i / 3) % 1.0
            K.circle(K.CX, 640, 150 + f * 330, outline="accent", width=4, alpha=0.5 * (1 - f))
        K.sphere(K.CX, 640, 150 * K.ease_back(K.step(u, 0.0, 0.18)))
        K.icon("person", K.CX, 650, 170, "bg", K.step(u, 0.1, 0.22))
        K.text(_s(p, "handle", "@yourchannel"), K.CX, 880, K._fit(_s(p, "handle", "@yourchannel"), 56, 860), "text", K.step(u, 0.2, 0.32))
        press = K.step(u, 0.55, 0.6) * (1 - K.step(u, 0.6, 0.66))
        done = K.step(u, 0.6, 0.66) > 0.5
        g = K.ease_back(K.step(u, 0.3, 0.46))
        bw, bh = 520 * g * (1 - 0.06 * press), 140 * g * (1 - 0.06 * press)
        if bw > 10:
            top, bot = (K.lit("accent", 0.2), K.lit("accent", -0.25)) if not done else (K.lit(K.panel, 0.25), K.lit(K.panel, -0.2))
            if not done:
                K.glow(K.CX, 1030, 380, "accent", 0.35)
            K._grad(K.CX - bw / 2, 1030 - bh / 2, K.CX + bw / 2, 1030 + bh / 2, top, bot, radius=int(bh / 2), alpha=1.0,
                    outline=None if not done else "accent", width=3)
            if g > 0.9:
                K.text("Following" if done else "Follow", K.CX + (30 if done else 0), 1030, 60, "accent" if done else "bg", 1.0, shadow=not done)
                if done:
                    K.icon("check", K.CX - 135, 1030, 62, "accent", 1.0)
        shake = math.sin(t * 22) * 10 * K.step(u, 0.7, 0.74) * (1 - K.step(u, 0.88, 0.95))
        K.node(K.CX + 340 + shake, 1030, None, "clock", r=62, hot=done, p=K.step(u, 0.5, 0.62))
        rng = K.rng(9)
        for i in range(9):
            st = 0.62 + rng.uniform(0, 0.25)
            f = K.clamp((u - st) / 0.28)
            if 0 < f < 1:
                x = K.CX + (1 if i % 2 else -1) * rng.uniform(260, 420) + math.sin(f * 6 + i) * 24
                K.icon("heart", x, 1150 - f * 520, 60 + rng.uniform(0, 30), "accent", math.sin(f * math.pi), fill="accent")


TEMPLATE_DOC = """
TEMPLATES (finished, polished layouts - PICK ONE per scene and fill its params; keep every string SHORT):
chat_reply   - phone chat: question bubble, typing dots, confident reply bubble, optional stamp.
               params: q (<=30 chars), a (<=40), note (<=20, optional chip), stamp (optional e.g. "FALSE"), mark ("check"|"cross"|"flag"), icon
doc_check    - fan of documents scanned by a magnifier; verdict marks land. params: title (<=28), marks (3 of "check"|"cross"|"flag"; they are VERDICTS: cross = fails/false, check = passes/true, so make them agree with the stamp), stamp (optional)
predict      - next-word prediction: typed sentence + ranked word candidates with % bars.
               params: sentence (<=34), options ([[word, pct], ... 3-4]), chosen (index), title
network      - source node -> neural net -> result node. params: src, src_icon, dst, dst_icon, tag (optional <=22)
stat         - giant count-up number + chart. params: number (integer), suffix ("%","x",...), prefix, label (<=30), kind ("bars"|"line"|"ring"), values (4-7 numbers), hot (index)
versus       - two stacked cards A vs B, winner glows. params: a {title,icon,line}, b {title,icon,line}, win ("a"|"b")
steps        - vertical 3-4 step pipeline lighting up in order. params: steps ([[label, icon], ...])
crowd_one    - grid of people, spotlight locks on one. params: label (<=30), tag (<=16)
bigword      - huge kinetic statement, up to 3 lines (wrap emphasis in *stars*). params: lines (<=14 chars each), icon
cta          - follow call-to-action with avatar, Follow button, hearts. params: handle
ICON NAMES: person chat doc search gear lock heart star check cross bolt globe book database chip clock cloud phone eye
"""

TEMPLATE_NAMES = ["chat_reply", "doc_check", "predict", "network", "stat", "versus", "steps", "crowd_one", "bigword", "cta"]
