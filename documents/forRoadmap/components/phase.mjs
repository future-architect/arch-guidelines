/* global localStorage, matchMedia, innerWidth, location, addEventListener */
/**
 * ロードマップの画面を組み立てる。
 *
 * @param {HTMLElement} root RoadmapPhase.vue の根の要素
 * @param {object} page build.py が作った data/phaseN.json
 * @param {AbortSignal} signal ページを離れるときに、document と window へ付けたイベントを外す
 */
export function mountPhase(root, { bands: DATA, conf: CONF }, signal) {
  const KEY = CONF.key;

  // 値は 1=学習中(0点) 2=できる（推測）(0.5点) 3=できる（確信）(1点)
  const SKEY = KEY + "-self";
  const POINT = { 1: 0, 2: 0.5, 3: 1 };
  // 観点タグで絞ると、そのタグのノードだけを残して他を沈める。最初の tally より前に宣言しておく
  let activeTag = null;
  const TAGS = CONF.tags || {};
  const PASS = CONF.pass || 0.6; // そのフェーズの仕事を任され始める水準の目安。到達は 100%。トピックが丸ごと 0 のうちは目安に達したとしない
  let self = {};
  try {
    self = JSON.parse(localStorage.getItem(SKEY) || "{}") || {};
  } catch (e) {
    self = {};
  }
  function saveSelf() {
    try {
      localStorage.setItem(SKEY, JSON.stringify(self));
    } catch (e) {}
  }

  const nodes = [];
  const map = document.getElementById("map");
  const esc = (s) =>
    s.replace(
      /[&<>"]/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c],
    );

  // 似たトピックは同じ行に寄せ、行ごとに幹を左右へ振る
  const LAYOUT = CONF.layout;
  const NOTES = CONF.notes;
  const topicSeq = []; // 幹がたどる順のトピック要素

  function nodeButton(band, t, n) {
    const id = n.id;
    const el = document.createElement("div");
    el.className = "node";
    const ai =
      /AI/.test(n.name) && !/AI/.test(t.name)
        ? '<span class="ai">AI</span>'
        : "";
    el.innerHTML =
      `<button type="button" class="chk" aria-label="${esc(n.name)}: できる（確信）" aria-pressed="false">✓</button>` +
      `<button type="button" class="open"><span class="nm">${esc(n.name)}</span>${ai}</button>` +
      `<span class="quick"><button type="button" data-c="2" title="できる（推測）" aria-label="${esc(n.name)}: できる（推測）">推測</button><button type="button" data-c="1" title="学習中" aria-label="${esc(n.name)}: 学習中">学習</button></span>`;
    const rec = {
      id,
      band: band.name,
      topic: t.name,
      node: n,
      el,
      idx: nodes.length,
    };
    el.querySelector(".open").addEventListener("click", () => open(rec.idx));
    el.querySelector(".chk").addEventListener("click", (e) => {
      e.stopPropagation();
      toggleSelf(rec, 3);
      if (e.detail) e.currentTarget.blur();
    });
    el.querySelectorAll(".quick button").forEach((b) =>
      b.addEventListener("click", (e) => {
        e.stopPropagation();
        toggleSelf(rec, Number(b.dataset.c));
        if (e.detail) b.blur();
      }),
    );
    el.querySelector(".chk").title = "できる（確信）にする";
    if (!nodes.length) {
      el.classList.add("coach");
      el.insertAdjacentHTML(
        "beforeend",
        '<span class="coachtip">□ を押すと「できる（確信）」。右の「推測」「学習」で途中の状態を付けられる</span>',
      );
    }
    nodes.push(rec);
    return el;
  }
  function group(band, t, cols, cls) {
    const g = document.createElement("div");
    g.className = `grp c${cols} ${cls}`;
    t.nodes.forEach((n) => g.appendChild(nodeButton(band, t, n)));
    return g;
  }
  function topicBox(band, t, cls) {
    const tp = document.createElement("div");
    tp.className = `topic ${cls}`;
    tp.innerHTML =
      `<span class="tn">${esc(t.name)}</span><small>${t.nodes.length} 項目</small>` +
      `<span class="quick"><button type="button" data-c="3" title="すべてできる（確信）" aria-label="${esc(t.name)}の項目をすべてできる（確信）">確信</button><button type="button" data-c="2" title="すべてできる（推測）" aria-label="${esc(t.name)}の項目をすべてできる（推測）">推測</button><button type="button" data-c="1" title="すべて学習中" aria-label="${esc(t.name)}の項目をすべて学習中">学習</button></span>`;
    tp.querySelectorAll(".quick button").forEach((b) =>
      b.addEventListener("click", (e) => {
        setTopic(band.name, t.name, Number(b.dataset.c));
        if (e.detail) b.blur();
      }),
    );
    tp.dataset.band = band.name;
    tp.dataset.topic = t.name;
    return tp;
  }

  let side = "C"; // 幹の現在位置
  DATA.forEach((band, bi) => {
    const byName = Object.fromEntries(band.topics.map((t) => [t.name, t]));
    const rows = LAYOUT[bi] || band.topics.map((t) => [t.name]);
    const b = document.createElement("div");
    b.className = "band" + (side === "R" ? " rt" : "");
    b.dataset.band = band.name;
    b.innerHTML = `<span class="band-label"><b>${bi + 1}.</b>${esc(band.name)}</span><span class="band-note">${esc(NOTES[bi] || "")}</span>`;
    map.appendChild(b);
    rows.forEach((names) => {
      const ts = names.map((n) => byName[n]);
      const row = document.createElement("section");
      if (ts.length === 1) {
        const t = ts[0];
        const flip = side === "L"; // 前の行と反対側へ振る
        row.className = "row one" + (flip ? " flip" : "");
        const cols =
          (CONF.cols || {})[t.name] ||
          (t.nodes.length >= 8
            ? 4
            : t.nodes.length >= 5
              ? 3
              : t.nodes.length >= 3
                ? 2
                : 1);
        const tp = topicBox(band, t, "");
        row.append(tp, group(band, t, cols, ""));
        topicSeq.push(tp);
        side = flip ? "R" : "L";
      } else {
        const rev = side === "R";
        row.className = "row two" + (rev ? " rev" : "");
        const [a, c] = ts;
        const ta = topicBox(band, a, "a");
        const tb = topicBox(band, c, "b");
        const cw = (t) =>
          (CONF.cols || {})[t.name] || (t.nodes.length >= 4 ? 2 : 1); // 群を2列に畳んで行の高さを抑える
        row.append(
          group(band, a, cw(a), "a"),
          ta,
          tb,
          group(band, c, cw(c), "b"),
        );
        topicSeq.push(ta, tb);
        side = rev ? "L" : "R";
      }
      map.appendChild(row);
    });
  });
  if (CONF.prev)
    root
      .querySelector(".title-box")
      .insertAdjacentHTML(
        "beforebegin",
        `<a class="prev" href="${esc(CONF.prev)}">← ${esc(CONF.prev_label)}</a>`,
      );
  const end = document.createElement("div");
  end.className = "end";
  end.innerHTML = CONF.next
    ? `<span><a href="${esc(CONF.next)}">${esc(CONF.end)} →</a></span>`
    : `<span>${esc(CONF.end)}</span>`;
  map.appendChild(end);
  const svgNS = "http://www.w3.org/2000/svg";
  const wires = document.createElementNS(svgNS, "svg");
  wires.setAttribute("class", "wires");
  wires.setAttribute("aria-hidden", "true");
  map.appendChild(wires);

  function drawWires() {
    const mb = map.getBoundingClientRect();
    wires.setAttribute("width", mb.width);
    wires.setAttribute("height", mb.height);
    const box = (el) => {
      const r = el.getBoundingClientRect();
      return {
        l: r.left - mb.left,
        r: r.right - mb.left,
        t: r.top - mb.top,
        b: r.bottom - mb.top,
        cx: (r.left + r.right) / 2 - mb.left,
        cy: (r.top + r.bottom) / 2 - mb.top,
      };
    };
    const R = 12;
    // 狭い画面ではトピックが縦1列に並び、中央に通した線は箱に隠れるので、左端に通す
    if (matchMedia("(max-width: 860px)").matches) {
      const x = 8;
      const start = box(root.querySelector(".title-box"));
      const goal = box(root.querySelector(".end span"));
      const stubs = topicSeq.map((tp) => {
        const c = box(tp);
        return `M${x},${c.cy} L${c.l},${c.cy}`;
      });
      wires.innerHTML = `<path class="spine" d="M${start.l},${start.cy} L${x + R},${start.cy} Q${x},${start.cy} ${x},${start.cy + R} L${x},${goal.cy - R} Q${x},${goal.cy} ${x + R},${goal.cy} L${goal.l},${goal.cy} ${stubs.join(" ")}"/>`;
      return;
    }
    // 角を丸めた折れ線: 下へ → 横へ → 下へ
    const elbow = (x1, y1, x2, y2, ym) => {
      if (Math.abs(x2 - x1) < 2) return `M${x1},${y1} L${x2},${y2}`;
      const dx = Math.sign(x2 - x1);
      const r = Math.min(R, Math.abs(x2 - x1) / 2);
      return `M${x1},${y1} L${x1},${ym - r} Q${x1},${ym} ${x1 + dx * r},${ym} L${x2 - dx * r},${ym} Q${x2},${ym} ${x2},${ym + r} L${x2},${y2}`;
    };
    let spine = "";
    let twigs = "";
    let knots = "";
    const title = box(root.querySelector(".title-box"));
    let prev = { x: title.cx, y: title.b, el: null };
    topicSeq.forEach((tp) => {
      const c = box(tp);
      const sameRow = prev.el && prev.el.parentElement === tp.parentElement;
      if (sameRow) {
        const p = box(prev.el);
        spine +=
          p.cx < c.cx
            ? `M${p.r},${p.cy} L${c.l},${c.cy} `
            : `M${p.l},${p.cy} L${c.r},${c.cy} `;
      } else {
        // 横移動は行の上の余白で行い、ノード群を横切らない
        spine +=
          elbow(prev.x, prev.y, c.cx, c.t, box(tp.parentElement).t + 7) + " ";
      }
      prev = { x: c.cx, y: c.b, el: tp };
    });
    const e = box(root.querySelector(".end span"));
    spine += elbow(prev.x, prev.y, e.cx, e.t, e.t - 24);
    // トピックから群への枝
    root.querySelectorAll(".row").forEach((row) => {
      row.querySelectorAll(".topic").forEach((tp) => {
        const cls = tp.classList.contains("b")
          ? ".grp.b"
          : tp.classList.contains("a")
            ? ".grp.a"
            : ".grp";
        const g = box(row.querySelector(cls));
        const t = box(tp);
        const right = g.cx > t.cx;
        const x1 = right ? t.r : t.l;
        const x2 = right ? g.l : g.r;
        const mx = (x1 + x2) / 2;
        twigs += `M${x1},${t.cy} C${mx},${t.cy} ${mx},${g.cy} ${x2},${g.cy} `;
        knots += `<circle class="knot" cx="${x2}" cy="${g.cy}" r="4"/>`;
      });
    });
    wires.innerHTML = `<path class="twig" d="${twigs}"/><path class="spine" d="${spine}"/>${knots}`;
  }

  function paint(rec) {
    if (self[rec.id]) rec.el.dataset.c = self[rec.id];
    else delete rec.el.dataset.c;
    rec.el
      .querySelectorAll(".quick button")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(Number(b.dataset.c) === self[rec.id]),
        ),
      );
    rec.el
      .querySelector(".chk")
      .setAttribute("aria-pressed", String(self[rec.id] === 3));
  }
  function celebrate(el, cls) {
    el.classList.remove(cls);
    el.getBoundingClientRect();
    el.classList.add(cls);
    setTimeout(() => el.classList.remove(cls), 700);
  }
  // 保存した診断を開いたときは光らせず、その場でチェックしたスキルだけを光らせる
  let touched = null;
  const topicOf = (rec) =>
    [...root.querySelectorAll(".topic")].find(
      (tp) => tp.dataset.band === rec.band && tp.dataset.topic === rec.topic,
    );
  // すでに全ノードがその状態なら外し、そうでなければ全ノードをその状態にする
  function setTopic(band, topic, c) {
    const recs = nodes.filter((r) => r.band === band && r.topic === topic);
    if (recs.some((r) => self[r.id])) return;
    const all = recs.every((r) => self[r.id] === c);
    const was = progress();
    recs.forEach((r) => {
      if (all) delete self[r.id];
      else self[r.id] = c;
      paint(r);
    });
    saveSelf();
    touched = topicOf(recs[0]);
    tally();
    touched = null;
    cheer(recs[0].el, was);
    if (cur >= 0 && !panel.hidden && recs.includes(nodes[cur])) open(cur);
  }
  function paintTopics() {
    root.querySelectorAll(".topic").forEach((tp) => {
      const recs = nodes.filter(
        (r) => r.band === tp.dataset.band && r.topic === tp.dataset.topic,
      );
      tp.querySelectorAll(".quick button").forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(recs.every((r) => self[r.id] === Number(b.dataset.c))),
        ),
      );
      const state = recs.every((r) => self[r.id] === 3)
        ? "done"
        : recs.some((r) => POINT[self[r.id]])
          ? "lit"
          : "empty";
      const before = tp.dataset.state;
      tp.dataset.state = state === "lit" ? "touched" : state;
      tp.classList.toggle(
        "locked",
        recs.some((r) => self[r.id]),
      );
      const done = recs.filter((r) => self[r.id] === 3).length;
      // 初見で数字が並ばないよう、手を付けるまでは「n ノード」のままにする
      const small = tp.querySelector("small");
      small.textContent =
        state === "empty" && !done
          ? `${recs.length} 項目`
          : `${done} / ${recs.length}`;
      small.title = `できる（確信）: ${recs.length} 項目中 ${done}`;
      if (before && before !== tp.dataset.state && tp.dataset.state !== "empty")
        celebrate(tp, "lit");
      if (tp === touched && before !== "done" && state === "done") sparkle(tp);
    });
  }
  function toggleSelf(rec, c) {
    const was = progress();
    if (self[rec.id] === c) delete self[rec.id];
    else self[rec.id] = c;
    if (self[rec.id] === 3) celebrate(rec.el, "pop");
    saveSelf();
    paint(rec);
    touched = topicOf(rec);
    tally();
    touched = null;
    cheer(rec.el, was);
    if (cur === rec.idx && !panel.hidden)
      root
        .querySelectorAll("#pSelf button")
        .forEach((b) =>
          b.setAttribute(
            "aria-pressed",
            String(Number(b.dataset.c) === self[rec.id]),
          ),
        );
  }
  function sparkle(el) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const at = el.getBoundingClientRect();
    const box = document.createElement("div");
    box.className = "party";
    box.setAttribute("aria-hidden", "true");
    const colors = ["#ffde00", "#00d2ff", "#ff2a85", "#ffde00", "#00e676"];
    const n = 16;
    for (let i = 0; i < n; i++) {
      // 周長に沿って均等に並べ、少しずらして規則的に見えないようにする
      const along =
        ((i + Math.random() * 0.6) / n) * 2 * (at.width + at.height);
      let x, y, nx, ny;
      if (along < at.width) [x, y, nx, ny] = [along, 0, 0, -1];
      else if (along < at.width + at.height)
        [x, y, nx, ny] = [at.width, along - at.width, 1, 0];
      else if (along < 2 * at.width + at.height)
        [x, y, nx, ny] = [2 * at.width + at.height - along, at.height, 0, 1];
      else [x, y, nx, ny] = [0, 2 * (at.width + at.height) - along, -1, 0];
      const out = 14 + Math.random() * 22;
      const w = 9 + Math.random() * 9;
      const s = document.createElement("i");
      s.className = "sp";
      s.style.cssText = `left:${at.left + x}px;top:${at.top + y}px;background:${colors[i % colors.length]};--w:${w}px;--dx:${nx * out + (Math.random() - 0.5) * 12}px;--dy:${ny * out + (Math.random() - 0.5) * 12}px;--d:${Math.random() * 0.35}s`;
      box.appendChild(s);
    }
    root.appendChild(box);
    setTimeout(() => box.remove(), 1600);
  }
  function party() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const box = document.createElement("div");
    box.className = "party";
    box.setAttribute("aria-hidden", "true");
    const vivid = [
      "#ffde00",
      "#ff2a85",
      "#00d2ff",
      "#00e676",
      "#ff6d00",
      "#b347ff",
    ];
    const pick = () => vivid[Math.floor(Math.random() * vivid.length)];
    const shapes = ["rect", "rect", "star", "spark", "tri"];
    [
      ["left", "56px", 1],
      ["right", "calc(100vw - 56px)", -1],
    ].forEach(([side, x, dir]) => {
      const y = 74;
      const popper = document.createElement("i");
      popper.className = `popper ${side}`;
      popper.style.cssText = `left:${x};top:${y}vh`;
      const rays = document.createElement("i");
      rays.className = `rays ${side}`;
      rays.style.cssText = `left:calc(${x} + ${dir * 34}px);top:calc(${y}vh - 34px)`;
      box.append(popper, rays);
      for (let i = 0; i < 42; i++) {
        const c = document.createElement("i");
        const shape = shapes[Math.floor(Math.random() * shapes.length)];
        const ribbon = shape === "rect" && Math.random() < 0.45;
        const w = ribbon ? 6 : 11 + Math.random() * 7;
        const h = ribbon ? 20 + Math.random() * 10 : w;
        c.className = `cf ${shape}`;
        c.style.cssText = `left:calc(${x} + ${dir * 26}px);top:calc(${y}vh - 26px);background:${pick()};--w:${w}px;--h:${h}px;--dx:${dir * (16 + Math.random() * 54)}vw;--up:${-38 - Math.random() * 38}vh;--t:${2.2 + Math.random() * 1.4}s;--d:${0.08 + Math.random() * 0.22}s;--spin:${0.55 + Math.random() * 0.6}s`;
        box.appendChild(c);
      }
    });
    for (let i = 0; i < 16; i++) {
      const b = document.createElement("i");
      b.className = "bl";
      b.style.cssText = `left:${5 + Math.random() * 90}vw;--w:${40 + Math.random() * 20}px;--bg:${vivid[i % vivid.length]};--dx:${(Math.random() - 0.5) * 22}vw;--t:${3.8 + Math.random() * 2}s;--d:${Math.random() * 0.9}s;--sway:${1.4 + Math.random()}s`;
      box.appendChild(b);
    }
    root.appendChild(box);
    setTimeout(() => box.remove(), 7500);
  }
  // 中心からの横位置、幅、色、遅れ、揺れの周期、奥の列で高くする分。紐の先が枠に収まる範囲に集める
  const BALLOONS = [
    [0, 46, "#ffde00", 0.05, 1.7, 0],
    [-38, 40, "#ff2a85", 0.12, 1.5, 0],
    [38, 40, "#00d2ff", 0.2, 1.3, 0],
    [-20, 38, "#00e676", 0.26, 1.6, 38],
    [20, 38, "#ff6d00", 0.3, 1.4, 38],
    [-48, 36, "#b347ff", 0.36, 1.5, 48],
    [48, 36, "#ff2a85", 0.4, 1.7, 48],
    [-24, 36, "#00d2ff", 0.46, 1.4, 86],
    [24, 36, "#ffde00", 0.5, 1.6, 86],
  ];
  function floatUp(el, text, count) {
    const at = el.getBoundingClientRect();
    const x = Math.min(Math.max(at.left + at.width / 2, 90), innerWidth - 90);
    const y = at.top;
    const box = document.createElement("div");
    box.className = "party";
    box.setAttribute("aria-hidden", "true");
    const step = document.createElement("div");
    step.className = "step";
    step.style.cssText = `left:${x}px;top:${y}px;--rise:${Math.min(Math.max(y - 130, 90), 260)}px`;
    // 奥の列から先に並べて、手前の風船を上に描く
    step.innerHTML =
      BALLOONS.slice(0, count)
        .reverse()
        .map(
          ([cx, w, bg, d, sway, up]) =>
            `<i class="bl" style="left:${cx - w / 2}px;--up:${up}px;--w:${w}px;--bg:${bg};--d:${d}s;--sway:${sway}s"></i>`,
        )
        .join("") + `<span class="sign">${text}</span>`;
    box.appendChild(step);
    root.appendChild(box);
    setTimeout(() => box.remove(), 3200);
  }
  function layer(cls, html) {
    const box = document.createElement("div");
    box.className = cls;
    box.setAttribute("aria-hidden", "true");
    box.innerHTML = html;
    root.appendChild(box);
    setTimeout(() => box.remove(), 6100);
  }
  function signboard(text) {
    layer(
      "party front",
      `<div class="grand"><span class="sign"><small>${esc(CONF.phase)} ${esc(root.querySelector(".title-box").textContent)}</small>${text}</span></div>`,
    );
  }
  function passParty() {
    signboard("目安に到達しました！");
    party();
  }
  function grandParty() {
    layer("party", '<div class="grand ray"></div>');
    signboard("全て到達しました！");
    [0, 900, 1800].forEach((ms) => setTimeout(party, ms));
  }
  const cheered = new Set(); // 付け外しを繰り返しても、開いている間は節目ごとに1回だけ出す
  const progress = () => {
    const sc = scores();
    return {
      any: nodes.some((r) => self[r.id]),
      pct: Math.round(sc.rate * 100),
      pass: !!sc.pass,
      rate: sc.rate,
      all: sc.rate >= 1,
    };
  };
  function cheer(el, was) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const now = progress();
    // 一括チェックで節目をまとめて越えたら、一番上の節目だけを祝う
    const hit = [
      ["all", !was.all && now.all, grandParty],
      ["pass", !was.pass && now.pass, passParty],
      // 四捨五入した値で見ると、59.5% で風船、直後の1件で紙吹雪と続けて出てしまう
      [
        "60",
        was.rate < PASS && now.rate >= PASS,
        () => floatUp(el, `${Math.round(PASS * 100)}% 到達！`, 9),
      ],
      ["30", was.pct < 30 && now.pct >= 30, () => floatUp(el, "30% 到達！", 7)],
      ["10", was.pct < 10 && now.pct >= 10, () => floatUp(el, "10% 到達！", 5)],
      ["first", !was.any && now.any, () => floatUp(el, "最初の一歩！", 3)],
    ].find(([, crossed]) => crossed);
    if (!hit || cheered.has(hit[0])) return;
    cheered.add(hit[0]);
    hit[2]();
  }
  function scores() {
    const topics = [];
    nodes.forEach((r) => {
      let t = topics[topics.length - 1];
      if (!t || t.name !== r.topic || t.band !== r.band)
        topics.push((t = { band: r.band, name: r.topic, got: 0, max: 0 }));
      t.max += 1;
      t.got += POINT[self[r.id]] || 0;
    });
    const got = topics.reduce((a, t) => a + t.got, 0);
    const max = topics.reduce((a, t) => a + t.max, 0);
    const zero = topics.filter((t) => t.got === 0);
    const axes = CONF.axes.map((name) => ({ name, got: 0, max: 0 }));
    nodes.forEach((r) => {
      const a = axes.find((x) => x.name === CONF.axisNode[r.id]);
      if (a) {
        a.max += 1;
        a.got += POINT[self[r.id]] || 0;
      }
    });
    return {
      topics,
      axes,
      rate: max ? got / max : 0,
      zero,
      pass: max && got / max >= PASS && !zero.length,
    };
  }
  function verdict(sc) {
    if (sc.rate >= 1) return `${CONF.phase} に到達しています`;
    if (sc.pass) return `${CONF.phase} の目安に到達しています`;
    if (sc.rate >= PASS)
      return `未着手のスキルを埋めると ${CONF.phase} の目安に到達します`;
    return `${Math.round(PASS * 100)}%で ${CONF.phase} の目安に到達します`;
  }
  function tally() {
    if (typeof paintTopics === "function") paintTopics();
    if (typeof paintTagbar === "function" && document.getElementById("tagbar"))
      paintTagbar();
    const sc = scores();
    const done = nodes.filter((r) => self[r.id] === 3).length;
    const msg =
      sc.rate >= 1
        ? `${CONF.phase} に到達 ✓`
        : sc.pass
          ? `${CONF.phase} の目安に到達 ✓`
          : sc.rate >= PASS
            ? "未着手のスキルを埋めると目安に到達"
            : `目安 ${Math.round(PASS * 100)}%`;
    const el = document.getElementById("tally");
    if (!el.firstChild)
      el.innerHTML =
        '<span class="pct"></span><div class="gauge" role="img"><i></i><b class="mark"><span></span></b><span class="top">到達 100%</span></div><span class="cnt"></span>';
    el.querySelector(".pct").textContent = `${Math.round(sc.rate * 100)}%`;
    const g = el.querySelector(".gauge");
    g.classList.toggle("ok", !!sc.pass);
    g.classList.toggle("full", sc.rate >= 1);
    g.setAttribute(
      "aria-label",
      `達成度 ${Math.round(sc.rate * 100)}%。${verdict(sc)}`,
    );
    g.querySelector("i").style.width = `${(sc.rate * 100).toFixed(1)}%`;
    g.querySelector(".mark").style.left = `${PASS * 100}%`;
    g.querySelector(".mark span").textContent = msg;
    el.querySelector(".cnt").textContent =
      `できる（確信） ${done} / ${nodes.length}`;
    root.classList.toggle("fresh", !nodes.some((r) => self[r.id]));
  }
  nodes.forEach(paint);
  tally();

  // 検索と絞り込み
  function paintTagbar() {
    const bar = document.getElementById("tagbar");
    const names = Object.keys(TAGS);
    if (!names.length) {
      bar.hidden = true;
      return;
    }
    bar.innerHTML =
      '<span class="lbl"><svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/></svg>絞り込み</span>' +
      names
        .map((t) => {
          const ids = TAGS[t];
          const done = ids.filter((id) => self[id] === 3).length;
          return `<button class="chip" type="button" data-tag="${esc(t)}" aria-pressed="${activeTag === t}">${esc(t)}<b>${done}/${ids.length}</b></button>`;
        })
        .join("");
    bar.querySelectorAll("button").forEach((b) =>
      b.addEventListener("click", () => {
        activeTag = activeTag === b.dataset.tag ? null : b.dataset.tag;
        paintTagbar();
        filter();
      }),
    );
  }
  function filter() {
    const inTag = activeTag ? new Set(TAGS[activeTag]) : null;
    nodes.forEach((r) => {
      const match = !inTag || inTag.has(r.id);
      r.el.classList.toggle("dim", !match);
      r.el.classList.toggle("hit", !!inTag && match);
    });
  }
  // パネル
  const panel = document.getElementById("panel");
  const scrim = document.getElementById("scrim");
  let cur = -1;
  function open(i) {
    if (cur >= 0) nodes[cur].el.classList.remove("cur");
    cur = (i + nodes.length) % nodes.length;
    const r = nodes[cur];
    r.el.classList.add("cur");
    r.el.scrollIntoView({ block: "nearest", behavior: "smooth" });
    document.getElementById("pCrumb").textContent = `${r.band} › ${r.topic}`;
    document.getElementById("pTitle").textContent = r.node.name;
    document.getElementById("pMeta").textContent =
      `${cur + 1} / ${nodes.length}`;
    document.getElementById("pDesc").innerHTML =
      r.node.desc.map((d) => `<li>${esc(d)}</li>`).join("") ||
      "<li>説明なし</li>";
    const links = r.node.links || [];
    document.getElementById("pLearn").hidden = !links.length;
    document.getElementById("pLinks").innerHTML = links
      .map(
        (k) =>
          `<li><a href="${esc(k.url)}" target="_blank" rel="noopener">${esc(k.title)}</a></li>`,
      )
      .join("");
    root
      .querySelectorAll("#pSelf button")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(Number(b.dataset.c) === self[r.id]),
        ),
      );
    panel.hidden = false;
    scrim.hidden = false;
  }
  function close() {
    panel.hidden = true;
    scrim.hidden = true;
    if (cur >= 0) {
      nodes[cur].el.classList.remove("cur");
      nodes[cur].el.querySelector(".open").focus({ preventScroll: true });
    }
  }
  function setSelf(c) {
    if (cur < 0) return;
    toggleSelf(nodes[cur], c);
    root
      .querySelectorAll("#pSelf button")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          String(Number(b.dataset.c) === self[nodes[cur].id]),
        ),
      );
  }
  root
    .querySelectorAll("#pSelf button")
    .forEach((b) =>
      b.addEventListener("click", () => setSelf(Number(b.dataset.c))),
    );
  document.getElementById("pClose").addEventListener("click", close);
  scrim.addEventListener("click", close);
  document
    .getElementById("pPrev")
    .addEventListener("click", () => open(cur - 1));
  document
    .getElementById("pNext")
    .addEventListener("click", () => open(cur + 1));
  document.addEventListener(
    "keydown",
    (e) => {
      if (panel.hidden) return;
      if (e.key === "Escape") close();
      else if (e.key === "ArrowRight" || e.key === "j") open(cur + 1);
      else if (e.key === "ArrowLeft" || e.key === "k") open(cur - 1);
      else if (e.key === "1" || e.key === "2" || e.key === "3")
        setSelf(4 - Number(e.key)); // 保存値は 3=確信 だが、キーは画面の並び順に合わせる
    },
    { signal },
  );

  // 結果のコピー
  function toast(msg) {
    const t = document.getElementById("toast");
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(toast.t);
    toast.t = setTimeout(() => {
      t.hidden = true;
    }, 2200);
  }
  // 診断結果
  const rSaved = document.getElementById("rSaved");
  const result = document.getElementById("result");
  const rScrim = document.getElementById("rScrim");
  // 図の並びを上下に反転し、頂点を真上に置く。真上が顧客とビジネスになる
  function radar(sc) {
    const W = 720;
    const H = 520;
    const cx = W / 2;
    const cy = H / 2 + 14;
    const R = 150;
    const ax = sc.axes;
    const n = ax.length;
    const rate = (a) => (a.max ? a.got / a.max : 0);
    const pt = (i, v) => {
      const t = -Math.PI / 2 + Math.PI / n + (i * 2 * Math.PI) / n;
      return [cx + Math.cos(t) * R * v, cy - Math.sin(t) * R * v];
    };
    const poly = (f) =>
      ax
        .map((a, i) =>
          pt(i, f(a))
            .map((x) => x.toFixed(1))
            .join(","),
        )
        .join(" ");
    let g = "";
    [0.2, 0.4, 0.6, 0.8, 1].forEach((v) => {
      g += `<polygon class="ring" points="${poly(() => v)}"/>`;
    });
    g += `<polygon class="pass" points="${poly(() => PASS)}"/>`;
    ax.forEach((a, i) => {
      const [x, y] = pt(i, 1);
      g += `<line class="spoke" x1="${cx}" y1="${cy}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}"/>`;
    });
    g += `<polygon class="area" points="${poly(rate)}"/>`;
    ax.forEach((a, i) => {
      const [x, y] = pt(i, rate(a));
      g += `<circle class="pt" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="4"/>`;
      const [lx, ly] = pt(i, 1.2);
      const anchor =
        Math.abs(lx - cx) < 8 ? "middle" : lx > cx ? "start" : "end";
      const ok = rate(a) >= PASS;
      g += `<text x="${lx.toFixed(1)}" y="${(ly - 10).toFixed(1)}" text-anchor="${anchor}" class="ax">${esc(a.name)} <tspan class="${ok ? "axok" : "axv"}">${Math.round(rate(a) * 100)}%${ok ? " ✓" : ""}</tspan></text>`;
      g += `<text x="${lx.toFixed(1)}" y="${(ly + 8).toFixed(1)}" text-anchor="${anchor}" class="goal">${esc((CONF.axisGoal || {})[a.name] || "")}</text>`;
    });
    // 破線と外周が何を表すかを、真上の軸の脇に書く
    const top = ax.findIndex(
      (a, i) => pt(i, 1)[1] === Math.min(...ax.map((b, j) => pt(j, 1)[1])),
    );
    const [px, py] = pt(top, PASS);
    const [ox, oy] = pt(top, 1);
    g += `<text class="tick" x="${px + 8}" y="${py + 4}">目安 ${Math.round(PASS * 100)}%</text>`;
    g += `<text class="tick" x="${ox + 8}" y="${oy + 14}">到達 100%</text>`;
    document.getElementById("radar").innerHTML = g;
  }
  function paintResult() {
    const sc = scores();
    document.getElementById("rScore").innerHTML =
      `<span>達成度 <b>${Math.round(sc.rate * 100)}%</b></span><span class="verdict ${sc.pass ? "ok" : "ng"}">${esc(verdict(sc))}</span>`;
    radar(sc);
    document.getElementById("rNote").textContent =
      "橙の破線を越えた軸は、その方向の仕事を任され始めてよい水準です。";
  }
  function showResult() {
    rSaved.hidden = true;
    saveIdle();
    paintResult();
    result.hidden = false;
    rScrim.hidden = false;
    document.getElementById("rClose").focus();
  }
  function hideResult() {
    result.hidden = true;
    rScrim.hidden = true;
  }
  document.getElementById("showResult").addEventListener("click", showResult);
  document.getElementById("rClose").addEventListener("click", hideResult);
  rScrim.addEventListener("click", hideResult);
  document.addEventListener(
    "keydown",
    (e) => {
      if (e.key === "Escape" && !e.isComposing && !result.hidden) hideResult();
    },
    { signal },
  );
  document.getElementById("rCopy").addEventListener("click", () => {
    const sc = scores();
    const lines = [
      `# ${CONF.phase} 自己診断`,
      "",
      `達成度 ${Math.round(sc.rate * 100)}%。${verdict(sc)}`,
      "",
    ];
    sc.axes.forEach((a) =>
      lines.push(
        `- ${a.name}: ${a.max ? Math.round((a.got / a.max) * 100) : 0}%`,
      ),
    );
    lines.push("");
    const LABEL = {
      3: "できる（確信）",
      2: "できる（推測）",
      1: "学習中",
      0: "未着手",
    };
    // 100% のトピックは全ノードができる（確信）なので、内訳を省いて短くする
    sc.topics.forEach((t) => {
      lines.push(
        `- ${t.band} / ${t.name}: ${Math.round((t.got / t.max) * 100)}%`,
      );
      if (t.got === t.max) return;
      const ns = nodes.filter((r) => r.band === t.band && r.topic === t.name);
      [3, 2, 1, 0].forEach((c) => {
        const hit = ns
          .filter((r) => (self[r.id] || 0) === c)
          .map((r) => r.node.name);
        if (hit.length) lines.push(`  - ${LABEL[c]}: ${hit.join("、")}`);
      });
    });
    lines.push("", dataLine());
    navigator.clipboard.writeText(lines.join("\n")).then(
      () => toast("診断結果をコピーしました"),
      () => toast("コピーできませんでした"),
    );
  });

  // 診断の復元。ノード名は改名で変わるので、コピーの末尾に ID の番号を載せて復元に使う
  const PREFIX = nodes[0].id.split("-")[0];
  function dataLine() {
    const parts = [3, 2, 1].map((c) => {
      const nums = nodes
        .filter((r) => self[r.id] === c)
        .map((r) => Number(r.id.split("-")[1]))
        .sort((a, b) => a - b);
      const runs = [];
      nums.forEach((n) => {
        const l = runs[runs.length - 1];
        if (l && l[1] === n - 1) l[1] = n;
        else runs.push([n, n]);
      });
      return runs.length
        ? ` ${c}=${runs.map(([a, b]) => (a === b ? a : `${a}-${b}`)).join(",")}`
        : "";
    });
    return `復元用データ: ${PREFIX}${parts.join("")}`;
  }
  function parseResult(text) {
    const data = text.match(/復元用データ: *(p\d)((?: +[123]=[\d,-]+)*)/);
    const head = text.match(/(Phase \d) 自己診断/);
    const phase = data ? `Phase ${data[1].slice(1)}` : head && head[1];
    if (!phase)
      return {
        error:
          "診断結果として読み取れませんでした。「診断結果をコピー」でコピーした全文を貼り付けてください",
      };
    if (phase !== CONF.phase)
      return {
        error: `${phase} の診断結果です。${phase} のページで復元してください`,
      };
    const got = {};
    let missed = 0;
    if (data) {
      const known = new Set(nodes.map((r) => r.id));
      data[2]
        .trim()
        .split(/ +/)
        .filter(Boolean)
        .forEach((part) => {
          const [c, list] = part.split("=");
          list
            .split(",")
            .filter(Boolean)
            .forEach((run) => {
              const [a, b = a] = run.split("-").map(Number);
              for (let n = a; n <= Math.min(b, 999); n++) {
                const id = `${PREFIX}-${String(n).padStart(3, "0")}`;
                if (known.has(id)) got[id] = Number(c);
                else missed++;
              }
            });
        });
      return { got, missed };
    }
    // 末尾の復元用データが欠けた文面は、スキル名とノード名で引く
    const STATE = { "できる（確信）": 3, "できる（推測）": 2, 学習中: 1 };
    let recs = null;
    let seen = 0;
    text.split(/\r?\n/).forEach((l) => {
      const t = l.match(/ \/ (.+): (\d+)%\s*$/);
      if (t) {
        recs = nodes.filter((r) => r.topic === t[1]);
        if (recs.length) seen++;
        else missed++;
        if (t[2] === "100")
          recs.forEach((r) => {
            got[r.id] = 3;
          });
        return;
      }
      const m = l.match(/(できる（確信）|できる（推測）|学習中): (.+)$/);
      if (!m || !recs || !recs.length) return;
      m[2]
        .trim()
        .split("、")
        .forEach((name) => {
          const r = recs.find((x) => x.node.name === name);
          if (r) got[r.id] = STATE[m[1]];
          else missed++;
        });
    });
    return seen
      ? { got, missed }
      : {
          error:
            "スキルごとの結果が見つかりません。コピーした全文を貼り付けてください",
        };
  }

  const SAVES = KEY + "-saves";
  function readSaves() {
    try {
      const v = JSON.parse(localStorage.getItem(SAVES) || "[]");
      return Array.isArray(v) ? v : [];
    } catch (e) {
      return [];
    }
  }
  function writeSaves(list) {
    try {
      localStorage.setItem(SAVES, JSON.stringify(list));
      return true;
    } catch (e) {
      toast("ブラウザに保存できませんでした");
      return false;
    }
  }
  const marks = (s) =>
    nodes
      .filter((r) => s[r.id])
      .map((r) => r.id + s[r.id])
      .join();
  const stamp = (at) =>
    new Date(at).toLocaleString("ja-JP", {
      year: "numeric",
      month: "numeric",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  // 名前は後から変えられて重複もするので、保存した時刻 at を識別子にする
  function addSave(name) {
    const list = readSaves();
    let at = Date.now();
    while (list.some((s) => s.at === at)) at++;
    return writeSaves([{ name, at, self: { ...self } }, ...list]) ? at : 0;
  }
  // 復元は今の診断を置き換えるので、どこにも保存されていなければ先に残して戻せるようにする
  function unsaved(next) {
    const now = marks(self);
    return (
      now &&
      now !== marks(next) &&
      !readSaves().some((s) => marks(s.self) === now)
    );
  }
  const askDlg = document.getElementById("askDlg");
  let pending = null;
  function askLoad(next, missed) {
    pending = () => {
      if (load(next, missed)) {
        loadDlg.close();
        showResult();
      }
    };
    if (unsaved(next)) {
      askDlg.showModal();
      document.getElementById("askNo").focus();
    } else pending();
  }
  document.getElementById("askYes").addEventListener("click", () => {
    askDlg.close();
    pending();
  });
  document
    .getElementById("askNo")
    .addEventListener("click", () => askDlg.close());
  function load(next, missed = 0) {
    const keep = unsaved(next);
    if (keep) {
      if (!addSave(`復元前の診断 ${stamp(Date.now())}`)) return false;
    }
    const known = new Set(nodes.map((r) => r.id));
    self = Object.fromEntries(
      Object.entries(next).filter(([id]) => known.has(id)),
    );
    saveSelf();
    nodes.forEach(paint);
    tally();
    paintResult();
    result.scrollTop = 0;
    toast(
      "診断を復元しました" +
        (missed
          ? `。今のロードマップに無い ${missed} 件は除きました`
          : keep
            ? "。直前の診断も保存してあります"
            : ""),
    );
    return true;
  }
  function nameCell(s, cell, acts, edit) {
    const show = () => {
      cell.innerHTML = `<button type="button" title="名前を変える">${esc(s.name)}</button>`;
      cell.firstChild.addEventListener("click", () =>
        nameCell(s, cell, acts, true),
      );
      acts.setAttribute("aria-label", s.name);
    };
    if (!edit) {
      show();
      return;
    }
    cell.innerHTML =
      '<input type="text" maxlength="60" aria-label="診断の名前">';
    const box = cell.firstChild;
    box.value = s.name;
    let done = false;
    const finish = (commit) => {
      if (done) return;
      done = true;
      const name = box.value.trim();
      if (
        commit &&
        name &&
        name !== s.name &&
        writeSaves(readSaves().map((x) => (x.at === s.at ? { ...x, name } : x)))
      )
        s.name = name;
      show();
    };
    // 一覧ごと描き直すと、入力の直後に押したボタンが消えて効かなくなるので、この欄だけを戻す
    box.addEventListener("blur", () => finish(true));
    box.addEventListener("keydown", (e) => {
      if (e.isComposing || (e.key !== "Enter" && e.key !== "Escape")) return;
      e.preventDefault();
      e.stopPropagation();
      finish(e.key === "Enter");
      cell.firstChild.focus();
    });
    box.focus();
    box.select();
  }
  function paintSaves() {
    const list = readSaves();
    const ul = document.getElementById("rSaveList");
    document.getElementById("rSaves").hidden = !list.length;
    ul.innerHTML = "";
    list.forEach((s) => {
      const rate =
        nodes.reduce((a, r) => a + (POINT[s.self[r.id]] || 0), 0) /
        nodes.length;
      const li = document.createElement("li");
      li.innerHTML = `<span class="sn"></span><span class="sm">達成度 ${Math.round(rate * 100)}%${s.name.includes(stamp(s.at)) ? "" : `\u3000${stamp(s.at)}`}</span><span class="confirm" role="group"><button class="btn" type="button">復元する</button><button class="btn warn" type="button">削除</button></span>`;
      const acts = li.querySelector(".confirm");
      const [bLoad, bDel] = acts.querySelectorAll("button");
      bLoad.addEventListener("click", () => askLoad(s.self));
      bDel.addEventListener("click", () => {
        acts.innerHTML =
          '削除しますか? <button class="btn warn" type="button">削除する</button><button class="btn" type="button">やめる</button>';
        const [yes, no] = acts.querySelectorAll("button");
        yes.addEventListener("click", () => {
          writeSaves(readSaves().filter((x) => x.at !== s.at));
          paintSaves();
        });
        no.addEventListener("click", () => paintSaves());
        no.focus();
      });
      ul.appendChild(li);
      nameCell(s, li.querySelector(".sn"), acts);
    });
  }
  const rSave = document.getElementById("rSave");
  function saveIdle() {
    clearTimeout(saveIdle.t);
    rSave.classList.remove("done");
    rSave.textContent = "診断結果を保存";
  }
  rSave.addEventListener("click", () => {
    const at = addSave(stamp(Date.now()));
    if (!at) return;
    rSave.textContent = "✓ 保存しました";
    rSave.classList.add("done");
    celebrate(rSave, "pop");
    clearTimeout(saveIdle.t);
    saveIdle.t = setTimeout(saveIdle, 2000);
    rSaved.hidden = false;
    celebrate(rSaved, "in");
    rSaved.querySelector(".ok").textContent = "✓ 保存しました";
    nameCell(
      readSaves().find((s) => s.at === at),
      rSaved.querySelector(".sn"),
      rSaved.lastElementChild,
      true,
    );
  });
  const loadDlg = document.getElementById("loadDlg");
  const rText = document.getElementById("rText");
  const rErr = document.getElementById("rErr");
  document.getElementById("loadOpen").addEventListener("click", () => {
    more.open = false;
    sRestore();
    rText.value = "";
    rErr.hidden = true;
    paintSaves();
    loadDlg.showModal();
    rText.focus();
  });
  document
    .getElementById("loadClose")
    .addEventListener("click", () => loadDlg.close());
  loadDlg.addEventListener("click", (e) => {
    if (e.target === loadDlg) loadDlg.close();
  });
  document.getElementById("rLoadRun").addEventListener("click", () => {
    const r = parseResult(rText.value);
    rErr.hidden = !r.error;
    rErr.textContent = r.error || "";
    if (!r.error) askLoad(r.got, r.missed);
  });

  const sResetWrap = document.getElementById("sResetWrap");
  function bindSReset() {
    document.getElementById("sReset").addEventListener("click", () => {
      sResetWrap.innerHTML =
        '<span class="confirm">診断を消しますか? <button class="btn warn" id="sYes" type="button">消す</button><button class="btn" id="sNo" type="button">やめる</button></span>';
      document.getElementById("sYes").addEventListener("click", () => {
        self = {};
        saveSelf();
        nodes.forEach(paint);
        tally();
        sRestore();
        more.open = false;
        toast("診断を消しました");
      });
      document.getElementById("sNo").addEventListener("click", sRestore);
    });
  }
  function sRestore() {
    sResetWrap.innerHTML =
      '<button class="btn warn" id="sReset" type="button">診断をリセット</button>';
    bindSReset();
  }
  bindSReset();
  const help = document.getElementById("help");
  document.getElementById("helpOpen").addEventListener("click", () => {
    more.open = false;
    help.showModal();
  });
  document
    .getElementById("helpClose")
    .addEventListener("click", () => help.close());
  help.addEventListener("click", (e) => {
    if (e.target === help) help.close();
  });
  const more = document.getElementById("more");
  // 確認表示へ差し替えると押したボタンが DOM から外れ contains で判定できないため、経路で見る
  document.addEventListener(
    "click",
    (e) => {
      if (more.open && !e.composedPath().includes(more)) {
        more.open = false;
        sRestore();
      }
    },
    { signal },
  );
  document.addEventListener(
    "keydown",
    (e) => {
      if (e.key === "Escape" && more.open) {
        more.open = false;
        sRestore();
        more.querySelector("summary").focus();
      }
    },
    { signal },
  );
  nodes.forEach(paint);
  tally();

  // トップページから #topic=名前 か #band=名前 で来たとき、そこを見せる
  function jumpToTopic() {
    const m = location.hash.match(/^#(topic|band)=(.+)$/);
    if (!m) return;
    const name = decodeURIComponent(m[2]);
    const hit =
      m[1] === "topic"
        ? topicSeq.find((t) => t.dataset.topic === name)
        : [...root.querySelectorAll(".band")].find(
            (b) => b.dataset.band === name,
          );
    if (!hit) return;
    hit.scrollIntoView({ block: m[1] === "topic" ? "center" : "start" });
    const el = m[1] === "topic" ? hit : hit.querySelector(".band-label");
    el.classList.remove("jump");
    el.getBoundingClientRect();
    el.classList.add("jump");
    setTimeout(() => el.classList.remove("jump"), 2500);
  }
  addEventListener("hashchange", jumpToTopic, { signal });
  addEventListener("resize", drawWires, { signal });
  drawWires();
  // フォントが入ると行の高さが変わるので、位置合わせはその後に行う。
  // サイト内の移動では、VitePress が表示の直後に先頭へ戻すので、それより後に回す
  const settle = () =>
    setTimeout(() => {
      if (signal.aborted) return;
      drawWires();
      jumpToTopic();
    });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(settle);
  else settle();
}
