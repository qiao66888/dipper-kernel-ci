# dipper kernel CI

用于在 GitHub Actions 上编译 Xiaomi Mi8 (dipper) 4.9.337 内核并产出可刷的 boot.img。

- workflow: `.github/workflows/build.yml`
- 补丁: `dipper-fixes.patch`（本地验证过的源码修复）
- 原厂内核配置: `device_config`（来自手机 `/proc/config.gz`）
