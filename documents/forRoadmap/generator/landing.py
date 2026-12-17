"""source/landing.md からトップページ index.html を作る。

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
    data = {'axes': [a['cells'] for a in FIG['axes']]}
    return (f'<div class="pd"><div class="pd-fig">{"".join(o)}</div>'
            f'<aside class="pd-info">{side}</aside>'
            '</div>'
            f'<script>const PD = {json.dumps(data, ensure_ascii=False)};</script><script>{PD_JS}</script>')


PD_JS = r"""
(() => {
  const fig = document.querySelector('.pd');
  const ax = fig.querySelectorAll('.pd-ax');
  let pinned = null;
  function show(k, v) {
    fig.dataset.k = k || ''; fig.dataset.v = v ?? '';
    // 軸に触れたら、各フェーズの欄にその軸の到達点だけを出して、外へ広がる様子を縦に読ませる
    if (k === 'axis') ax.forEach((p, i) => { p.textContent = PD.axes[v][i].join(''); });
  }
  fig.querySelectorAll('[data-k]').forEach(el => {
    const on = () => show(el.dataset.k, el.dataset.v);
    el.addEventListener('mouseenter', on);
    el.addEventListener('focus', on);
    el.addEventListener('mouseleave', () => pinned ? show(...pinned) : show());
    el.addEventListener('blur', () => pinned ? show(...pinned) : show());
    // タッチではホバーが無いので、押した対象を固定して見せる。フェーズ名の箱はリンクのまま遷移させる
    if (el.tagName === 'a') return;
    if (el.classList.contains('pd-ps')) { el.addEventListener('click', () => el.classList.toggle('closed')); return; }
    el.addEventListener('click', () => { pinned = [el.dataset.k, el.dataset.v]; show(...pinned); });
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); el.dispatchEvent(new Event('click')); } });
  });
})();
"""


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
    return ('<h2>全体マップ</h2><p>図の要素をクリックすると、そのロードマップが開く。</p>'
            f'<div class="overview">{"".join(parts)}</div>')


CSS = '''
:root { --paper: #f8f7f2; --ink: #1d1f24; --muted: #62656d; --rule: #d9d6cb; --wire: #2f6fd0; --panel: #ffffff; --topic: #f6d743; --wall: #e05a2b;
  --f-head: "Zen Kaku Gothic New", "Noto Sans JP", sans-serif; --f-body: "Noto Sans JP", system-ui, sans-serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --paper: #15171b; --ink: #e9e6dc; --muted: #9a9ca3; --rule: #343740; --wire: #6b9df0; --panel: #1d2026; --topic: #e2c53a; --wall: #f07a4b; color-scheme: dark; } }
:root[data-theme="dark"] { --paper: #15171b; --ink: #e9e6dc; --muted: #9a9ca3; --rule: #343740; --wire: #6b9df0; --panel: #1d2026; --topic: #e2c53a; --wall: #f07a4b; color-scheme: dark; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--f-body); font-size: 16px; line-height: 1.85; }
main { max-width: 860px; margin: 0 auto; padding: 56px 16px 96px; }
h1, h2, h3 { font-family: var(--f-head); line-height: 1.4; }
h1 { font-size: 32px; font-weight: 900; margin: 0 0 20px; }
h2 { font-size: 23px; font-weight: 700; margin: 56px 0 14px; padding-bottom: 8px; border-bottom: 2px solid var(--ink); }
h3 { font-size: 18px; font-weight: 700; margin: 32px 0 8px; }
p { margin: 0 0 14px; }
ul, ol { margin: 0 0 14px; padding-left: 1.6em; }
li { margin: 4px 0; }
li > ol, li > ul { margin: 4px 0 0; }
li > ol { list-style: lower-alpha; }
a { color: var(--wire); }
.sf { display: grid; grid-template-columns: 7.5em minmax(0, 1.4fr) 56px minmax(0, 1fr); gap: 10px 0; margin: 20px 0 24px; }
@media (max-width: 600px) { .sf { grid-template-columns: 4.5em minmax(0, 1fr) 24px minmax(0, 1fr); } .sf-st { margin-right: 6px; padding: 6px 4px; font-size: 12px; } .sf-from, .sf-to { padding: 8px 10px; font-size: 13px; } }
.sf-h { margin: 0; font-size: 13px; font-weight: 700; color: var(--muted); }
.sf-st { grid-column: 1; display: flex; align-items: center; justify-content: center; margin-right: 10px; padding: 6px 10px; background: var(--ink); color: var(--paper); border-radius: 10px; font-weight: 700; font-size: 13px; line-height: 1.4; text-align: center; }
.sf-from { grid-column: 2; display: flex; align-items: center; padding: 10px 14px; background: var(--panel); border: 1px solid var(--rule); border-radius: 10px; font-size: 14.5px; line-height: 1.6; }
.sf-arrow { grid-column: 3; position: relative; }
.sf-arrow::before { content: ""; position: absolute; left: 0; right: 10px; top: 50%; border-top: 2px solid var(--ink); }
.sf-arrow::after { content: ""; position: absolute; right: 2px; top: calc(50% - 6px); border: 6px solid transparent; border-left: 9px solid var(--ink); border-right: 0; }
.sf-to { grid-column: 4; display: flex; align-items: center; padding: 10px 14px; background: var(--topic); color: #1d1f24; border: 1.5px solid var(--ink); border-radius: 10px; font-weight: 700; font-size: 14.5px; line-height: 1.5; }
.table { overflow-x: auto; margin: 0 0 16px; }
table { border-collapse: collapse; width: 100%; min-width: 640px; font-size: 14.5px; line-height: 1.65; background: var(--panel); }
th, td { border: 1px solid var(--rule); padding: 8px 10px; vertical-align: top; text-align: left; }
th { background: var(--topic); color: #1d1f24; font-weight: 700; }
td:first-child { white-space: nowrap; font-weight: 500; }
.pd { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 20px; align-items: start; margin: 20px calc(50% - min(600px, 50vw - 16px)) 8px; }
.pd-fig { padding: 8px; }
.pd-svg { display: block; width: 100%; height: auto; font-family: var(--f-body); }
.pd-ring { stroke: var(--wire); stroke-width: 2.5; cursor: pointer; outline: none; transition: fill .2s, stroke-width .2s; }
.pd-ring.r0 { fill: color-mix(in srgb, var(--wire) 30%, var(--paper)); }
.pd-ring.r1 { fill: color-mix(in srgb, var(--wire) 17%, var(--paper)); }
.pd-ring.r2 { fill: color-mix(in srgb, var(--wire) 7%, var(--paper)); }
.pd-sector { fill: var(--topic); opacity: 0; pointer-events: none; transition: opacity .2s; }
.pd-div { stroke: var(--paper); stroke-width: 5; pointer-events: none; }
.pd-cell { fill: var(--ink); text-anchor: middle; font-weight: 500; pointer-events: none; transition: opacity .2s; }
.pd-cell.p0 { font-weight: 700; }
.pd-axis { cursor: pointer; outline: none; }
.pd-axis rect { fill: var(--wire); transition: fill .2s; }
.pd-axis text { fill: #fff; font-size: 19px; font-weight: 700; text-anchor: middle; pointer-events: none; }
.pd-label rect { fill: var(--panel); stroke: var(--wire); stroke-width: 2; transition: stroke-width .2s; }
.pd-label text { text-anchor: middle; pointer-events: none; }
.pd-ph { fill: var(--wire); font-size: 16px; font-weight: 700; }
.pd-nm { fill: var(--muted); font-weight: 500; }
/* 触れた対象以外を薄くして、どこを見ているかを分かるようにする */
.pd[data-k="phase"] .pd-cell { opacity: .25; }
.pd[data-k="phase"][data-v="0"] .pd-cell.p0, .pd[data-k="phase"][data-v="1"] .pd-cell.p1, .pd[data-k="phase"][data-v="2"] .pd-cell.p2 { opacity: 1; }
.pd[data-k="phase"][data-v="0"] .pd-ring.r0, .pd[data-k="phase"][data-v="1"] .pd-ring.r1, .pd[data-k="phase"][data-v="2"] .pd-ring.r2 { stroke-width: 6; }
.pd[data-k="phase"][data-v="0"] .pd-label:nth-of-type(1) rect, .pd[data-k="phase"][data-v="1"] .pd-label:nth-of-type(2) rect, .pd[data-k="phase"][data-v="2"] .pd-label:nth-of-type(3) rect { stroke-width: 4; }
.pd[data-k="axis"] .pd-cell { opacity: .25; }
.pd[data-k="axis"][data-v="0"] .pd-cell.a0 { opacity: 1; } .pd[data-k="axis"][data-v="0"] .pd-sector[data-i="0"] { opacity: .35; } .pd[data-k="axis"][data-v="0"] .pd-axis[data-v="0"] rect { fill: var(--ink); }
.pd[data-k="axis"][data-v="1"] .pd-cell.a1 { opacity: 1; } .pd[data-k="axis"][data-v="1"] .pd-sector[data-i="1"] { opacity: .35; } .pd[data-k="axis"][data-v="1"] .pd-axis[data-v="1"] rect { fill: var(--ink); }
.pd[data-k="axis"][data-v="2"] .pd-cell.a2 { opacity: 1; } .pd[data-k="axis"][data-v="2"] .pd-sector[data-i="2"] { opacity: .35; } .pd[data-k="axis"][data-v="2"] .pd-axis[data-v="2"] rect { fill: var(--ink); }
.pd[data-k="axis"][data-v="3"] .pd-cell.a3 { opacity: 1; } .pd[data-k="axis"][data-v="3"] .pd-sector[data-i="3"] { opacity: .35; } .pd[data-k="axis"][data-v="3"] .pd-axis[data-v="3"] rect { fill: var(--ink); }
.pd[data-k="axis"][data-v="4"] .pd-cell.a4 { opacity: 1; } .pd[data-k="axis"][data-v="4"] .pd-sector[data-i="4"] { opacity: .35; } .pd[data-k="axis"][data-v="4"] .pd-axis[data-v="4"] rect { fill: var(--ink); }
.pd-label:hover rect, .pd-label:focus-visible rect { stroke-width: 4; }
.pd-ring:focus-visible, .pd-axis:focus-visible rect { stroke: var(--ink); stroke-width: 5; }
.pd-info { position: sticky; top: 16px; display: flex; flex-direction: column; gap: 8px; font-size: 14px; line-height: 1.7; }
.pd-ps { background: var(--panel); border: 1px solid var(--rule); border-radius: 12px; padding: 10px 16px; cursor: pointer; outline: none; transition: border-color .2s, box-shadow .2s; }
.pd-ps h4 { margin: 0; font-family: var(--f-head); font-size: 17px; font-weight: 900; }
.pd-eyebrow { margin: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: var(--wire); font-weight: 700; }
/* 3つのフェーズを見比べられるよう中身は開いておき、札を押したときだけ畳む。height: auto へは遷移できないため grid の行で開閉する */
.pd-pb { display: grid; grid-template-rows: 1fr; transition: grid-template-rows .25s ease; }
.pd-axb, .pd-ps.closed .pd-pb:not(.pd-axb) { grid-template-rows: 0fr; }
.pd-ps h4::after { content: "−"; float: right; font-weight: 500; color: var(--muted); }
.pd-ps.closed h4::after { content: "+"; }
.pd-pb > div { overflow: hidden; }
.pd-catch { margin: 6px 0 4px; font-size: 13.5px; font-weight: 700; }
.pd-desc { margin: 0; padding-left: 1.3em; font-size: 13px; }
.pd-desc li { margin: 2px 0; }
.pd-ax { margin: 4px 0 0; font-size: 13.5px; font-weight: 700; }
.pd[data-k="phase"][data-v="0"] .pd-ps[data-v="0"], .pd[data-k="phase"][data-v="1"] .pd-ps[data-v="1"], .pd[data-k="phase"][data-v="2"] .pd-ps[data-v="2"], .pd-ps:focus-visible { border-color: var(--wire); box-shadow: 0 0 0 2px var(--wire); }
.pd[data-k="axis"] .pd-axb { grid-template-rows: 1fr; }
@media (max-width: 1000px) {
  .pd { grid-template-columns: 1fr; margin-inline: 0; }
  .pd-info { position: static; }
}
@media (prefers-reduced-motion: reduce) { .pd * { transition: none !important; } }
.overview { position: relative; margin: 24px 0 8px; padding-bottom: 4px; }
/* 幹は帯の行と、前のフェーズからフェーズ箱までだけに引く。説明文の後ろを通すと、文字に下地を敷かないと読めないため */
.ov-row, .ov-head { position: relative; }
.ov-row::before, .ov-head::before { content: ""; position: absolute; left: calc(50% - 1.5px); width: 3px; background: var(--ink); }
.ov-row::before { top: 0; bottom: 0; }
/* 最後の行で幹を止めず、下へ伸ばして薄く消す。この先にも続きがあると見せる */
.ov-row:last-child::before { bottom: -64px; background: linear-gradient(var(--ink) calc(100% - 44px), transparent); }
.overview { padding-bottom: 64px; }
.ov-head::before { top: 0; height: 48px; }
.ov-head:first-child::before { display: none; }
/* 箱から最初の帯までは、キャッチの後ろだけ幹を薄くして、前後の隙間で黒へ戻す。濃いままだと文字に下地が要る */
.ov-head { isolation: isolate; }
.ov-about::before { content: ""; position: absolute; left: calc(50% - 1.5px); width: 3px; top: -14px; bottom: -30px; z-index: -1;
  --faint: color-mix(in srgb, var(--ink) 18%, transparent);
  background: linear-gradient(var(--ink), var(--faint) 16px, var(--faint) calc(100% - 32px), var(--ink)); }
.ov-head + .ov-row::before { top: 20px; }
.ov-head:first-child::after { top: 0; }
.ov-about { margin-top: 2px; }
.ov-head { position: relative; display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 48px 0 10px; }
.ov-head:first-child { padding-top: 0; }
.ov-title { display: flex; flex-direction: column; align-items: center; font-family: var(--f-head); font-weight: 900; font-size: 22px; line-height: 1.3;
  padding: 6px 22px 8px; border: 3px solid var(--ink); border-radius: 8px; background: var(--panel); color: var(--ink); text-decoration: none; transition: transform .12s, box-shadow .12s; }
.ov-title small { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 500; color: var(--muted); letter-spacing: .04em; }
.ov-about { position: relative; max-width: 36em; display: flex; flex-direction: column; align-items: center; padding: 2px 10px; }
.ov-about p { margin: 0; font-size: 12.5px; line-height: 1.7; color: var(--muted); }
.ov-about .ov-catch { font-size: 13.5px; font-weight: 700; color: var(--ink); text-align: center; text-wrap: balance; }
.ov-about p + p { margin-top: 4px; }
.ov-row { display: grid; grid-template-columns: 1fr 1fr; padding: 6px 0; }
.ov-l, .ov-r { display: flex; align-items: flex-start; }
.ov-l { justify-content: flex-end; }
.ov-l::after, .ov-r::before { content: ""; flex: 0 0 36px; margin-top: 14px; }
.ov-l::after { border-top: 2px solid var(--ink); }
.ov-r::before { border-top: 1.8px dashed var(--wire); }
.ov-tps { display: flex; flex-wrap: wrap; gap: 6px; min-width: 0; }
.ov-band { font-family: var(--f-head); font-weight: 900; font-size: 14px; line-height: 1.4; padding: 3px 16px; border-radius: 999px; background: var(--ink); color: var(--paper);
  letter-spacing: .04em; text-decoration: none; white-space: nowrap; transition: transform .12s, box-shadow .12s; }
.ov-title:hover, .ov-title:focus-visible { transform: translate(-1px, -1px); box-shadow: 3px 3px 0 var(--ink); }
.ov-band:hover, .ov-band:focus-visible { transform: translate(-1px, -1px); box-shadow: 2px 2px 0 var(--wire); }
.tp { display: inline-block; background: var(--topic); color: #1d1f24; border: 1.5px solid #1d1f24; border-radius: 5px; padding: 3px 9px;
  font-size: 13px; font-weight: 700; line-height: 1.5; text-decoration: none; box-shadow: 2px 2px 0 #1d1f24; transition: transform .12s, box-shadow .12s; }
.tp:hover, .tp:focus-visible { transform: translate(-1px, -1px); box-shadow: 3px 3px 0 #1d1f24; }
a:focus-visible { outline: 2px solid var(--wire); outline-offset: 2px; }
@media (max-width: 720px) {
  .ov-l::after, .ov-r::before { flex-basis: 12px; }
  .ov-band { font-size: 13px; padding: 4px 12px; }
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .tp { border-color: #000; box-shadow: 2px 2px 0 #000; } }
:root[data-theme="dark"] .tp { border-color: #000; box-shadow: 2px 2px 0 #000; }
'''


def build(out):
    md = (ROOT / 'source/landing.md').read_text(encoding='utf-8')
    body = convert(md)
    # 原稿の節の順ではなく、全体マップを最初に見せる順に並べ直す
    parts = re.split(r'(?=<h2>)', body)
    sec = {re.match(r'<h2>(.*?)</h2>', p)[1]: p for p in parts[1:]}
    assert set(sec) == set(ORDER), sorted(sec)
    body = parts[0] + ''.join(sec[k] for k in ORDER)
    title = re.match(r'# (.+)', md)[1]
    page = f'''<!doctype html>
<html lang="ja">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@700;900&family=Noto+Sans+JP:wght@400;500;700&display=swap">
<style>{CSS}</style>
<main>
{body}
</main>
</html>
'''
    (out / 'index.html').write_text(page, encoding='utf-8')
