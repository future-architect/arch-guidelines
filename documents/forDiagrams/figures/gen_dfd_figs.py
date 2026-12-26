"""DFD ガイドラインの図をすべて書き出す。

python3 documents/forDiagrams/figures/gen_dfd_figs.py で images/ に SVG を作る。
対になる図は、名前の末尾を _dont / _do（守る規則）、_before / _after（図や設計の改善）にそろえる。
"""
import re

from dfd import IMAGES, LINE, NOTE, Fig

FIGS = []


def fig(name, alt, bad=False):
    f = Fig(name, alt, bad)
    FIGS.append(f)
    return f


# ---- 構成要素 ----
f = fig("element_process", "プロセスの記号。左右に二重線のある四角")
f.process(60, 30, "プロセス", w=112, h=44)

f = fig("element_screen", "画面の記号。パソコンの形")
f.shapes += [f'<rect x="6" y="0" width="60" height="40" fill="#cfe2f3" stroke="{LINE}"/>',
             f'<rect x="13" y="5" width="46" height="30" fill="#ffffff" stroke="{LINE}"/>',
             f'<path d="M10,45 h52 l10,19 h-72 z" fill="#cfe2f3" stroke="{LINE}"/>']
f.text(36, 20, "画面")
f._cover(0, 0, 72, 64)

f = fig("element_store", "テーブルの記号。円柱")
f.store(60, 36, "データストア", w=114, h=70)

f = fig("element_file", "ファイルの記号。書類、角を落とした四角、メモ、記憶媒体の4種類")
f.file(28, 24, "ファイル", w=58, h=46)
for d in ("M66,1 h38 l9,9 v36 h-47 z", "M120,1 h47 v38 l-8,7 h-39 z M159,46 v-7 h8", "M184,1 h42 c-12,8 -12,37 0,45 h-42 c-12,-8 -12,-37 0,-45 z"):
    f.shapes.append(f'<path d="{d}" fill="#cfe2f3" stroke="{LINE}"/>')
f._cover(174, 0, 226, 47)

f = fig("element_flow", "データフローの記号。実線の矢印")
f.arrow([(0, 10), (140, 10)], width=3, head=20)

f = fig("element_same_data", "同じデータのつながりの記号。破線の矢印")
f.arrow([(0, 10), (140, 10)], width=2.5, head=18, dash=True)

f = fig("element_crud", "CRUDラベルの記号。矢印の途中に操作の頭文字CUDを書く")
f.shapes.append(f'<path d="M0,12 H66" stroke="{LINE}" stroke-width="3"/>')
f.text(94, 12, "CUD", size=18)
f.arrow([(122, 12), (176, 12)], width=3, head=18)
f._cover(0, 0, 176, 24)

f = fig("element_lane", "レーンの記号。マスター、業務システム、外部システムを横の点線で区切る")
for y, s in ((22, "マスター"), (90, "業務\nシステム"), (158, "外部\nシステム")):
    f.text(0, y, s, anchor="start")
f.lane(54, 0, 240)
f.lane(126, 0, 240)
m, i = f.store(82, 22, w=44, h=38), f.file(88, 92, w=38, h=36)
p, o = f.process(148, 92, w=40, h=30), f.file(148, 158, w=38, h=36)
f.flow(m, p, into=-7, mid=118)
f.flow(i, p)
f.flow(p, o, "bt")

f = fig("element_entity", "外部エンティティの記号。角の丸い四角")
f.entity(60, 30, w=112, h=52)

f = fig("element_system", "外部システム接続の記号。矢羽根の形で、入力元と出力先を分けて描く")
a = f.system(58, 25, "外部システム\nから", w=116, h=48, size=12)
f.arrow([(116, 25), (205, 25)])
b = f.system(150, 95, "外部システム\nへ", w=116, h=48, size=12)
f.arrow([(0, 95), (92, 95)])

f = fig("element_group", "要素をまとめる記号。ファイル、プロセス、テーブルをそれぞれ破線で囲み、囲み同士を矢印でつなぐ")
g1, g2, g3 = f.group(0, 0, 90, 134), f.group(118, 0, 224, 134), f.group(252, 0, 342, 134)
f.file(45, 38, "単体"), f.file(45, 98, "一括")
f.process(171, 38, "編集\n画面"), f.process(171, 98, "バッチ")
f.store(297, 38, "ヘッダー"), f.store(297, 98, "明細")
f.flow(g1, g2), f.flow(g2, g3)

