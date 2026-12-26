import { fileURLToPath } from "url";
import { defineConfig as defineConfigBase } from "vitepress";
import { withMermaid } from "vitepress-plugin-mermaid";
import { Module } from "module";
import markdownItTaskLists from "markdown-it-task-lists";
import markdownItFootnote from "markdown-it-footnote";
import markdownItHeaderShift from "./lib/markdown-it-plugin-header-shift.mjs";
import markdownItMermaidSvg from "./lib/markdown-it-plugin-mermaid-svg.mjs";
import { codeThemeLight, codeThemeDark } from "./lib/code-theme.mjs";
import markdownItFenceTitle from "./lib/markdown-it-plugin-fence-title.mjs";
import markdownItImageSize from "./lib/markdown-it-plugin-image-size.mjs";
import markdownItTableRowspan from "./lib/markdown-it-plugin-table-rowspan.mjs";
import lazyMermaid from "./lib/vite-plugin-lazy-mermaid.mjs";
import * as plantumlLanguage from "./lib/plantuml.tmlanguage.mjs";
const __filename = fileURLToPath(import.meta.url);
// ルート相対の画像 src を解決する起点（.vitepress の親）
const srcDir = fileURLToPath(new URL("..", import.meta.url));
const pkg = Module.createRequire(__filename)("../package.json");

const repoUrl = pkg.repository.url
  .replace(/\.git$/u, "")
  .replace(/^git\+/u, "");

