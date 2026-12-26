"""DFD の図を SVG に書き出すための部品。

図の定義は gen_dfd_figs.py にある。座標はすべて要素の中心で、単位は px。
"""
from html import escape
from pathlib import Path
from unicodedata import east_asian_width

IMAGES = Path(__file__).resolve().parent.parent / "images"
FONT = "Noto Sans JP, Noto Sans CJK JP, Hiragino Sans, Meiryo, sans-serif"
FILL, LINE, BAD, NOTE = "#cfe2f3", "#1b2026", "#cc0000", "#b45f06"
SIZE = 13
MARGIN = 8

PROCESS, STORE, FILE, QUEUE, ENTITY = "process", "store", "file", "queue", "entity"
STORES = {STORE, FILE, QUEUE}


def text_width(s, size=SIZE):
    return sum(size if east_asian_width(c) in "WFA" else size * 0.6 for c in s)


class Fig:
    """1枚の図。bad=True は守るべき規則を破った例で、規則の検査をしない。"""

    def __init__(self, name, alt, bad=False):
        self.name, self.alt, self.bad = name, alt, bad
        self.shapes, self.lines, self.nodes, self.box = [], [], [], []

    # ---- 要素 ----
    def _node(self, kind, x, y, w, h, label, svg, inner, dy=0, size=SIZE):
        for s in label.split("\n"):
            if text_width(s, size) > inner:
                raise ValueError(f"{self.name}: 「{s}」が要素の幅 {inner} に収まらない。w を広げるか改行する")
        self.shapes.append(svg)
        self.text(x, y + dy, label, size=size)
        n = {"kind": kind, "x": x, "y": y, "w": w, "h": h, "label": label}
        self.nodes.append(n)
        self._cover(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        return n

    def process(self, x, y, label="", w=66, h=48, red=False):
        a, b = x - w / 2, y - h / 2
        s = self._style(red)
        bar = 8 if w < 100 else 12
        svg = (f'<rect x="{a}" y="{b}" width="{w}" height="{h}" {s}/>'
               f'<path d="M{a + bar},{b} v{h} M{a + w - bar},{b} v{h}" {s}/>')
        return self._node(PROCESS, x, y, w, h, label, svg, w - bar * 2)

    def store(self, x, y, label="", w=62, h=52, red=False):
        a, b, r = x - w / 2, y - h / 2, 8
        s = self._style(red)
        svg = (f'<path d="M{a},{b + r} a{w / 2},{r} 0 0 1 {w},0 v{h - 2 * r} a{w / 2},{r} 0 0 1 {-w},0 z" {s}/>'
               f'<path d="M{a},{b + r} a{w / 2},{r} 0 0 0 {w},0" {self._style(red, "none")}/>')
        return self._node(STORE, x, y, w, h, label, svg, w - 4, dy=6)

    def file(self, x, y, label="", w=62, h=48, fill=FILL):
        a, b, d = x - w / 2, y - h / 2, 6
        svg = (f'<path d="M{a},{b} h{w} v{h - d} c{-w * .4},0 {-w * .45},{d * 2} {-w},{d * .6} z" '
               f'{self._style(False, fill)}/>')
        return self._node(FILE, x, y, w, h, label, svg, w - 2, dy=-3)

    def queue(self, x, y, label="", w=86, h=50):
        a, b, r = x - w / 2, y - h / 2, 14
        svg = (f'<path d="M{a + r},{b} h{w - 2 * r} a{r},{h / 2} 0 0 1 0,{h} h{-(w - 2 * r)} a{r},{h / 2} 0 0 1 0,{-h} z" {self._style()}/>'
               f'<path d="M{a + w - r},{b} a{r},{h / 2} 0 0 0 0,{h}" {self._style(False, "none")}/>')
        n = self._node(QUEUE, x, y, w, h, "", svg, w)
        self.text(x - r / 2, y, label)
        n["label"] = label
        return n

    def entity(self, x, y, label="", w=68, h=48, size=SIZE):
        svg = f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="9" {self._style()}/>'
        return self._node(ENTITY, x, y, w, h, label, svg, w - 4, size=size)

    def system(self, x, y, label, w=96, h=48, size=SIZE):
        """外部システム接続（五角形）。"""
        a, b, t = x - w / 2, y - h / 2, 20
        svg = f'<path d="M{a},{b} h{w - t} l{t},{h / 2} l{-t},{h / 2} h{-(w - t)} z" {self._style()}/>'
        n = self._node(ENTITY, x, y, w, h, "", svg, w)
        self.text(x - t / 3, y, label, size=size)
        n["label"] = label
        return n

    def decision(self, x, y, label, w=84, h=58, red=False):
        svg = f'<path d="M{x - w / 2},{y} L{x},{y - h / 2} L{x + w / 2},{y} L{x},{y + h / 2} z" {self._style(red)}/>'
        return self._node("decision", x, y, w, h, label, svg, w - 20)

    def person(self, x, y, label):
        svg = (f'<circle cx="{x}" cy="{y}" r="15" {self._style()}/>'
               f'<circle cx="{x - 5}" cy="{y - 4}" r="1.5" fill="{LINE}"/><circle cx="{x + 5}" cy="{y - 4}" r="1.5" fill="{LINE}"/>'
               f'<path d="M{x - 7},{y + 4} q7,7 14,0" {self._style(False, "none")}/>')
        n = self._node("person", x, y, 30, 30, "", svg, 30)
        self.text(x, y + 28, label)
        return n

    # ---- 飾り ----
    def text(self, x, y, label, size=SIZE, anchor="middle", color=LINE, bold=False):
        if not label:
            return
        rows = label.split("\n")
        lh = size * 1.25
        for i, s in enumerate(rows):
            yy = y + (i - (len(rows) - 1) / 2) * lh + size * 0.36
            weight = ' font-weight="700"' if bold else ""
            self.lines.append(f'<text x="{x}" y="{yy:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{weight}>{escape(s)}</text>')
            w = text_width(s, size)
            left = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
            self._cover(left, yy - size, left + w, yy + 3)

    def group(self, x1, y1, x2, y2, red=False):
        color, width, rx = (BAD, 2, 0) if red else (LINE, 1, 16)
        self.shapes.append(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" rx="{rx}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="6 4"/>')
        self._cover(x1, y1, x2, y2)
        return {"kind": "group", "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "w": x2 - x1, "h": y2 - y1, "label": ""}

    def lane(self, y, x1, x2):
        self.shapes.append(f'<path d="M{x1},{y} H{x2}" stroke="{LINE}" stroke-dasharray="5 4" fill="none"/>')
        self._cover(x1, y, x2, y)

    # ---- データフロー ----
    def flow(self, a, b, route="rl", out=0, into=0, mid=None, red=False, dash=False):
        """a から b への矢印。route は出る辺と入る辺（l r t b）、out / into は辺の中央からのずれ、mid は折れる位置。"""
        if not self.bad and not dash:
            if a["kind"] == b["kind"] == PROCESS or (a["kind"] in STORES and b["kind"] in STORES):
                raise ValueError(f"{self.name}: 「{a['label']}」と「{b['label']}」を直結している")
        (x1, y1), (x2, y2) = self._port(a, route[0], out), self._port(b, route[1], into)
        h1, h2 = route[0] in "lr", route[1] in "lr"
        if h1 and h2:
            if route[0] == route[1]:
                m = mid if mid is not None else (max(x1, x2) + 18 if route[0] == "r" else min(x1, x2) - 18)
            else:
                m = mid if mid is not None else (x1 + x2) / 2
            pts = [(x1, y1), (m, y1), (m, y2), (x2, y2)]
        elif not h1 and not h2:
            if route[0] == route[1]:
                m = mid if mid is not None else (max(y1, y2) + 16 if route[0] == "b" else min(y1, y2) - 16)
            else:
                m = mid if mid is not None else (y1 + y2) / 2
            pts = [(x1, y1), (x1, m), (x2, m), (x2, y2)]
        else:
            pts = [(x1, y1), (x2, y1) if h1 else (x1, y2), (x2, y2)]
        self.arrow(pts, red=red, dash=dash)

    def arrow(self, pts, red=False, dash=False, both=False, color=None, width=None, head=None):
        color = color or (BAD if red else LINE)
        width = width or (2 if red else 1.1)
        head = head or (10 if red else 7)
        p = [pts[0]] + [q for o, q in zip(pts, pts[1:]) if q != o]
        ends = [self._head(p[-2], p[-1], head, color)]
        q = p[:-1] + [ends[0][1]]
        if both:
            ends.append(self._head(p[1], p[0], head, color))
            q[0] = ends[1][1]
        d = "M" + " L".join(f"{x:g},{y:g}" for x, y in q)
        dashed = ' stroke-dasharray="4 3"' if dash else ""
        self.shapes.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dashed}/>' + "".join(e[0] for e in ends))
        for x, y in p:
            self._cover(x - 4, y - 4, x + 4, y + 4)

    @staticmethod
    def _head(frm, to, n, color):
        dx, dy = to[0] - frm[0], to[1] - frm[1]
        z = (dx * dx + dy * dy) ** .5
        ux, uy = dx / z, dy / z
        bx, by, r = to[0] - ux * n, to[1] - uy * n, n * .4
        pts = f"{to[0]:.1f},{to[1]:.1f} {bx - uy * r:.1f},{by + ux * r:.1f} {bx + uy * r:.1f},{by - ux * r:.1f}"
        return f'<polygon points="{pts}" fill="{color}"/>', (round(bx, 1), round(by, 1))

    @staticmethod
    def _port(n, side, off):
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        return {"l": (x - w / 2, y + off), "r": (x + w / 2, y + off), "t": (x + off, y - h / 2), "b": (x + off, y + h / 2 - (1 if n["kind"] == FILE else 0))}[side]

    @staticmethod
    def _style(red=False, fill=FILL):
        return f'fill="{fill}" stroke="{BAD if red else LINE}" stroke-width="{2 if red else 1}"'

    def _cover(self, *b):
        self.box.append(b)

    # ---- 書き出し ----
    def save(self):
        if not self.bad:
            names = [n["label"] for n in self.nodes if n["label"] and n["kind"] != ENTITY]
            dup = {s for s in names if names.count(s) > 1}
            if dup:
                raise ValueError(f"{self.name}: 同じ要素を複数描いている {dup}")
        x1, y1 = min(b[0] for b in self.box) - MARGIN, min(b[1] for b in self.box) - MARGIN
        w, h = max(b[2] for b in self.box) + MARGIN - x1, max(b[3] for b in self.box) + MARGIN - y1
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x1:g} {y1:g} {w:g} {h:g}" width="{w:g}" height="{h:g}" font-family="{FONT}">',
             f"<title>{escape(self.alt)}</title>",
             f'<rect x="{x1:g}" y="{y1:g}" width="{w:g}" height="{h:g}" fill="#ffffff"/>',
             *self.shapes, *self.lines, "</svg>"]
        IMAGES.mkdir(exist_ok=True)
        (IMAGES / f"{self.name}.svg").write_text("\n".join(o) + "\n", encoding="utf-8")
