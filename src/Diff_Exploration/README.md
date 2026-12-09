# Diff_Exploration

Diff_Exploration 是基于 GVP-MREP 原始代码的 ROS 1 Noetic 集群探索项目，后续在此框架上逐步优化。

保留上游的任务分区、建图与 MINCO 优化算法，默认仿真采用 MARSIM Mid360 和 perfect_drone。原始论文、作者信息、完整上游说明保存在 [上游 README](../../docs/upstream/GVP-MREP.README.md)，上游许可证保留在本目录的 LICENSE。

项目的依赖安装、编译和仿真入口统一从工作空间根目录使用：

```bash
cd /home/diffbot/ros1_ws/Exploration
./scripts/setup_dependencies.sh
./scripts/build.sh
./scripts/run_sim.sh
```

在已配置环境的容器终端中，ROS 启动入口为：

```bash
roslaunch diff_exploration diff_exploration_marsim.launch
```

若直接使用 roslaunch，首次须先从工作空间根目录运行 `python3 scripts/prepare_marsim_map.py`；使用 `run_sim.sh` 时会自动准备地图和输出目录。

`diff_exploration` 是符合 ROS 命名规则的小写启动包名，项目显示名称为 `Diff_Exploration`。上游内部包名与话题保留；bringup 提供启动、传感器配置、初始化与指令消息适配。执行器仅增加默认关闭的悬停启动模式。

本次雷达链路已运行，但原版轨迹异常使完整探索验收未通过；按用户要求暂不修复规划算法。见[问题报告](../../docs/marsim_validation.md)。

详细环境说明及验证结果见[工作空间 README](../../README.md)。