/** @type {import("vitepress").DefaultTheme.Sidebar} */
const links = {
  "/documents/forWebFrontend/": [
    { text: "Introduction", link: "/documents/forWebFrontend/" },
    {
      text: "Webフロントエンド設計ガイドライン",
      link: "/documents/forWebFrontend/web_frontend_guidelines.html",
    },
  ],
  "/documents/forWebAPI/": [
    { text: "Introduction", link: "/documents/forWebAPI/" },
    {
      text: "Web API設計ガイドライン",
      link: "/documents/forWebAPI/web_api_guidelines.html",
    },
  ],
  "/documents/forBatch/": [
    { text: "Introduction", link: "/documents/forBatch/" },
    {
      text: "バッチ設計ガイドライン",
      link: "/documents/forBatch/batch_guidelines.html",
    },
  ],
  "/documents/forIF/": [
    { text: "Introduction", link: "/documents/forIF/" },
    {
      text: "I/F設計ガイドライン",
      link: "/documents/forIF/if_guidelines.html",
    },
  ],
  "/documents/forAsync/": [
    { text: "Introduction", link: "/documents/forAsync/" },
    {
      text: "非同期設計ガイドライン",
      link: "/documents/forAsync/async_guidelines.html",
    },
  ],
  "/documents/forReport/": [
    { text: "Introduction", link: "/documents/forReport/" },
    {
      text: "帳票設計ガイドライン",
      link: "/documents/forMail/report_guidelines.html",
    },
  ],
  "/documents/forMail/": [
    { text: "Introduction", link: "/documents/forMail/" },
    {
      text: "メール設計ガイドライン",
      link: "/documents/forMail/mail_guidelines.html",
    },
    {
      text: "SMS設計ガイドライン",
      link: "/documents/forMail/sms_guidelines.html",
    },
  ],
  "/documents/forLog/": [
    { text: "Introduction", link: "/documents/forLog/" },
    {
      text: "ログ設計ガイドライン",
      link: "/documents/forLog/log_guidelines.html",
    },
  ],
  "/documents/forDB/": [
    { text: "Introduction", link: "/documents/forDB/" },
    {
      text: "PostgreSQL設計ガイドライン",
      link: "/documents/forDB/postgresql_guidelines.html",
    },
    {
      text: "DynamoDB設計ガイドライン",
      link: "/documents/forDB/dynamodb_guidelines.html",
    },
  ],
  "/documents/forAWS/": [
    { text: "Introduction", link: "/documents/forAWS/" },
    {
      text: "AWS設計ガイドライン",
      link: "/documents/forAWS/aws_guidelines.html",
    },
  ],
  "/documents/forTerraform/": [
    { text: "Introduction", link: "/documents/forTerraform/" },
    {
      text: "Terraform設計ガイドライン",
      link: "/documents/forTerraform/terraform_guidelines.html",
    },
  ],
  "/documents/forDataGovernance/": [
    { text: "Introduction", link: "/documents/forDataGovernance/" },
    {
      text: "データガバナンス設計ガイドライン",
      link: "/documents/forDataGovernance/data_governance_guidelines.html",
    },
  ],
  "/documents/forDataManagement/": [
    { text: "Introduction", link: "/documents/forDataManagement/" },
    {
      text: "データマネジメント設計ガイドライン",
      link: "/documents/forDataManagement/datamanagement_guidelines.html",
    },
  ],
  "/documents/forGitBranch/": [
    { text: "Introduction", link: "/documents/forGitBranch/" },
    {
      text: "Gitブランチフローガイドライン",
      link: "/documents/forGitBranch/git_branch_standards.html",
    },
    {
      text: "Git環境設定ガイドライン",
      link: "/documents/forGitBranch/git_setup_guidelines.html",
    },
    {
      text: "VS Code Git操作",
      link: "/documents/forGitBranch/vscode_git_operation.html",
    },
  ],
  "/documents/forMarkdown/": [
    { text: "Introduction", link: "/documents/forMarkdown/" },
    {
      text: "Markdown設計ドキュメント規約",
      link: "/documents/forMarkdown/markdown_design_document.html",
    },
    {
      text: "サンプルプロジェクト",
      link: "/documents/forMarkdown/sample/",
      items: [
        {
          text: "画面一覧",
          link: "/documents/forMarkdown/sample/ui/",
          items: [
            { text: "UIS01", link: "/documents/forMarkdown/sample/ui/UIS01/" },
            { text: "UIS02", link: "/documents/forMarkdown/sample/ui/UIS02/" },
            { text: "UIS03", link: "/documents/forMarkdown/sample/ui/UIS03/" },
            { text: "UIS04", link: "/documents/forMarkdown/sample/ui/UIS04/" },
            { text: "UIM01", link: "/documents/forMarkdown/sample/ui/UIM01/" },
            { text: "UIM02", link: "/documents/forMarkdown/sample/ui/UIM02/" },
            { text: "UIM03", link: "/documents/forMarkdown/sample/ui/UIM03/" },
            { text: "UIM04", link: "/documents/forMarkdown/sample/ui/UIM04/" },
          ],
        },
      ],
    },
  ],
  "/documents/forSlack/": [
    { text: "Introduction", link: "/documents/forSlack/" },
    {
      text: "Slack利用ガイドライン",
      link: "/documents/forSlack/slack_usage_guidelines.html",
    },
  ],
  "/documents/forCodeReview/": [
    { text: "Introduction", link: "/documents/forCodeReview/" },
    {
      text: "コードレビューガイドライン",
      link: "/documents/forCodeReview/code_review.html",
    },
  ],
  "/documents/forPrinciple/": [
    { text: "Introduction", link: "/documents/forPrinciple/" },
    {
      text: "アーキテクチャ原則ガイドライン",
      link: "/documents/forPrinciple/principle_guidelines.html",
    },
  ],
  "/documents/forSoftSkill/": [
    {
      // 最上位の項目に子を持たせると見出し扱いになり、子がインデントされないため1段包む
      items: [
        { text: "Introduction", link: "/documents/forSoftSkill/" },
        {
          text: "ソフトスキルガイドライン",
          link: "/documents/forSoftSkill/softskill_guidelines.html",
        },
        {
          text: "合意形成編",
          link: "/documents/forSoftSkill/consensus/consensus_building.html",
          items: [
            {
              text: "失敗パターンと処方箋",
              link: "/documents/forSoftSkill/consensus/failure_patterns.html",
            },
            {
              text: "ケーススタディ",
              link: "/documents/forSoftSkill/consensus/case_studies.html",
              items: [
                {
                  text: "1. マルチテナントのデータ分離方式",
                  link: "/documents/forSoftSkill/consensus/case_multitenant.html",
                },
                {
                  text: "2. 基幹システム刷新の移行方式",
                  link: "/documents/forSoftSkill/consensus/case_migration.html",
                },
                {
                  text: "3. 社内問い合わせへの生成AIの導入範囲",
                  link: "/documents/forSoftSkill/consensus/case_genai.html",
                },
              ],
            },
            {
              text: "ベテランの視点",
              link: "/documents/forSoftSkill/consensus/veteran.html",
            },
            {
              text: "レビュー技術",
              link: "/documents/forSoftSkill/consensus/review.html",
            },
            {
              text: "Appendix",
              link: "/documents/forSoftSkill/consensus/appendix.html",
            },
          ],
        },
      ],
    },
  ],
  "/documents/forNFR/": [
    { text: "はじめての非機能要件", link: "/documents/forNFR/" },
    { text: "第一部 全体プロセス編", link: "/documents/forNFR/overview.html" },
    {
      text: "第二部 個別ナレッジ編",
      link: "/documents/forNFR/knowledge.html",
      items: [
        {
          text: "可用性",
          link: "/documents/forNFR/availability.html",
        },
      ],
    },
    { text: "Appendix", link: "/documents/forNFR/appendix.html" },
  ],
  "/documents/forTechnicalWriting/": [
    { text: "Introduction", link: "/documents/forTechnicalWriting/" },
    {
      text: "テクニカルライティングガイドライン",
      link: "/documents/forTechnicalWriting/technical_writing_guidelines.html",
    },
  ],
  // 限定公開のため、トップページ・nav・検索からは辿れない。直接開いたときだけこのサイドバーが出る
  "/documents/forDiagrams/": [
    { text: "Introduction", link: "/documents/forDiagrams/" },
    {
      text: "DFDガイドライン",
      link: "/documents/forDiagrams/dfd_guidelines.html",
    },
  ],
  "/documents/forPerformanceTest/": [
    { text: "Introduction", link: "/documents/forPerformanceTest/" },
    {
      text: "はじめての性能テスト",
      link: "/documents/forPerformanceTest/performance_test.html",
    },
    {
      text: "Appendix",
      link: "/documents/forPerformanceTest/appendix.html",
    },
  ],
};

