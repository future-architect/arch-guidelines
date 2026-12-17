/**
 * フェーズ設計の図に触れたとき、右の欄に中身を出す。
 *
 * @param {HTMLElement} root RoadmapTop.vue の根の要素
 * @param {string[][][]} axes 軸ごとの、3フェーズの到達点
 */
export function mountTop(root, axes) {
  // VitePress のリンクの先読みは a.pathname を読むが、SVG の a はこれを持たず例外になる
  root.querySelectorAll("svg a").forEach((a) => {
    a.pathname = new URL(a.href.baseVal, a.baseURI).pathname;
  });
  const fig = root.querySelector(".pd");
  const ax = fig.querySelectorAll(".pd-ax");
  let pinned = null;
  function show(k, v) {
    fig.dataset.k = k || "";
    fig.dataset.v = v ?? "";
    // 軸に触れたら、各フェーズの欄にその軸の到達点だけを出して、外へ広がる様子を縦に読ませる
    if (k === "axis")
      ax.forEach((p, i) => {
        p.textContent = axes[v][i].join("");
      });
  }
  fig.querySelectorAll("[data-k]").forEach((el) => {
    const on = () => show(el.dataset.k, el.dataset.v);
    el.addEventListener("mouseenter", on);
    el.addEventListener("focus", on);
    el.addEventListener("mouseleave", () =>
      pinned ? show(...pinned) : show(),
    );
    el.addEventListener("blur", () => (pinned ? show(...pinned) : show()));
    // タッチではホバーが無いので、押した対象を固定して見せる。フェーズ名の箱はリンクのまま遷移させる
    if (el.tagName === "a") return;
    if (el.classList.contains("pd-ps")) {
      el.addEventListener("click", () => el.classList.toggle("closed"));
      return;
    }
    el.addEventListener("click", () => {
      pinned = [el.dataset.k, el.dataset.v];
      show(...pinned);
    });
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        el.dispatchEvent(new Event("click"));
      }
    });
  });
}
