<script setup>
import { onMounted, ref } from "vue";
import page from "./data/top.json";
import { mountTop } from "./top.mjs";
import "./vars.css";
import "./top.css";

const root = ref(null);

onMounted(() => mountTop(root.value, page.axes));
</script>

<template>
  <div ref="root" class="arch-roadmap arch-roadmap-top">
    <div class="main" v-html="page.html"></div>
  </div>
</template>
