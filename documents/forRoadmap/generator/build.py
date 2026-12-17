"""source/ の Markdown から、画面の部品が読む components/data/*.json を生成する。"""
import json, re, pathlib
here = pathlib.Path(__file__).resolve().parent
OUT = here.parent / 'components/data'

PHASES = {
    'phase1': dict(
        src='phase1.md', phase='Phase 1', goal='自律的なエンジニア', key='arch-roadmap-p1',
        end='Phase 2 ソフトウェアアーキテクトへ', next='phase2.html',
        lede='AI と協働して担当領域を自走で完遂し、顧客と小さなチームから信頼される。',
        layout=[
            [['マインドセット', 'セルフマネジメント'], ['仕様の読み解き', 'チームでの協働']],
            [['言語とフレームワーク'], ['機能設計'], ['RDB', 'バックエンド'], ['画面']],
            [['テスト', 'トラブルシューティング']],
            [['開発環境', '実行環境'], ['AIとの協働']],
            [['顧客とのやり取り', 'メンバーマネジメント']],
        ],
        cols={'画面': 3, 'チームでの協働': 1, 'メンバーマネジメント': 1},
        notes=[
            '',
            '',
            '',
            '',
            '',
        ]),
    'phase2': dict(
        src='phase2.md', phase='Phase 2', goal='ソフトウェアアーキテクト', key='arch-roadmap-p2',
        end='Phase 3 シニアソフトウェアアーキテクトへ', next='phase3.html', prev='phase1.html', prev_label='Phase 1 自律的なエンジニア',
        lede='チームを技術力で牽引し、サブシステムの成功に責任を持つ。',
        layout=[
            [['マインドセット'], ['設計原則', 'アプリケーションアーキテクチャ']],
            [['Web API', 'システムI/F'], ['バッチ', '非同期'], ['データモデル', 'DB'], ['UI/UX', 'フロントエンド'], ['業務AI機能']],
            [['認証認可', 'セキュリティ']],
            [['テスト'], ['インフラ', 'IaC'], ['開発基盤'], ['AI駆動開発', '運用']],
            [['チームマネジメント', '育成']],
        ],
        notes=[
            '',
            '',
            '',
            '',
            '成果の単位を個人からチームへ広げる',
        ]),
    'phase3': dict(
        src='phase3.md', phase='Phase 3', goal='シニアソフトウェアアーキテクト', key='arch-roadmap-p3',
        prev='phase2.html', prev_label='Phase 2 ソフトウェアアーキテクト', end='到達点: ビジネス責任を負い、テクノロジーで組織を牽引するシニアソフトウェアアーキテクト',
        lede='ビジネスに踏み込み、技術的判断に責任を持ち、プロジェクト全体を成功に導き、組織を牽引する。',
        layout=[
            [['マインドセット', 'アーキテクチャ判断']],
            [['業務ドメイン', 'グランドデザイン'], ['機能要件', '非機能要件']],
            [['アーキテクチャ統制', 'セキュリティ設計'], ['データマネジメント', 'AIアーキテクチャ'], ['移行と運用']],
            [['プロジェクト計画', 'プロジェクト推進'], ['組織スケール', 'ソフトスキル'], ['技術ブランディング']],
            [['提案', '契約']],
        ],
        cols={"マインドセット": 2},
        notes=[
            '',
            '',
            'システム全体の規模で扱う',
            '',
            '',
        ]),
}

