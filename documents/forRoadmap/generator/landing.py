"""source/landing.md からトップページの中身を作る。

md は見出し・段落・箇条書き・表・リンクしか使わないので、依存を増やさないよう最小の変換を自前で持つ。
"""
import html
import json
import math
import re
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
               lambda m: f'<a href="{html.escape(m[2])}">{m[1]}</a>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return s


def convert(md):
    out, i = [], 0
    L = md.split('\n')
    while i < len(L):
        l = L[i]
        if not l.strip():
            i += 1
        elif m := re.match(r'(#{1,3}) (.+)', l):
            n = len(m[1])
            title = m[2]
            i += 1
            # 使い方は各フェーズのページのヘルプで読ませ、トップページには出さない
            if n == 2 and title == HELP_SECTION:
                while i < len(L) and not re.match(r'#{1,%d} ' % n, L[i]):
                    i += 1
                continue
            # フェーズの人物像は、キャッチを全体マップに、説明文をフェーズ設計の図に載せるので、節としては出さない
            if title.startswith('Phase '):
                while i < len(L) and not re.match(r'#{1,3} (?!Phase)', L[i]):
                    i += 1
                out.append(overview(md))
                continue
            out.append(f'<h{n}>{inline(title)}</h{n}>')
        elif l.startswith('(図:'):
            out.append(phase_figure(md))
            i += 1
        elif l.startswith('|'):
            rows = []
            while i < len(L) and L[i].startswith('|'):
                rows.append([c.strip() for c in L[i].strip('|').split('|')])
                i += 1
            head, body = rows[0], rows[2:]
            if head == ['工程', '変化', '求められる力']:
                out.append(shift_figure(body))
                continue
            t = ['<div class="table"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>']
            prev = None
            for r in body:
                # 続く行の同じ分類は空欄にして区切りを見せる
                first = '' if r[0] == prev else inline(r[0])
                prev = r[0]
                t.append('<tr><td>' + first + '</td>' + ''.join(f'<td>{inline(c)}</td>' for c in r[1:]) + '</tr>')
            t.append('</tbody></table></div>')
            out.append(''.join(t))
        elif re.match(r'(- |\d+\. )', l):
            items = []
            while i < len(L) and (re.match(r'(- |\d+\. )', L[i]) or L[i].startswith('    ')):
                items.append(L[i])
                i += 1
            out.append(list_html(items))
        else:
            out.append(f'<p>{inline(l)}</p>')
            i += 1
    return '\n'.join(out)


def shift_figure(rows):
    """V字モデルの工程ごとに、起きた変化と求められる力を並べ、変化から力へ矢印でつなぐ図にする。"""
    o = ['<div class="sf" role="img" aria-label="AI 時代の開発の変化と、重要度が増した力の対応">',
         '<p class="sf-h" style="grid-column: 1">工程</p><p class="sf-h" style="grid-column: 2">変化</p><p class="sf-h" style="grid-column: 4">求められる力</p>']
    for k, (stage, change, power) in enumerate(rows):
        r = k + 2
        o.append(f'<div class="sf-st" style="grid-row: {r}">{inline(stage)}</div><div class="sf-from" style="grid-row: {r}">{inline(change)}</div>'
                 f'<div class="sf-arrow" style="grid-row: {r}"></div><div class="sf-to" style="grid-row: {r}">{inline(power)}</div>')
    return ''.join(o) + '</div>'


def list_html(items):
    tag = 'ol' if re.match(r'\d+\. ', items[0]) else 'ul'
    res, cur = [f'<{tag}>'], None
    for it in items:
        if it.startswith('    '):
            cur.setdefault('sub', []).append(it[4:])
            continue
        if cur:
            res.append(li(cur))
        cur = {'text': re.sub(r'^(- |\d+\. )', '', it)}
    res.append(li(cur))
    res.append(f'</{tag}>')
    return ''.join(res)


def li(c):
    sub = list_html(c['sub']) if c.get('sub') else ''
    return f'<li>{inline(c["text"])}{sub}</li>'


ORDER = ('はじめに', '全体マップ', 'フェーズ設計', '補足')
HELP_SECTION = '使い方'


def help_html(md):
    """各フェーズのページに出すヘルプの本文。"""
    body = re.search(rf'^## {HELP_SECTION}\n(.+?)(?=^## |\Z)', md, re.M | re.S)[1]
    return convert(body)


FIG = json.loads((Path(__file__).parent / 'phase_design.json').read_text(encoding='utf-8'))


