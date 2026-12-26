// @ts-check

/**
 * @typedef {import('markdown-it').default} MarkdownIt
 * @typedef {import('markdown-it').Token} Token
 */

/**
 * 表の左端から続く空欄と、`〃` と書いたセルを、上のセルと縦に結合する。
 *
 * Markdown の表には結合の記法がなく、原稿は空欄で「上と同じ」を表している。
 * HTML で書くと textlint の対象から外れ、行を足すたびに rowspan を数え直す
 * ことになるので、原稿は空欄のままにしてビルド時に付ける。
 *
 * 途中の列の空欄は「該当なし」のことがあるので、左隣に文字がある空欄は残す。
 * 途中の列を結合するときは `〃` と書いて区別する。
 */

const DITTO = "〃";

/**
 * @param {Token[]} tokens
 * @param {number} start tbody_open の位置
 * @returns {{rows: {open: number, text: string}[][], end: number}}
 */
function readBody(tokens, start) {
  const rows = [];
  let i = start + 1;
  for (; tokens[i].type !== "tbody_close"; i++) {
    if (tokens[i].type === "tr_open") rows.push([]);
    if (tokens[i].type === "td_open") {
      // セルは必ず td_open, inline, td_close の3つで並ぶ
      rows.at(-1)?.push({ open: i, text: tokens[i + 1].content.trim() });
    }
  }
  return { rows, end: i };
}

/**
 * @param {MarkdownIt} md
 * @param {{dirs: string[]}} options 適用する documents 配下のフォルダ名
 */
export default function markdownItTableRowspan(md, { dirs }) {
  md.core.ruler.push("table_rowspan", (state) => {
    const dir = state.env?.relativePath?.match(/^documents\/([^/]+)\//u)?.[1];
    if (!dir || !dirs.includes(dir)) return;

    const { tokens } = state;
    /** @type {Set<number>} */
    const removed = new Set();
    for (let i = 0; i < tokens.length; i++) {
      if (tokens[i].type !== "tbody_open") continue;
      const { rows, end } = readBody(tokens, i);
      /** @type {{token: Token, span: number}[]} */
      const owners = [];
      rows.forEach((cells, r) => {
        const filled = cells.findIndex((c) => c.text && c.text !== DITTO);
        // 全部を結合すると、セルのない行になって高さが消える
        const mergeable = r > 0 && filled !== -1;
        cells.forEach(({ open, text }, c) => {
          if (!mergeable || (c > filled && text !== DITTO) || c === filled) {
            owners[c] = { token: tokens[open], span: 1 };
            return;
          }
          owners[c].span += 1;
          owners[c].token.attrSet("rowspan", String(owners[c].span));
          for (const k of [open, open + 1, open + 2]) removed.add(k);
        });
      });
      i = end;
    }
    if (removed.size > 0) {
      state.tokens = tokens.filter((_, i) => !removed.has(i));
    }
  });
}
