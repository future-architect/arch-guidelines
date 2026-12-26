# arch-guidelines

VitePress で公開する設計ガイドライン集。コンテンツは日本語の Markdown で、文体は「である」調。

## 構成

- `documents/forXxx/` — ガイドライン1本につき1ディレクトリ。扉ページ `index.md`（`layout: home`）と本体 `xxx_guidelines.md` からなる。分量が多いものは章単位で分割する（例: `forNFR/` は overview / knowledge / appendix）
- `index.md` — サイトのトップページ
- `.vitepress/config.mjs` — nav（ヘッダーメニュー）と `links`（サイドバー）の定義
- `docs/` — ビルド成果物。gitignore 済みなのでコミットしない

## 導線は2箇所に登録する

ページを追加したら、次の2箇所を漏れなく更新する。既存の兄弟ドキュメントのディレクトリ名（例: `forPerformanceTest`）で横断 grep すると、登録箇所の全体が確認できる。

1. `.vitepress/config.mjs` の `themeConfig.nav` — ヘッダーメニュー。アプリケーション / DB / インフラ / アーキテクチャ設計プロセス / 開発生産性 / コミュニケーション のいずれかに入れる。トップページのボタンは `HomeGuideGroups.vue` がこの並びから作るので、`index.md` には書かない。グループの `theme: "brand"` はボタンの色で、設計ドメイン別のグループにだけ付ける
2. `.vitepress/config.mjs` の `links` — サイドバー。キーは `/documents/forXxx/`

リンク先は、本体が1ファイルなら本体（`xxx_guidelines.html`）、複数部構成なら扉ページ（`/documents/forXxx/`）を指す。扉ページを指すことで読者が第一部・第二部を選べる。並び順は読者がたどる時系列に合わせる（アーキテクチャ原則 → 非機能要件 → 性能テスト）。

## 公開記事へのリンク

ガイドラインの公開記事は、そのガイドラインの `documents/forXxx/index.md` に `## Articles` を設け、謝辞と `<div class="next-page-nav">` の間に置く。

```markdown
## Articles

- 2026.08.19 [テクニカルライティングガイドラインを公開しました](https://future-architect.github.io/articles/20260819a/)
```

ルート `index.md` の `## Articles` は、公開スケジュールや年次振り返りなど横断的な記事のみを載せる。個別ガイドラインの公開記事はここに追加しない。

## 図

本サイトの図は mermaid で書く。ただし DFD ガイドラインの図は、記法そのものを示すため Python で SVG を書き出す（`documents/forDiagrams/CLAUDE.md`）。`documents/forMarkdown/markdown_design_document.md` の PlantUML ブロックは、設計書の書き方として読者に示すサンプルなので mermaid に書き換えない。

図はビルド時に SVG へ展開する（#406）。図を追加・編集したら `npm run mermaid` を実行し、生成された `.vitepress/mermaid/<sha256>.svg` をコミットする（Docker 必須。kroki を `docker compose` で自動起動する）。SVG の無い図は従来どおり vitepress-plugin-mermaid がブラウザで描くので表示は壊れないが、そのページだけ mermaid.js を読むことになる。ビルド時の警告 `mermaid: ... に SVG キャッシュ未生成の図があります` が出たら生成漏れである。

## 表

縦のセル結合は、原稿では空欄か `〃` で書く。左端から続く空欄と `〃` のセルを、ビルド時に上のセルと結合する（`.vitepress/lib/markdown-it-plugin-table-rowspan.mjs`）。HTML の `rowspan` では書かない。

- 左端の空欄は「上と同じ」の意味になる。「該当なし」は空欄にせず `-` と書く
- 途中の列の空欄は、左隣に文字があれば結合されず、空欄のまま表示される。連番の列の右にある分類など、途中の列を結合するときは `〃` と書く
- 左に分類の列があるときは、分類をまたいで `〃` を続けない

適用するガイドラインは `.vitepress/config.mjs` の `dirs` に並べる。増やすときは、つながった範囲が原稿の意味と合っているかを画面で確かめる。

## はてなブックマーク数

共有ボタンの下に出す件数は `.vitepress/hatebu_count_cache.json` が持つ（#425）。日次ワークフロー `hatebu-count.yml` が `npm run hatebu` で取り直して `main` へ push するので、**手で編集しない**。件数 API は CORS ヘッダを持たずブラウザから叩けないため、ビルド時にページへ焼き込んでいる。0 件のページは JSON に持たず、数字も出さない。

X は件数 API が有料、Facebook はアクセストークンが必要なので、出しているのははてブだけである。

## 区切り記号のスラッシュ

区切りには半角の `/` を使い、前後に半角スペースを入れる（`含める / 含めない`）。全角の `／` は使わない（#385 で統一）。ただし次の場合はスペースを入れず詰める。

- `CI/CD`、`ISO/IEC`、`I/F`、`RTO/RPO`、`GET/HEAD` のように、対で定着した略語や連結表記
- `SERIAL/BIGSERIAL型`、`INSERT/UPDATE時` のように、英数字の対に日本語の接尾辞が直付きする場合

なお、`円/月`・`件/秒` のような単位の「毎」を表すスラッシュは区切りではないため、スペースを入れない。

## 確認とチェック

- `npm run watch` — 開発サーバー。URL は base 込みの `http://localhost:5173/arch-guidelines/`
- 開発サーバーは SSR なしのため、初期 HTML にリンクが現れない。リンク追加の確認はブラウザで見るか、`npm run build` 後の `docs/` を grep する
- `npm run lint`（prettier + eslint）と `npm run build` が CI の必須チェック（`.github/workflows/ci.yml`）
- `npx textlint <file>` — CI では実行されないが、Markdown を変更したら手元で流す。**`--fix` は使わない**（表記ルールに合った箇所まで機械的に書き換えるため）。表記ルールの正は `.textlintrc` と `prh-choon.yml`（カタカナ長音）

## コミットと PR

- コミットメッセージと PR 本文は日本語で書く
- PR 本文には `Fixes #<issue>`、変更内容、判断した点、確認したことを記載する
- squash merge のため PR ブランチに force-push しない。修正はコミットを積む