f = fig("example", "取引先からの受注登録、出荷指示、請求締めを経て請求書を出力するDFD。出荷指示は出荷と在庫に書き込む")
c, p1, d1 = f.entity(34, 26, "取引先"), f.process(130, 26, "受注\n登録"), f.store(222, 26, "受注")
p2, d2, d3 = f.process(314, 26, "出荷\n指示"), f.store(406, 26, "出荷"), f.store(406, 100, "在庫")
p3, o = f.process(498, 26, "請求\n締め"), f.file(590, 26, "請求書")
f.flow(c, p1), f.flow(p1, d1), f.flow(d1, p2), f.flow(p2, d2, out=-6, into=-6), f.flow(p2, d3, out=8)
f.flow(d2, p3), f.flow(p3, o)

# ---- 主要原則 ----
f = fig("connect_dont", "受注登録から在庫引当へプロセス同士を、受注から出荷へデータストア同士を直結している", bad=True)
f.flow(f.process(33, 24, "受注\n登録"), f.process(239, 24, "在庫\n引当"), red=True)
f.flow(f.store(33, 98, "受注"), f.store(239, 98, "出荷"), red=True)

f = fig("connect_do", "プロセスの間には受注テーブルを、データストアの間には出荷指示プロセスを挟んでいる")
a, b, c = f.process(33, 24, "受注\n登録"), f.store(136, 24, "受注"), f.process(239, 24, "在庫\n引当")
f.flow(a, b), f.flow(b, c)
f.nodes = []  # 上下は別々の例なので、受注が2回出ても重複と数えない
a, b, c = f.store(33, 98, "受注"), f.process(136, 98, "出荷\n指示"), f.store(239, 98, "出荷")
f.flow(a, b), f.flow(b, c)

f = fig("duplicate_dont", "同じ受注テーブルを2つ描き、出荷指示と請求締めが別々の受注を参照している", bad=True)
a, b, c = f.process(33, 24, "受注\n登録"), f.store(136, 24, "受注", red=True), f.process(239, 24, "出荷\n指示")
f.flow(a, b), f.flow(b, c)
f.flow(f.store(136, 98, "受注", red=True), f.process(239, 98, "請求\n締め"))

f = fig("duplicate_do", "受注テーブルを1つにまとめ、そこから出荷指示と請求締めへ矢印を伸ばしている")
a, b = f.process(33, 26, "受注\n登録"), f.store(136, 26, "受注")
f.flow(a, b)
f.flow(b, f.process(239, 26, "出荷\n指示"), out=-6, into=-6)
f.flow(b, f.process(239, 100, "請求\n締め"), out=8)

f = fig("push_pull_dont", "pull型だけ、受注取込から受注ファイルへ処理の向きに矢印を描いている", bad=True)
for y, s in ((0, "相手が送ってくるpush型"), (92, "自分で取りに行くpull型")):
    f.text(0, y, s, anchor="start")
    a, b, c = f.file(31, y + 40, "受注\nファイル"), f.process(131, y + 40, "受注\n取込"), f.store(228, y + 40, "受注")
    if y:
        f.flow(b, a, "lr", red=True)
    else:
        f.flow(a, b)
    f.flow(b, c)

f = fig("push_pull_do", "push型でもpull型でも、受注ファイルから受注取込、受注テーブルへとデータの向きに矢印を描いている")
f.text(0, 0, "push型でもpull型でも同じ", anchor="start")
a, b, c = f.file(31, 40, "受注\nファイル"), f.process(131, 40, "受注\n取込"), f.store(228, 40, "受注")
f.flow(a, b), f.flow(b, c)

f = fig("shared_logic_dont", "見積登録と受注登録の間に、共通処理の消費税計算を独立したプロセスとして描いている", bad=True)
a, b, m = f.process(33, 26, "見積\n登録"), f.process(33, 100, "受注\n登録"), f.process(140, 63, "消費税\n計算", w=66, red=True)
c, d = f.store(244, 26, "見積"), f.store(244, 100, "受注")
f.flow(a, m, into=-7), f.flow(b, m, into=7), f.flow(m, c, out=-7), f.flow(m, d, out=7)

