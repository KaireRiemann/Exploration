# GVP-MREP 上游基线

- 仓库：<https://github.com/NKU-MobFly-Robotics/GVP-MREP>
- 获取日期：2026-12-09。
- 上游分支：`main`。
- 基线 commit：`f5865b9c9c39e9d85095555f3e04b4fa349fce40`。
- 源码位置：`src/GVP-MREP/`。
- 上游 README 和 LICENSE 均原样保留。

## 导入方式

先将用户远程 Exploration 仓库克隆为工作空间根目录，保留其现有 `main` 历史和 LICENSE，再将 GVP-MREP 克隆至 `src/GVP-MREP`。

为了让后续修改都由外层仓库跟踪，嵌套克隆的 Git 元数据移入本地 `.git/upstream-clones/GVP-MREP`；源码不作改动。完整上游历史同时保存为外层仓库的 `upstream/main` 引用。本地元数据属于 `.git`，不会随代码推送。

外层 `origin` 始终指向用户仓库；`upstream` 用于查看和获取原项目更新。不要直接将 `upstream/main` 合并进工作空间根目录：上游根目录在本项目中对应 `src/GVP-MREP`，更新时必须保留该路径映射。

可检查原始上游内容：

```bash
git log upstream/main --oneline -5
git show upstream/main:README.md
```

本次仅建立本地源码基线，未向任何远程仓库推送。