/**
 * @typedef {import('vitepress').UserConfig<import('vitepress').DefaultTheme.Config>} VitepressConfig
 */
/**
 * @param {VitepressConfig} config config
 * @returns {VitepressConfig} config
 */
function defineConfig(config) {
  const resolved = withMermaid(defineConfigBase(config));
  // withMermaid が足したプラグインの後ろに置く（その transform の結果を書き換える）
  resolved.vite.plugins.push(lazyMermaid());
  return resolved;
}

export default defineConfig({
  title: "フューチャー株式会社",
  description:
    "フューチャー株式会社の有志が作成する<br>良いアーキテクチャを実現するための設計ガイドライン",
  outDir: "docs",
  ignoreDeadLinks: "localhostLinks",
  markdown: {
    lineNumbers: false,
    // 地の上で AA を満たす配色 (#466)。github-light / github-dark の色相を借りて
    // 明度だけ振ったもので、値と理由は lib/code-theme.mjs が持つ
    theme: { light: codeThemeLight, dark: codeThemeDark },
    config(md) {
      md.use(markdownItHeaderShift);
      md.use(markdownItTaskLists);
      md.use(markdownItFootnote);
      // ファイル名のタブ (#473)。mermaid より前に包んで、mermaid が外側に残るようにする
      md.use(markdownItFenceTitle);
      // 画像の実寸と、2枚目以降の lazy (#474)
      md.use(markdownItImageSize, { srcDir });
      // 左端の空欄を上のセルと結合する。意味が変わらないかをガイドラインごとに確かめて広げる
      md.use(markdownItTableRowspan, { dirs: ["forDiagrams"] });
      // withMermaid が先に fence を包むので、ここで包むと外側になり先に走る
      md.use(markdownItMermaidSvg);
    },
    languages: [plantumlLanguage],
  },
  locales: {
    root: {
      lang: "ja",
    },
  },
  head: [
    [
      "link",
      {
        rel: "icon",
        href: "/arch-guidelines/favicon.ico",
        sizes: "any",
      },
    ],
    [
      "link",
      {
        rel: "icon",
        href: `/arch-guidelines/images/logo-system.svg`,
        type: "image/svg+xml",
      },
    ],
    // Safari のピン留め用。技術ブログと同じ3点セット（icon svg / icon ico / mask-icon）にする
    [
      "link",
      {
        rel: "mask-icon",
        href: `/arch-guidelines/images/logo-system.svg`,
        color: "#0a1561",
      },
    ],
    ["meta", { property: "og:type", content: "website" }],
    ["meta", { property: "og:locale", content: "ja_JP" }],
    [
      "meta",
      {
        property: "og:site_name",
        content: "アーキテクチャ設計ガイドライン | フューチャー株式会社",
      },
    ],
  ],
  transformHead({ pageData }) {
    const head = [];

    // タイトルの設定: Frontmatterにタイトルがあれば「記事タイトル | サイト名」、なければ「サイト名」
    const title = pageData.frontmatter.title
      ? `${pageData.frontmatter.title}`
      : "アーキテクチャ設計ガイドライン";

    head.push(["meta", { property: "og:title", content: title }]);

    // 説明文の設定: Frontmatterにdescriptionがあれば使用、なければデフォルトを使用
    const description =
      pageData.frontmatter.description ||
      "フューチャー株式会社の有志が作成する良いアーキテクチャを実現するための設計ガイドライン";

    head.push(["meta", { property: "og:description", content: description }]);
    head.push(["meta", { name: "description", content: description }]);

    return head;
  },
  srcExclude: ["./README.md", "**/CLAUDE.md", "documents/forRoadmap/source/**"],
  base: "/arch-guidelines/",
  themeConfig: {
    siteTitle: "Future <wbr>Architecture Guidelines",
    logo: {
      light: "/images/logo.svg",
      dark: "/images/logo-dark.svg",
    },
    footer: {
      copyright: `Copyright ${new Date().getFullYear()} by Future Corporation`,
    },
    // UI の文言は日本語にそろえる (#464)。lang は ja で本文も見出しも日本語なのに、
    // VitePress 既定のままだと "On this page" / "Previous page" / "Search" のように
    // 部品ごとに英語が出る。呼び名は 1 つにする
    search: {
      provider: "local",
      options: {
        detailedView: true,
        translations: {
          button: {
            buttonText: "検索",
            buttonAriaLabel: "検索",
          },
          modal: {
            displayDetails: "詳細を表示",
            resetButtonTitle: "検索語を消す",
            backButtonTitle: "検索を閉じる",
            // 後ろに検索語が続く（noResultsText "<語>"）
            noResultsText: "見つかりませんでした:",
            // いずれもキーの記号が先に出るので「◯◯で……」と読める形にする
            footer: {
              selectText: "で開く",
              navigateText: "で移動",
              closeText: "で閉じる",
            },
          },
        },
      },
    },
    editLink: {
      pattern: repoUrl + "/edit/main/:path",
      text: "このページをGitHubで編集する",
    },
    outline: {
      level: "deep",
      label: "目次",
    },
    docFooter: {
      prev: "前のページ",
      next: "次のページ",
    },
    returnToTopLabel: "先頭へ戻る",
    sidebarMenuLabel: "メニュー",
    darkModeSwitchLabel: "表示テーマ",
    lightModeSwitchTitle: "ライトテーマに切り替える",
    darkModeSwitchTitle: "ダークテーマに切り替える",
    // 既定は英語の "Skip to content"。サイトの他の UI と同じ日本語にする (#435)
    skipToContentLabel: "本文へスキップ",
    nav: [
      {
        // トップページのボタンもこの並びから作る（HomeGuideGroups.vue）。theme はトップページのボタンの色
        text: "Guidelines",
        items: [
          {
            text: "アプリケーション",
            theme: "brand",
            items: [
              {
                text: "Web フロントエンド",
                link: "/documents/forWebFrontend/web_frontend_guidelines.html",
              },
              {
                text: "Web API",
                link: "/documents/forWebAPI/web_api_guidelines.html",
              },
              {
                text: "非同期",
                link: "/documents/forAsync/async_guidelines.html",
              },
              {
                text: "バッチ",
                link: "/documents/forBatch/batch_guidelines.html",
              },
              {
                text: "I/F",
                link: "/documents/forIF/if_guidelines.html",
              },
              {
                text: "帳票",
                link: "/documents/forReport/report_guidelines.html",
              },
              {
                text: "メール",
                link: "/documents/forMail/mail_guidelines.html",
              },
              {
                text: "ログ",
                link: "/documents/forLog/log_guidelines.html",
              },
            ],
          },
          {
            text: "DB",
            theme: "brand",
            items: [
              {
                text: "PostgreSQL",
                link: "/documents/forDB/postgresql_guidelines.html",
              },
              {
                text: "DynamoDB",
                link: "/documents/forDB/dynamodb_guidelines.html",
              },
              {
                text: "データガバナンス",
                link: "/documents/forDataGovernance/data_governance_guidelines.html",
              },
              {
                text: "データマネジメント",
                link: "/documents/forDataManagement/datamanagement_guidelines.html",
              },
            ],
          },
          {
            text: "インフラ",
            theme: "brand",
            items: [
              {
                text: "AWS",
                link: "/documents/forAWS/aws_guidelines.html",
              },
              {
                text: "Terraform",
                link: "/documents/forTerraform/terraform_guidelines.html",
              },
            ],
          },
          {
            text: "アーキテクチャ設計プロセス",
            items: [
              {
                text: "アーキテクチャ原則",
                link: "/documents/forPrinciple/principle_guidelines.html",
              },
              {
                text: "はじめての非機能要件",
                link: "/documents/forNFR/",
              },
              {
                text: "はじめての性能テスト",
                link: "/documents/forPerformanceTest/performance_test.html",
              },
            ],
          },
          {
            text: "開発生産性",
            items: [
              {
                text: "Markdown設計ドキュメント",
                link: "/documents/forMarkdown/markdown_design_document.html",
              },
              {
                text: "Gitブランチフロー",
                link: "/documents/forGitBranch/git_branch_standards.html",
              },
              {
                text: "コードレビュー",
                link: "/documents/forCodeReview/code_review.html",
              },
            ],
          },
          {
            text: "コミュニケーション",
            items: [
              {
                text: "ソフトスキル",
                link: "/documents/forSoftSkill/",
              },
              {
                text: "テクニカルライティング",
                link: "/documents/forTechnicalWriting/technical_writing_guidelines.html",
              },
              {
                text: "Slack利用",
                link: "/documents/forSlack/slack_usage_guidelines.html",
              },
            ],
          },
        ],
      },
      {
        text: "About Us",
        items: [
          {
            text: "フューチャー株式会社",
            link: "https://www.future.co.jp/",
          },
          {
            text: "Blog",
            link: "https://future-architect.github.io/",
          },
          {
            text: "Qiita",
            link: "https://qiita.com/organizations/future",
          },
          {
            text: "X",
            link: "https://twitter.com/future_techblog",
          },
          {
            text: "Facebook",
            link: "https://www.facebook.com/future.saiyo/",
          },
          {
            text: "Email <techblog@future.co.jp>",
            link: "mailto:techblog@future.co.jp",
          },
        ],
      },
    ],

    sidebar: links,

    socialLinks: [
      {
        icon: "github",
        link: repoUrl,
      },
    ],
  },
});