f = fig("shared_logic_do", "見積登録から見積へ、受注登録から受注へ直接書き込み、消費税計算は描いていない")
f.flow(f.process(33, 26, "見積\n登録"), f.store(140, 26, "見積"))
f.flow(f.process(33, 100, "受注\n登録"), f.store(140, 100, "受注"))

f = fig("overlap_dont", "店頭登録とWeb登録から受注への矢印が途中で1本に重なっている", bad=True)
a, b, c = f.process(33, 24, "店頭\n登録"), f.process(33, 98, "Web\n登録"), f.store(240, 61, "受注")
f.flow(a, c, red=True, mid=132), f.flow(b, c, red=True, mid=132)

f = fig("overlap_do", "店頭登録とWeb登録から受注へ、それぞれ別の矢印を描いている")
a, b, c = f.process(33, 24, "店頭\n登録"), f.process(33, 98, "Web\n登録"), f.store(240, 61, "受注")
f.flow(a, c, into=-9), f.flow(b, c, into=9)

# ---- DFDの種類と開発フェーズごとの役割 ----
f = fig("phase_relation", "現行DFDから論理DFD、物理DFDへ進む流れと、現行テーブル一覧から概念ERD、論理ERD、物理ERDへ進む流れ。各段階でDFDとERDを突き合わせて整合させる")
for x1, x2, s in ((0, 136, "現行解析"), (140, 560, "設計フェーズ")):
    f.shapes.append(f'<path d="M{x1},0 H{x2 - 14} L{x2},15 L{x2 - 14},30 H{x1} z" fill="#d9d9d9"/>')
    f._cover(x1, 0, x2, 30)
    f.text((x1 + x2) / 2 - 7, 15, s, bold=True)
e = {s: f.entity(x, y, s, w=98, h=36) for x, y, s in (
    (55, 66, "現行DFD"), (225, 66, "論理DFD"), (490, 66, "物理DFD"),
    (55, 190, "現行テーブル\n一覧"), (225, 190, "概念ERD"), (357, 190, "論理ERD"), (490, 190, "物理ERD"))}
for a, b in (("現行DFD", "論理DFD"), ("論理DFD", "物理DFD"), ("現行テーブル\n一覧", "概念ERD"), ("概念ERD", "論理ERD"), ("論理ERD", "物理ERD")):
    f.flow(e[a], e[b])
f.arrow([(270, 84), (342, 172)]), f.arrow([(372, 172), (446, 84)])
for x, tx, s, an in ((55, 60, "データストアと\nテーブル", "start"), (225, 220, "データストアと\nエンティティ", "end"), (490, 495, "CRUD・\n更新頻度と\nインデックス", "start")):
    f.arrow([(x, 84), (x, 172)], dash=True, both=True, color=NOTE)
    f.text(tx, 128, s, size=11, anchor=an, color=NOTE)
f.arrow([(6, 232), (42, 232)]), f.text(48, 232, "作成のインプット", size=11, anchor="start")
f.arrow([(190, 232), (226, 232)], dash=True, both=True, color=NOTE), f.text(232, 232, "突き合わせて整合させる", size=11, anchor="start", color=NOTE)

f = fig("status_physical", "1つの記事データに対して、記事作成が書き込み、レビューと公開がそれぞれ読み書きしている")
a, d, r, p = f.process(33, 26, "記事\n作成"), f.store(140, 26, "記事\nデータ", h=58), f.process(258, 26, "レビュー", w=80), f.process(140, 118, "公開")
f.flow(a, d), f.flow(d, r, out=-8, into=-8), f.flow(r, d, "lr", 8, 8), f.flow(d, p, "bt", -11, -11), f.flow(p, d, "tb", 11, 11)