def phase_figure(md):
    """フェーズ設計の同心円を SVG で描き、円・軸・壁に触れると右の欄に中身を出す。文言は phase_design.json から取る。"""
    cx, cy = 550, 520
    R = [160, 300, 440]
    mid = [R[0] * 0.69, (R[0] + R[1]) / 2, (R[1] + R[2]) / 2]
    size = [15, 19, 20]
    pt = lambda r, a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    o = [f'<svg class="pd-svg" viewBox="-90 0 1280 1040" role="img" aria-label="5つの軸と3つのフェーズの同心円。外側のフェーズほど担う範囲が広がる">']
    for k in (2, 1, 0):
        name = ' '.join(FIG['phases'][k])
        o.append(f'<circle class="pd-ring r{k}" data-k="phase" data-v="{k}" cx="{cx}" cy="{cy}" r="{R[k]}" tabindex="0" role="button" aria-label="{name}"/>')
    # 軸の扇形。軸に触れたとき、その方向に3フェーズでどう広がるかを浮かせる
    for i, ax in enumerate(FIG['axes']):
        a0, a1 = ax['angle'] - 36, ax['angle'] + 36
        x0, y0 = pt(R[2], a0); x1, y1 = pt(R[2], a1)
        o.append(f'<path class="pd-sector" data-i="{i}" d="M{cx},{cy} L{x0:.1f},{y0:.1f} A{R[2]},{R[2]} 0 0 0 {x1:.1f},{y1:.1f} Z"/>')
    for k in range(5):
        x, y = pt(R[2], 54 + k * 72)
        o.append(f'<line class="pd-div" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>')
    for i, ax in enumerate(FIG['axes']):
        for k, ls in enumerate(ax['cells']):
            x, y = pt(mid[k], ax['angle'])
            lh = size[k] * 1.3
            y0 = y - (len(ls) - 1) * lh / 2 + size[k] * 0.35
            spans = ''.join(f'<tspan x="{x:.0f}" y="{y0 + j * lh:.0f}">{html.escape(l)}</tspan>' for j, l in enumerate(ls))
            o.append(f'<text class="pd-cell p{k} a{i}" font-size="{size[k]}">{spans}</text>')
    for i, ax in enumerate(FIG['axes']):
        a = math.radians(ax['angle'])
        x = cx + (R[2] + 30 + 70 * abs(math.cos(a))) * math.cos(a)
        y = cy - (R[2] + 34 + 70 * abs(math.cos(a))) * math.sin(a)
        o.append(f'<g class="pd-axis" data-k="axis" data-v="{i}" tabindex="0" role="button" aria-label="軸 {ax["name"]}">'
                 f'<rect x="{x - 78:.0f}" y="{y - 21:.0f}" width="156" height="42" rx="21"/><text x="{x:.0f}" y="{y + 7:.0f}">{html.escape(ax["name"])}</text></g>')
    for k, (ph, name) in enumerate(FIG['phases']):
        y = cy + [0, mid[1], mid[2]][k]
        # フェーズ名は右の欄にあるので、図の箱には Phase の番号だけを書く
        w, h = 110, 40
        o.append(f'<a class="pd-label" href="phase{k + 1}.html" data-k="phase" data-v="{k}"><rect x="{cx - w / 2}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="10"/>'
                 f'<text x="{cx}" y="{y + 6:.0f}" class="pd-ph">{ph}</text></a>')
    o.append('</svg>')
    about = [(m[1], re.findall(r'^- (.+)$', m[2], re.M)) for m in (re.search(rf'^#+ Phase {n} .+\n\n(.+)\n\n((?:- .+\n)+?)\n?- ロードマップ', md, re.M) for n in (1, 2, 3))]
    side = ''.join(
        f'<section class="pd-ps" data-k="phase" data-v="{k}" tabindex="0"><p class="pd-eyebrow">{ph}</p><h4>{html.escape(name)}</h4>'
        f'<div class="pd-pb"><div><p class="pd-catch">{inline(about[k][0])}</p><ul class="pd-desc">{"".join(f"<li>{inline(x)}</li>" for x in about[k][1])}</ul></div></div>'
        '<div class="pd-pb pd-axb"><div><p class="pd-ax"></p></div></div></section>' for k, (ph, name) in enumerate(FIG['phases']))
    return (f'<div class="pd"><div class="pd-fig">{"".join(o)}</div>'
            f'<aside class="pd-info">{side}</aside>'
            '</div>')


PHASE_SRC = {1: 'phase1.md', 2: 'phase2.md', 3: 'phase3.md'}


def outline(path):
    bands = []
    for l in path.read_text(encoding='utf-8').split('\n'):
        if l.startswith('## '):
            bands.append((l[3:].strip(), []))
        # 最初の帯より前の ### は人物像の見出しでトピックではない
        elif l.startswith('### ') and bands:
            bands[-1][1].append(l[4:].strip())
    return bands


def overview(md):
    """フェーズページと同じく上から下へ流れる粗い全体図。幹の左に帯、右にその帯のトピックを置く。"""
    parts = []
    for n, src in PHASE_SRC.items():
        m = re.search(rf'^#+ Phase {n} (.+)\n\n(.+)$', md, re.M)
        parts.append(f'<div class="ov-head" id="phase{n}"><a class="ov-title" href="phase{n}.html"><small>Phase {n}</small>{html.escape(m[1])}</a>'
                     f'<div class="ov-about"><p class="ov-catch">{inline(m[2])}</p></div></div>')
        for band, topics in outline(ROOT / 'source' / src):
            chips = ''.join(f'<a class="tp" href="phase{n}.html#topic={quote(t)}">{html.escape(t)}</a>' for t in topics)
            parts.append(f'<div class="ov-row"><div class="ov-l"><a class="ov-band" href="phase{n}.html#band={quote(band)}">{html.escape(band)}</a></div>'
                         f'<div class="ov-r"><div class="ov-tps">{chips}</div></div></div>')
    return ('<h2>全体マップ</h2><p>すべてをそろえる必要はない。各フェーズの6割ほどができれば、その仕事を任され始める。残りは、仕事で必要になったときに身に付ければよい。</p><p>図の要素をクリックすると、そのロードマップが開く。</p>'
            f'<div class="overview">{"".join(parts)}</div>')


def build():
    md = (ROOT / 'source/landing.md').read_text(encoding='utf-8')
    body = convert(md)
    # 原稿の節の順ではなく、全体マップを最初に見せる順に並べ直す
    parts = re.split(r'(?=<h2>)', body)
    sec = {re.match(r'<h2>(.*?)</h2>', p)[1]: p for p in parts[1:]}
    assert set(sec) == set(ORDER), sorted(sec)
    body = parts[0] + ''.join(sec[k] for k in ORDER)
    return {'html': body, 'axes': [a['cells'] for a in FIG['axes']]}
