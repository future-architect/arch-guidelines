---
layout: page
title: Phase 2 ソフトウェアアーキテクト | ソフトウェアアーキテクトロードマップ
description: チームを技術力で牽引し、サブシステムの成功に責任を持つ。
sidebar: false
search: false
head:
  - - meta
    - name: robots
      content: noindex
  # 書体はこのページだけで読む。CSS の @import にすると、サイト全体の CSS に混ざって全ページで読まれる
  - - link
    - rel: preconnect
      href: https://fonts.googleapis.com
  - - link
    - rel: preconnect
      href: https://fonts.gstatic.com
      crossorigin: ""
  - - link
    - rel: stylesheet
      href: https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700;900&family=Noto+Sans+JP:wght@400;500;700&family=JetBrains+Mono:wght@500&display=swap
---

<script setup>
import RoadmapPhase from "./components/RoadmapPhase.vue";
import page from "./components/data/phase2.json";
</script>

<RoadmapPhase :page="page" />