f = fig("status_logical", "記事作成、レビュー、公開が、レビュー前、レビュー済み、公開済みの3つのデータへ順に書き込む。同じデータであることを破線で示す")
prev = None
for y, s, t in ((29, "記事\n作成", "レビュー前\nデータ"), (113, "レビュー", "レビュー済み\nデータ"), (197, "公開", "公開済み\nデータ")):
    p, d = f.process(40, y, s, w=80), f.store(180, y, t, w=96, h=58)
    f.flow(p, d)
    if prev:
        f.flow(prev, p, "bt")
        f.flow(prev, d, "rr", 8, -8, dash=True)
    prev = d

f = fig("more_logical", "論理DFD。売上登録から売上へ書き込む")
f.flow(f.process(33, 26, "売上\n登録"), f.store(136, 26, "売上"))

f = fig("more_physical", "物理DFD。売上から、直近抽出が直近売上へ、日次集計が日次売上へ書き込む")
a, d = f.process(33, 66, "売上\n登録"), f.store(130, 66, "売上")
p1, p2 = f.process(232, 29, "直近\n抽出"), f.process(232, 103, "日次\n集計")
f.flow(a, d), f.flow(d, p1, out=-8), f.flow(d, p2, out=8)
f.flow(p1, f.store(330, 29, "直近\n売上", h=64)), f.flow(p2, f.store(330, 103, "日次\n売上", h=64))

f = fig("subject_dont", "管理部門と経理部門の人を描き、部門ごとに流れが分かれている", bad=True)
u1, u2 = f.person(26, 48, "管理部門"), f.person(26, 188, "経理部門")
p1, p2, p3 = f.process(126, 24, "全体計画\n作成指示", w=84), f.process(126, 86, "個別計画\n作成指示", w=84), f.process(126, 188, "進捗登録", w=84)
f.arrow([(39, 40), (84, 24)]), f.arrow([(39, 56), (84, 86)]), f.flow(u2, p3)
f.flow(p1, f.file(238, 24, "全体\n計画")), f.flow(p2, f.file(238, 86, "個別\n計画")), f.flow(p3, f.file(238, 188, "進捗\n情報"))
f.flow(f.file(31, 138, "個別\n計画"), p3, "rt")

f = fig("subject_do", "全体計画作成指示、個別計画作成指示、進捗登録がデータでつながり、1つの流れになっている")
prev = None
for y, s, t in ((24, "全体計画\n作成指示", "全体\n計画"), (102, "個別計画\n作成指示", "個別\n計画"), (180, "進捗登録", "進捗\n情報")):
    p, d = f.process(42, y, s, w=84), f.file(166, y, t)
    f.flow(p, d)
    if prev:
        f.flow(prev, p, "bt")
    prev = d

f = fig("control_dont", "入金取込の後に「正常？」の条件分岐を描き、正常なら帳票、異常ならエラーへ分けている", bad=True)
p, q = f.process(33, 61, "入金\n取込"), f.decision(130, 61, "正常？", red=True)
a, b = f.file(244, 24, "帳票"), f.store(244, 98, "エラー")
f.flow(p, q), f.flow(q, a), f.flow(q, b)
f.text(188, 14, "正常"), f.text(188, 110, "異常")

f = fig("control_do", "入金取込から帳票とエラーの両方へ矢印を描いている")
p = f.process(33, 61, "入金\n取込")
f.flow(p, f.file(240, 24, "帳票"), out=-8), f.flow(p, f.store(240, 98, "エラー"), out=8)

f = fig("time_dont", "月次と日次で枠を分け、同じ計画テーブルをそれぞれの枠に描いている", bad=True)
f.group(0, 0, 276, 78, red=True), f.group(0, 86, 276, 164, red=True)
f.text(28, 39, "月次"), f.text(28, 125, "日次")
f.flow(f.process(94, 39, "計画\n作成"), f.store(218, 39, "計画"))
f.flow(f.store(94, 125, "計画"), f.process(218, 125, "製造\n指示"))

f = fig("time_do", "計画作成、計画、製造指示を1つの流れにつないでいる")
a, b, c = f.process(33, 26, "計画\n作成"), f.store(136, 26, "計画"), f.process(239, 26, "製造\n指示")
f.flow(a, b), f.flow(b, c)

f = fig("quantity_dont", "書類を3枚重ねて複数件であることを表している", bad=True)
for x, y in ((62, 28), (54, 34), (46, 40)):
    f.file(x, y, w=84, h=54, fill="#d9d9d9")

