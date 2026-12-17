<script setup>
import { onBeforeUnmount, onMounted, ref } from "vue";
import { mountPhase } from "./phase.mjs";
import "./vars.css";
import "./phase.css";

const props = defineProps({ page: { type: Object, required: true } });
const root = ref(null);
const leaving = new AbortController();

onMounted(() => mountPhase(root.value, props.page, leaving.signal));
onBeforeUnmount(() => leaving.abort());
</script>

<template>
  <div ref="root" class="arch-roadmap">
    <div class="bar">
      <div class="bar-in">
        <a class="home" href="./">← トップ</a>
        <h1>
          {{ page.goal }}<small>{{ page.phase }} ロードマップ</small>
        </h1>
        <span id="tagbar" class="tagbar"></span>
        <details id="more" class="more">
          <summary class="btn" aria-label="その他の操作">
            <span class="burger" aria-hidden="true"><i></i><i></i><i></i></span>
          </summary>
          <div class="menu">
            <button id="helpOpen" class="mi" type="button">使い方</button
            ><button id="loadOpen" class="mi" type="button">
              診断結果を復元</button
            ><span id="sResetWrap"
              ><button id="sReset" class="btn warn" type="button">
                診断をリセット
              </button></span
            >
          </div>
        </details>
        <div class="gauge-line">
          <div id="tally" class="gauge-row" aria-live="polite"></div>
          <button id="showResult" class="btn" type="button">
            <svg
              width="14"
              height="14"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <path d="M12 2l9.5 6.9-3.6 11.1H6.1L2.5 8.9z" />
              <path
                d="M12 7l4.8 3.5-1.8 5.6H9l-1.8-5.6z"
                fill="currentColor"
                fill-opacity=".25"
              /></svg
            >レーダーチャートを見る
          </button>
        </div>
      </div>
    </div>

    <div class="main">
      <div id="map" class="map">
        <div class="head">
          <div class="title-box">{{ page.goal }}</div>
          <p class="lede">{{ page.lede }}</p>
          <p class="enough">6割ほどで任され始める。すべてそろえば達人。</p>
        </div>
      </div>
    </div>

    <div id="scrim" class="scrim" hidden></div>
    <aside
      id="panel"
      class="panel"
      hidden
      aria-labelledby="pTitle"
      role="dialog"
    >
      <div class="p-head">
        <div id="pCrumb" class="crumb"></div>
        <button
          id="pClose"
          class="btn close x"
          type="button"
          aria-label="閉じる"
        >
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
        <h2 id="pTitle"></h2>
      </div>
      <div class="p-body">
        <div id="pMeta" class="meta"></div>
        <ul id="pDesc" class="desc"></ul>
        <div id="pLearn" class="learn" hidden>
          <h3>学ぶ</h3>
          <ul id="pLinks"></ul>
        </div>
        <div class="eval">
          <h3>自己診断</h3>
          <div id="pSelf" class="seg">
            <button type="button" class="c3" data-c="3">
              <span>できる（確信）</span><kbd>1</kbd>
            </button>
            <button type="button" class="c2" data-c="2">
              <span>できる（推測）</span><kbd>2</kbd>
            </button>
            <button type="button" class="c1" data-c="1">
              <span>学習中</span><kbd>3</kbd>
            </button>
          </div>
          <ul class="hint">
            <li>
              できる（確信） 1点:
              何をどう進めるか、だれに何を聞くかを自分で決め、必要な人を巻き込んでやり遂げた。経験がなくても、いまの案件に当てはめた進め方と判断の勘所を説明文を見ずに言えればよい
            </li>
            <li>
              できる（推測） 0.5点:
              任されれば進められる見込みはあるが、進め方に不安が残る
            </li>
            <li>
              学習中 0点:
              いま身に付けている途中。手順を指示されればできる。指示されたとおりにやり終えたものも含む
            </li>
          </ul>
        </div>
      </div>
      <div class="p-foot">
        <button id="pPrev" class="btn" type="button">← 前の項目</button>
        <button id="pNext" class="btn" type="button">次の項目 →</button>
      </div>
    </aside>
    <dialog id="help" class="help" aria-labelledby="hTitle">
      <div class="h-head">
        <h2 id="hTitle">使い方</h2>
        <button id="helpClose" class="btn x" type="button" aria-label="閉じる">
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </div>
      <div class="h-body" v-html="page.help"></div>
    </dialog>
    <dialog id="loadDlg" class="help" aria-labelledby="lTitle">
      <div class="h-head">
        <h2 id="lTitle">診断結果を復元</h2>
        <button id="loadClose" class="btn x" type="button" aria-label="閉じる">
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </div>
      <div class="h-body r-load">
        <div id="rSaves" class="saves" hidden>
          <h3>保存した診断</h3>
          <ul id="rSaveList"></ul>
        </div>
        <h3>コピーした診断結果</h3>
        <textarea
          id="rText"
          aria-label="コピーした診断結果"
          placeholder="コピーした診断結果を貼り付ける"
        ></textarea>
        <p id="rErr" class="r-err" role="alert" hidden></p>
        <button id="rLoadRun" class="btn" type="button">復元する</button>
      </div>
    </dialog>
    <dialog id="askDlg" class="help ask" aria-labelledby="askText">
      <p id="askText">
        復元すると、今の診断と置き換わります。今の診断は「復元前の診断」として保存するので、後から戻せます。
      </p>
      <div class="r-acts">
        <button id="askYes" class="btn on" type="button">
          保存して復元する</button
        ><button id="askNo" class="btn" type="button">やめる</button>
      </div>
    </dialog>
    <div id="toast" class="toast" hidden></div>
    <div id="rScrim" class="scrim" hidden></div>
    <section
      id="result"
      class="result"
      hidden
      role="dialog"
      aria-labelledby="rTitle"
    >
      <div class="r-head">
        <h2 id="rTitle">診断結果</h2>
        <button id="rClose" class="btn x" type="button" aria-label="閉じる">
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      </div>
      <div id="rScore" class="r-score"></div>
      <svg
        id="radar"
        class="radar"
        viewBox="0 0 720 520"
        role="img"
        aria-label="5軸ごとの達成度"
      ></svg>
      <p id="rNote" class="r-note"></p>
      <div class="r-acts">
        <button id="rCopy" class="btn" type="button">診断結果をコピー</button>
        <button id="rSave" class="btn" type="button">診断結果を保存</button>
      </div>
      <div id="rSaved" class="saves saved" hidden>
        <span class="ok" role="status"></span><span class="sn"></span
        ><span role="group"></span>
      </div>
    </section>
  </div>
</template>
