<script setup>
import { computed } from "vue";
import { useData } from "vitepress";
import { VPButton } from "vitepress/theme-without-fonts";

const { theme } = useData();

const groups = computed(
  () => theme.value.nav.find((item) => item.text === "Guidelines")?.items ?? [],
);
</script>

<template>
  <div class="home-guide-groups">
    <div v-for="group in groups" :key="group.text" class="group">
      <div class="label">{{ group.text }}</div>
      <ul class="buttons">
        <li v-for="item in group.items" :key="item.link">
          <VPButton
            tag="a"
            size="medium"
            :theme="group.theme ?? 'alt'"
            :text="item.text"
            :href="item.link"
          />
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.home-guide-groups {
  padding-top: 24px;
}

.group {
  display: grid;
  grid-template-columns: 1fr;
  border-top: 1px solid var(--vp-c-divider);
  padding: 12px 0 6px;
}

.label {
  font-size: 13px;
  font-weight: 600;
  line-height: 24px;
  color: var(--vp-c-text-2);
  padding-bottom: 6px;
}

.buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

@media (min-width: 640px) {
  .home-guide-groups {
    padding-top: 32px;
  }

  .group {
    grid-template-columns: 190px 1fr;
    padding: 10px 0;
  }

  .label {
    line-height: 40px;
    padding-bottom: 0;
  }
}
</style>