f = fig("quantity_do", "書類を1枚だけ描いている")
f.file(46, 30, w=84, h=54)

# ---- DFDのリファクタリング ----
f = fig("left_to_right_before", "受注から出荷指示へ下に進み、出荷へ左向きに戻っている")
a, b, c, d = f.process(33, 26, "受注\n登録"), f.store(130, 26, "受注"), f.process(130, 110, "出荷\n指示"), f.store(33, 110, "出荷")
f.flow(a, b), f.flow(b, c, "bt", red=True), f.flow(c, d, "lr", red=True)

f = fig("left_to_right_after", "受注登録、受注、出荷指示、出荷を左から右へ一直線に並べている")
a, b, c, d = f.process(33, 26, "受注\n登録"), f.store(123, 26, "受注"), f.process(213, 26, "出荷\n指示"), f.store(303, 26, "出荷")
f.flow(a, b), f.flow(b, c), f.flow(c, d)

f = fig("store_unit_before", "顧客登録と請求書発行の間に、氏名、住所、電話を別々のデータストアとして描いている")
a, z = f.process(33, 86, "顧客\n登録"), f.process(246, 86, "請求書\n発行", w=70)
for y, s, o in ((26, "氏名", -13), (86, "住所", 0), (146, "電話", 13)):
    d = f.store(138, y, s, red=True)
    f.flow(a, d, out=o), f.flow(d, z, into=o)

f = fig("store_unit_after", "顧客登録と請求書発行の間に、顧客情報を1つだけ描いている")
a, b, c = f.process(33, 26, "顧客\n登録"), f.store(138, 26, "顧客情報", w=72), f.process(246, 26, "請求書\n発行", w=70)
f.flow(a, b), f.flow(b, c)

f = fig("arrow_end_before", "受注登録から受注へ下向きに、受注から出荷指示へ左向きに矢印が伸びている")
a, b, c = f.process(136, 24, "受注\n登録"), f.store(136, 106, "受注"), f.process(33, 106, "出荷\n指示")
f.flow(a, b, "bt", red=True), f.flow(b, c, "lr", red=True)

f = fig("arrow_end_after", "すべての矢印が要素の右側から出て、次の要素の左側に入っている")
a, b, c = f.process(33, 26, "受注\n登録"), f.store(136, 26, "受注"), f.process(239, 26, "出荷\n指示")
f.flow(a, b), f.flow(b, c)

f = fig("align_process_before", "受注の上、右、左下に、受注変更、受注取消、受注登録がばらばらに並んでいる")
d = f.store(136, 98, "受注")
f.flow(f.process(136, 24, "受注\n変更"), d, "bt"), f.flow(f.process(239, 98, "受注\n取消"), d, "lr"), f.flow(f.process(33, 136, "受注\n登録"), d, into=8)

f = fig("align_process_after", "受注登録、受注変更、受注取消を縦に並べ、右側の受注へ矢印を伸ばしている")
d = f.store(239, 84, "受注")
for y, s, o in ((24, "登録", -11), (84, "変更", 0), (144, "取消", 11)):
    f.flow(f.process(33, y, "受注\n" + s), d, into=o)

f = fig("align_store_before", "売上分析の左、上、右に、売上明細、日次売上、月次売上がばらばらに並んでいる")
p = f.process(140, 100, "売上\n分析")
f.flow(f.store(140, 26, "日次売上", w=72), p, "bt"), f.flow(f.store(36, 100, "売上明細", w=72), p), f.flow(f.store(244, 100, "月次売上", w=72), p, "lr")

f = fig("align_store_after", "月次売上、日次売上、売上明細を粒度の大きい順に縦に並べ、売上分析へ矢印を伸ばしている")
p = f.process(244, 86, "売上\n分析")
for y, s, o in ((26, "月次売上", -13), (86, "日次売上", 0), (146, "売上明細", 13)):
    f.flow(f.store(36, y, s, w=72), p, into=o)

f = fig("align_parent_before", "受注登録の書き込み先の受注明細と受注が、斜めにずれて並んでいる")
p = f.process(33, 62, "受注\n登録")
f.flow(p, f.store(148, 26, "受注明細", w=72), out=-8), f.flow(p, f.store(238, 100, "受注"), out=8)

