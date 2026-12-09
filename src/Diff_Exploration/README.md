# Diff_Exploration

Diff_Exploration 是基于 GVP-MREP 原始代码的 ROS 1 Noetic 集群探索项目，后续在此框架上逐步优化。

本次保留上游的任务分区、地图、MINCO 优化及控制算法。原始论文、作者信息、完整上游说明保存在 [上游 README](../../docs/upstream/GVP-MREP.README.md)，上游许可证保留在本目录的 LICENSE。

项目的依赖安装、编译和仿真入口统一从工作空间根目录使用：

```bash
cd /home/diffbot/ros1_ws/Exploration
./scripts/setup_dependencies.sh
./scripts/build.sh
./scripts/run_sim.sh
```

在已配置环境的容器终端中，ROS 启动入口为：

```bash
roslaunch diff_exploration diff_exploration_maze4.launch
```

`diff_exploration` 是符合 ROS 命名规则的小写启动包名，项目显示名称为 `Diff_Exploration`。上游内部包名与话题保留以便原版行为核对；新增的 bringup 包只负责启动与环境配置。

详细环境说明及验证结果见[工作空间 README](../../README.md)。