# 自己診断のレーダーは、フェーズ設計の図と同じ5軸で描く。軸はノードごとに axes.json で決める
AXES = ["責任の範囲", "人と組織", "顧客とビジネス", "技術の判断", "扱う不確実性"]
# 軸ごとの到達点。フェーズ設計の図のセルと同じ文言で、レーダーの軸名の下に出す
AXIS_GOAL = {
 "phase1": {
  "技術の判断": "決まった方式で作り確かめる",
  "責任の範囲": "担当機能を自走で完遂する",
  "人と組織": "小さなチームで協働する",
  "顧客とビジネス": "担当者から信頼を得る",
  "扱う不確実性": "仕様の不明点を潰して作る"
 },
 "phase2": {
  "技術の判断": "サブシステムの方式を決める",
  "責任の範囲": "サブシステムの成功に責任を持つ",
  "人と組織": "チームを牽引し育てる",
  "顧客とビジネス": "顧客と合意し調整する",
  "扱う不確実性": "要件を構造に落とす"
 },
 "phase3": {
  "技術の判断": "全体の構造を決め統制する",
  "責任の範囲": "プロジェクト全体を成功に導く",
  "人と組織": "複数チームと組織を動かす",
  "顧客とビジネス": "提案・見積・契約を担う",
  "扱う不確実性": "解く問題を定義する"
 }
}
AXIS = json.loads((here / 'axes.json').read_text(encoding='utf-8'))
# ロードマップの構成とは別に、性能とセキュリティのように横断の観点で絞り込むためのタグ。キーはトピック名か「トピック/ノード」
# どちらも広めに拾い、主題でなくても説明文に次の話があれば入れる
# 性能: 応答時間、処理時間、データ量、負荷、並列、タイムアウト
# セキュリティ: 権限、認証、機密データ、分離、監査、脆弱性、通信経路
TAGS = {
 'phase1': {
  '性能': ['RDB/インデックス', 'RDB/実行計画', 'RDB/パーティショニング', 'バックエンド/バッチ処理', 'トラブルシューティング/原因調査', '言語とフレームワーク/同時実行の安全', '機能設計/既存データへの影響', 'バックエンド/データアクセス方式', 'バックエンド/外部との受け渡し', '実行環境/ステートレス', '実行環境/リリース'],
  'セキュリティ': ['言語とフレームワーク/Webフレームワーク', '言語とフレームワーク/SDKと認証情報', 'バックエンド/バリデーション', 'バックエンド/セキュアコーディング', 'バックエンド/シークレット管理', 'バックエンド/ログ', '画面/通信の確かめ', 'トラブルシューティング/利用ライブラリの調査', '開発環境/プロキシ越しの開発', '実行環境/通信と権限', '実行環境/リリース', 'AIとの協働/任せ方', 'AIとの協働/実行時の権限', 'AIとの協働/外部との接続'],
 },
 'phase2': {
  '性能': ['バッチ/性能設計', 'DB/クエリチューニング', 'フロントエンド/表示性能', 'テスト/非機能テスト', 'マインドセット/非機能への責任', '設計原則/予測可能性', 'アプリケーションアーキテクチャ/非機能の割り付け', 'Web API/リソース設計', 'システムI/F/ファイル定義', 'システムI/F/全件 vs 差分', 'バッチ/オンライン vs バッチ', 'バッチ/ジョブネット設計', '非同期/同期 vs 非同期', '非同期/順序保証', 'DB/保存期間と改廃', 'DB/データ移行', 'UI/UX/一括入出力', 'フロントエンド/レンダリング方式', '業務AI機能/費用と障害', 'インフラ/実行基盤選定', 'インフラ/ネットワーク', 'インフラ/可用性', '運用/監視'],
  'セキュリティ': ['マインドセット/非機能への責任', '設計原則/堅牢性', 'Web API/ファイルアップロード', 'システムI/F/連携方式', 'データモデル/履歴と変更追跡', 'フロントエンド/状態の置き場所', '業務AI機能/スコープ設計', '業務AI機能/入力コンテキスト設計', '業務AI機能/ツールと権限', '認証認可', 'セキュリティ', 'テスト/システムテスト', 'テスト/証跡管理', 'インフラ/環境定義', 'インフラ/実行基盤選定', 'インフラ/ネットワーク', 'インフラ/本番アクセス経路', 'IaC/環境間の差分', 'IaC/実行統制', '開発基盤/リポジトリ設計', '開発基盤/パイプライン設計', '開発基盤/バージョンアップポリシー', '開発基盤/リリース判定', 'AI駆動開発/エージェントの権限', 'AI駆動開発/フィードバックループ', '運用/ログ', '運用/インシデント管理'],
 },
 'phase3': {
  '性能': ['非機能要件/性能', 'アーキテクチャ判断/難所の見極め', 'アーキテクチャ判断/アーキテクチャ特性', '機能要件/ユースケース検証', '非機能要件/制約の洗い出し', 'データマネジメント/データ層設計', '移行と運用/移行方式', 'プロジェクト計画/品質計画'],
  'セキュリティ': ['アーキテクチャ判断/サービス粒度', '業務ドメイン/規制と制度', '非機能要件/制約の洗い出し', '非機能要件/セキュリティ', 'セキュリティ設計', 'データマネジメント/公開範囲と権限', 'AIアーキテクチャ/共通基盤', 'AIアーキテクチャ/機密データの処理場所', 'AIアーキテクチャ/適用範囲の段階づけ', 'AIアーキテクチャ/ガバナンス', '移行と運用/現行仕様', '移行と運用/システム移行', '移行と運用/業務移行', 'プロジェクト計画/品質計画', 'プロジェクト計画/PJ規範', 'プロジェクト推進/ロジスティクス'],
 },
}