f = fig("align_parent_after", "親の受注を上、子の受注明細を下にして縦にそろえている")
p = f.process(33, 58, "受注\n登録")
f.flow(p, f.store(238, 26, "受注", w=72), out=-7), f.flow(p, f.store(238, 88, "受注明細", w=72), out=7)

f = fig("omit_master_before", "受注登録が商品マスターと顧客マスターを参照し、受注へ書き込んでいる")
p = f.process(166, 57, "受注\n登録")
f.flow(f.store(46, 26, "商品マスター", w=92), p, into=-8), f.flow(f.store(46, 88, "顧客マスター", w=92), p, into=8), f.flow(p, f.store(262, 57, "受注"))

f = fig("omit_master_after", "マスターを省略し、受注登録から受注への流れだけを描いている")
f.flow(f.process(33, 26, "受注\n登録"), f.store(140, 26, "受注"))

f = fig("omit_format_before", "個別Excelをとりまとめて集約Excelにし、取り込んで申請に書き込んでいる")
n = [f.file(31, 26, "個別\nExcel"), f.process(118, 26, "とり\nまとめ"), f.file(205, 26, "集約\nExcel"), f.process(292, 26, "取込"), f.store(379, 26, "申請")]
for a, b in zip(n, n[1:]):
    f.flow(a, b)

f = fig("omit_format_after", "申請入力から申請へ直接書き込んでいる")
f.flow(f.process(33, 26, "申請\n入力"), f.store(136, 26, "申請"))

f = fig("trigger_label", "受信起動、1時間ごと、エラー発生時、毎回実行、午前5時実行、日次メニュー、週次メニューを矢印のラベルに書いたDFD")
a, p, d = f.file(38, 24, "受信ファイル", w=82), f.process(210, 24, "受信電文\n解析", w=84), f.store(360, 58, "エラー\nテーブル", w=74, h=58)
f.flow(a, p), f.flow(p, d, out=8)
f.text(123, 12, "受信起動", size=11), f.text(290, 20, "エラー発生時", size=11)
a, p = f.file(38, 146, "売上統計\nファイル", w=82), f.process(210, 146, "売上集計", w=84)
d1, d2, s = f.store(360, 146, "日次売上", w=74), f.store(360, 220, "週次売上", w=74), f.process(502, 183, "売上閲覧\n画面", w=84)
f.flow(a, p), f.flow(p, d1), f.flow(p, d2, out=12), f.flow(d1, s, into=-9), f.flow(d2, s, into=9)
f.text(123, 134, "1時間ごと", size=11), f.text(288, 134, "毎回実行", size=11), f.text(278, 234, "午前5時実行", size=11)
f.text(440, 134, "日次メニュー", size=11), f.text(440, 234, "週次メニュー", size=11)

f = fig("lane_external", "会計システムと販売システムをレーンで分け、販売システムの受注から会計システムの未請求詳細へ矢印を伸ばしている")
f.lane(0, 0, 320), f.lane(88, 0, 320)
f.text(0, 11, "会計システム", anchor="start"), f.text(0, 99, "販売システム", anchor="start")
d, m = f.store(166, 44, "未請求\n詳細", w=70, h=58), f.process(276, 44, "月締処理", w=82)
p, t = f.process(46, 138, "受注", w=78), f.store(186, 138, "受注トラン", w=78)
f.flow(p, d, out=-8, mid=108), f.flow(p, t, out=8, into=8), f.flow(d, m)

f = fig("entity_external", "販売システムの受注から、受注トランと外部エンティティの会計システムへ矢印を伸ばしている")
p = f.process(39, 30, "受注", w=78)
f.flow(p, f.store(180, 30, "受注トラン", w=78), out=-6, into=-6), f.flow(p, f.entity(180, 104, "会計システム", w=92), out=8)

