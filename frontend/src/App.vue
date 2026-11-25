<template>
  <router-view />
</template>

<script setup>
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  /* 使用与首页/登录一致的蓝色渐变，去掉紫色底色 */
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #3b6cb0 100%);
  min-height: 100vh;
}
</style>

