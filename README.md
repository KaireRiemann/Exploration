# Exploration

基于 **GVP-MREP 原始代码框架**组织的 ROS 1 Noetic 集群探索工作空间。后续在该框架上逐步修改和优化。

## 目录

```text
Exploration/
├── src/
│   └── GVP-MREP/
│       ├── Communication/
│       ├── Exploration/
│       ├── MSGS/
│       ├── Mapping/
│       ├── Trajectory/
│       ├── Test/
│       ├── data_statistics/
│       └── README.md
├── UPSTREAM.md
├── LICENSE
└── .gitignore
```

宿主机位置：`/home/diffbot/ros1_ws/Exploration`。

现有 `ros1_noetic` 容器中的对应位置：`/root/ws/Exploration`。

## 当前基线

- 已克隆 GVP-MREP，保留上游目录布局、源码、资源和许可证。
- 当前尚未修改算法，未混入此前自研框架的包。
- 本次仅整理目录和 Git 管理，尚未安装 GVP-MREP 的额外依赖或执行其编译、仿真。
- 后续构建与原版仿真以 [GVP-MREP 原始说明](src/GVP-MREP/README.md) 为准。

## Git 管理

- `origin`：<https://github.com/KaireRiemann/Exploration.git>
- `upstream`：<https://github.com/NKU-MobFly-Robotics/GVP-MREP.git>
- 本地开发分支：`main`，跟踪 `origin/main`。
- 仓库级 `user.name`：`KaireRiemann`。
- 仓库级 `user.email`：`guokaichen@stu.cdut.edu.cn`。

`src/GVP-MREP` 的内容由外层 Exploration 仓库直接跟踪，后续源码修改在此仓库中提交。它不是 Git submodule。上游来源与历史保存方式见 [UPSTREAM.md](UPSTREAM.md)。

## 初始自研版本归档

此前的初始版本完整保留于工作空间之外：

```text
/home/diffbot/ros1_ws/Exploration_initial_20261209
```

归档包含原源码、文档、上游参考、build/devel 和验收结果，以及 `ARCHIVE_MANIFEST.json` 完整性记录。归档中的编译产物与旧脚本含原路径，若重新运行该版本，需要在归档路径下重新配置构建和启动路径；不要直接使用其旧 devel 环境覆盖当前工作空间。
