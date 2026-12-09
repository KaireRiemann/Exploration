# Diff_Exploration 上游来源

- 来源：<https://github.com/NKU-MobFly-Robotics/GVP-MREP>
- 获取日期：2026-12-09；上游分支：`main`。
- 基线 commit：`f5865b9c9c39e9d85095555f3e04b4fa349fce40`。
- 当前源码位置：`src/Diff_Exploration/`。
- 原始 LICENSE 保留在源码目录；原始 README 完整保存于 `docs/upstream/GVP-MREP.README.md`。

最初克隆至 `src/GVP-MREP`，随后按项目命名要求更名为 `src/Diff_Exploration`。嵌套克隆的 Git 元数据保存在本机 `.git/upstream-clones/GVP-MREP`，完整上游历史同时保存为外层仓库的 `upstream/main` 引用。这些 `.git` 内资料不随代码推送。

外层 `origin` 指向用户 Exploration 仓库，`upstream` 用于获取原项目更新。上游根目录对应本项目 `src/Diff_Exploration`，不能直接合并到工作空间根目录。

原版 Gazebo 验收快照为本地 commit `127cba7`，该快照的 239 个上游文件完整保留（原始 README 单独归档）。

雷达迁移阶段增加 `Simulation/`、`bringup/` 和独立雷达配置。原版执行器 `Trajectory/traj_exc/src/traj_exc_node.cpp` 增加默认关闭的悬停启动模式及其里程计订阅，补丁记录在 `patches/upstream-marsim-hover.patch`；其余 238 个上游文件仍逐字节一致。建图、前沿、集群分区、任务分配、MINCO 源码和原 YAML 文件均保留。外部 RotorS 环境兼容变动单独保存为补丁。MARSIM 来源与迁移边界见 `docs/marsim_design.md`。

```bash
git log upstream/main --oneline -5
git show f5865b9c9c39e9d85095555f3e04b4fa349fce40:README.md
python3 scripts/check_upstream.py
```

未向远程推送。