# ---- DFDを使ったシステム設計の改善 ----
f = fig("data_nature", "受注ファイルが受注取込で分割とクレンジングを受けて受注明細になり、出荷の予実管理で売上明細に、売上集計のサマリー化で日別売上になる")
n = [f.file(36, 60, "受注\nファイル"), f.process(136, 60, "受注\n取込"), f.store(236, 60, "受注明細"), f.process(336, 60, "出荷"),
     f.store(436, 60, "売上明細"), f.process(536, 60, "売上\n集計"), f.store(636, 60, "日別売上")]
for a, b in zip(n, n[1:]):
    f.flow(a, b)
for x, y, s in ((136, 16, "分割\nデータクレンジング"), (336, 23, "予実管理"), (536, 23, "サマリー化"),
                (36, 112, "帳票単位\n取引先ごとの\n商品コード"), (236, 112, "明細単位\n共通商品コード\n計画"),
                (436, 112, "明細単位\n共通商品コード\n実績"), (636, 105, "日別の集計\n実績")):
    f.text(x, y, s, size=11)

f = fig("split_process_before", "月次締めが売上、仕入、在庫を参照し、月次売上、月次仕入、月次在庫へ書き込むため、6本の矢印が集まっている")
p = f.process(138, 86, "月次\n締め", red=True)
for y, s, o in ((26, "売上", -13), (86, "仕入", 0), (146, "在庫", 13)):
    f.flow(f.store(31, y, s), p, into=o), f.flow(p, f.store(246, y, "月次" + s, w=72), out=o)

f = fig("split_process_after", "売上締め、仕入締め、在庫締めに分け、それぞれが1つを参照して1つに書き込んでいる")
for y, s in ((26, "売上"), (86, "仕入"), (146, "在庫")):
    p = f.process(138, y, s + "\n締め")
    f.flow(f.store(31, y, s), p), f.flow(p, f.store(246, y, "月次" + s, w=72))

f = fig("split_store_before", "予算作成、実績計上、予実分析が1つの予実テーブルを読み書きしている")
d = f.store(138, 62, "予実", h=98, red=True)
f.flow(f.process(33, 62, "予算\n作成"), d)
p = f.process(240, 24, "実績\n計上")
f.flow(d, p, out=-45, into=-7), f.flow(p, d, "lr", 7, -31, red=True), f.flow(d, f.process(240, 100, "予実\n分析"), out=38)

f = fig("split_store_after", "予算作成が予算へ、実績計上が実績へ書き込み、予実分析が両方を参照している")
p = f.process(240, 63, "予実\n分析")
a, b = f.store(136, 26, "予算"), f.store(136, 100, "実績")
f.flow(f.process(33, 26, "予算\n作成"), a), f.flow(f.process(33, 100, "実績\n計上"), b), f.flow(a, p, into=-8), f.flow(b, p, into=8)

f = fig("common_before", "顧客からのFAX、メール、電話を、経路ごとの情報記録プロセスと情報テーブルで扱い、最後にサポート対応へつないでいる")
c, z = f.entity(30, 104, "顧客", w=58, h=196), f.process(588, 104, "サポート\n対応", w=84)
for y, s, o in ((32, "FAX", -13), (104, "メール", 0), (176, "電話", 13)):
    a, p, d = f.file(140, y, s), f.process(286, y, s + "サポート\n情報記録", w=130), f.store(436, y, s + "\nサポート\n情報", w=76, h=68)
    f.arrow([(59, y), (109, y)])
    f.flow(a, p), f.flow(p, d), f.flow(d, z, into=o)

f = fig("common_after", "顧客からのFAX、メール、電話を、1つのサポート情報記録プロセスにまとめ、サポート情報、サポート対応へ一直線につないでいる")
c, p = f.entity(30, 92, "顧客", w=58, h=172), f.process(296, 92, "サポート\n情報記録", w=110)
for y, s, o in ((26, "FAX", -13), (92, "メール", 0), (158, "電話", 13)):
    a = f.file(140, y, s)
    f.arrow([(59, y), (109, y)])
    f.flow(a, p, into=o)
d = f.store(436, 92, "サポート\n情報", w=76, h=60)
f.flow(p, d), f.flow(d, f.process(568, 92, "サポート\n対応", w=84))