def parse(path):
    bands, persona = [], None
    for l in path.read_text(encoding='utf-8').split('\n'):
        if l.startswith('## '): bands.append({'name': l[3:].strip(), 'topics': []})
        elif l.startswith('### '):
            if not bands: persona = {'name': l[4:].strip(), 'desc': []}; continue
            bands[-1]['topics'].append({'name': l[4:].strip(), 'nodes': []})
        elif re.match(r'  - ', l):
            if not bands: persona['desc'].append(l[4:].strip()); continue
            m = re.fullmatch(r'(.+?) \{#(p\d-\d{3})\}', l[4:].strip())
            assert m, ('ノードに {#pN-NNN} の ID が無い', l)
            bands[-1]['topics'][-1]['nodes'].append({'id': m[2], 'name': m[1], 'desc': [], 'links': []})
        elif re.match(r'      - ', l): bands[-1]['topics'][-1]['nodes'][-1]['desc'].append(l[8:].strip())
        elif (m := re.match(r'      \* \[(.+?)\]\((https?://\S+)\)\s*$', l)):
            bands[-1]['topics'][-1]['nodes'][-1]['links'].append({'title': m[1], 'url': m[2]})
    return bands, persona

from landing import build as build_landing, help_html
HELP = help_html((here.parent / 'source/landing.md').read_text(encoding='utf-8'))


def write(name, page):
    (OUT / f'{name}.json').write_text(json.dumps(page, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


OUT.mkdir(parents=True, exist_ok=True)
write('top', build_landing())
for name, c in PHASES.items():
    bands, persona = parse(here.parent / 'source' / c['src'])
    names = {t['name'] for b in bands for t in b['topics']}
    laid = {n for rows in c['layout'] for r in rows for n in r}
    assert names == laid, (name, names ^ laid)
    lede = c['lede']
    conf = {k: c[k] for k in ('phase', 'cols', 'key', 'end', 'next', 'prev', 'prev_label', 'layout', 'notes') if k in c}
    conf['axes'] = AXES
    conf['axisNode'] = AXIS[name]
    conf['axisGoal'] = AXIS_GOAL[name]
    tags = {}
    for tag, keys in TAGS.get(name, {}).items():
        ids = []
        for k in keys:
            # 「システムI/F」のように名前にも / があるので、分割せずに照合する
            hit = [nd['id'] for bd in bands for tp in bd['topics'] for nd in tp['nodes']
                   if k in (tp['name'], f"{tp['name']}/{nd['name']}")]
            assert hit, (name, tag, k)
            ids += hit
        tags[tag] = ids
    conf['tags'] = tags
    ids = [nd['id'] for bd in bands for tp in bd['topics'] for nd in tp['nodes']]
    assert len(ids) == len(set(ids)), (name, 'ID の重複', [i for i in ids if ids.count(i) > 1])
    assert set(ids) == set(AXIS[name]), (name, 'axes.json とノードが食い違う', set(ids) ^ set(AXIS[name]))
    assert set(AXIS[name].values()) <= set(AXES), (name, set(AXIS[name].values()) - set(AXES))
    write(name, {'goal': c['goal'], 'phase': c['phase'], 'lede': lede, 'help': HELP, 'bands': bands, 'conf': conf})
    print(name, len(bands), sum(len(b['topics']) for b in bands), sum(len(t['nodes']) for b in bands for t in b['topics']))
