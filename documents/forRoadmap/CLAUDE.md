# ソフトウェアアーキテクトロードマップ

スキルの自己診断ができるロードマップ。VitePress を通さず、Python で生成した HTML を `public/` から配信する。

公開 URL は <https://future-architect.github.io/arch-guidelines/documents/forRoadmap/>。トップページ、ヘッダーメニュー、サイドバーからはリンクせず、`noindex` も付けて、直リンクだけで見せている。導線を付けるときは `generator/landing.py` と `generator/template.html` の `noindex` も外す。

## 構成

| パス                              | 内容                                                   |
| :-------------------------------- | :----------------------------------------------------- |
| `source/landing.md`               | トップページと、各フェーズのヘルプの原稿               |
| `source/phase1.md` 〜 `phase3.md` | 各フェーズの原稿                                       |
| `generator/build.py`              | 生成の入口。フェーズごとの並び方と絞り込みのタグも持つ |
| `generator/landing.py`            | トップページの生成                                     |
| `generator/template.html`         | フェーズのページの画面                                 |
| `generator/axes.json`             | レーダーチャートの軸。ノードの ID ごとに割り当てる     |
| `generator/phase_design.json`     | フェーズ設計の図の文言                                 |
| `public/documents/forRoadmap/`    | 生成した HTML。手で編集しない                          |

## 直し方

原稿かスクリプトを直したら、次を実行し、生成した HTML も一緒にコミットする。生成漏れは CI が検出する。

```sh
python3 documents/forRoadmap/generator/build.py
```

Python の標準ライブラリだけで動く。

## 原稿の決まり

- `##` がカテゴリ、`###` がスキル、字下げ2つの `-` がノード、字下げ6つの `-` がノードの説明、字下げ6つの `*` が学習用のリンク。字下げの幅で読み分けるので、Prettier の対象から外している
- ノードは行末の `{#p2-042}` の ID で識別し、読者のブラウザに保存した診断もこの ID で引く。改名や移動では ID を変えない。新しいノードにはそのフェーズで最大の番号の次を振り、消した番号は再利用しない
- ノードを足す・消すときは `axes.json` も直す。スキルを足す・消す・改名するときは `build.py` の `layout` も直す。食い違うと生成が止まる
- 画面では、ノードを「項目」と書く
- 載せるのは、そのフェーズで実務に差がつくものに絞る。補足はロードマップに足さず、各ガイドラインに書いてリンクする