f = fig("intermediate_before", "受注をCSV出力で受注CSVに書き出し、CSV取込で出荷に取り込んでいる")
n = [f.store(31, 26, "受注"), f.process(118, 26, "CSV\n出力"), f.file(205, 26, "受注\nCSV"), f.process(292, 26, "CSV\n取込"), f.store(379, 26, "出荷")]
for a, b in zip(n, n[1:]):
    f.flow(a, b)

f = fig("intermediate_after", "出荷登録が受注を参照し、出荷へ直接書き込んでいる")
a, b, c = f.store(31, 26, "受注"), f.process(122, 26, "出荷\n登録"), f.store(213, 26, "出荷")
f.flow(a, b), f.flow(b, c)

f = fig("loop_before", "申請入力、仮申請、内容確認、申請と進み、内容確認からエラーを経て申請入力へ戻っている")
a, b, c, d = f.process(33, 26, "申請\n入力"), f.store(122, 26, "仮申請"), f.process(211, 26, "内容\n確認"), f.store(300, 26, "申請")
e = f.store(122, 108, "エラー", red=True)
f.flow(a, b), f.flow(b, c), f.flow(c, d), f.flow(c, e, "br", red=True), f.flow(e, a, "lb", red=True)

f = fig("loop_after", "申請入力時に検証し、申請へ直接書き込んでいる")
f.flow(f.process(52, 26, "申請入力\n入力時検証", w=104), f.store(178, 26, "申請"))

f = fig("star_after", "年末調整編集ワークを中心に、扶養情報編集と保険情報編集がそれぞれ読み書きし、提出から人事システムへつないでいる")
a, p, d = f.file(38, 118, "年末調整\n社員情報", w=74), f.process(158, 118, "情報取込\n編集準備", w=84), f.store(290, 118, "年末調整\n編集ワーク", w=84, h=58)
u, l, s = f.process(290, 24, "扶養情報\n編集", w=84), f.process(290, 212, "保険情報\n編集", w=84), f.process(414, 118, "提出")
f.flow(a, p), f.flow(p, d), f.flow(d, s), f.flow(s, f.system(530, 118, "人事\nシステムへ"))
f.flow(d, u, "tb", -20, -20), f.flow(u, d, "bt", 20, 20), f.flow(d, l, "bt", -20, -20), f.flow(l, d, "tb", 20, 20)

f = fig("star_before", "扶養情報編集、保険情報編集、提出を順に並べ、途中で戻る矢印と飛ばす矢印を描いている")
n = [f.file(38, 44, "年末調整\n社員情報", w=74), f.process(139, 44, "扶養情報\n編集", w=80), f.file(240, 44, "扶養\n入力済み", w=70), f.process(341, 44, "保険情報\n編集", w=80),
     f.file(442, 44, "保険情報\n入力済み", w=70), f.process(538, 44, "提出"), f.system(646, 44, "人事\nシステムへ")]
for a, b in zip(n, n[1:]):
    f.flow(a, b)
f.flow(n[4], n[1], "tt"), f.flow(n[0], n[3], "bb")

f = fig("availability_before", "利用者の操作で帳票作成が帳票を出力している")
a, b, c = f.entity(34, 26, "利用者"), f.process(128, 26, "帳票\n作成"), f.file(220, 26, "帳票")
f.flow(a, b), f.flow(b, c)

f = fig("availability_after", "依頼受付が依頼キューに書き込み、帳票作成がキューを読んで帳票を出力している")
n = [f.entity(34, 26, "利用者"), f.process(122, 26, "依頼\n受付"), f.queue(219, 26, "依頼\nキュー"), f.process(316, 26, "帳票\n作成"), f.file(401, 26, "帳票")]
for a, b in zip(n, n[1:]):
    f.flow(a, b)


if __name__ == "__main__":
    names = [f.name for f in FIGS]
    assert len(names) == len(set(names)), "図の名前が重複している"
    for f in FIGS:
        f.save()
    text = "".join(p.read_text(encoding="utf-8") for p in IMAGES.parent.glob("*.md") if p.name != "CLAUDE.md")
    used = set(re.findall(r"images/(\w+)\.svg", text))
    if used != set(names):
        print("本文と図が一致しない:", {"本文に無い": set(names) - used, "図が無い": used - set(names)})
    print(f"{len(FIGS)} 枚を {IMAGES} に書き出した")
