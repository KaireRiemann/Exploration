# Diff_Exploration

基于 GVP-MREP 原版代码的 ROS Noetic 集群探索项目。当前先建立可运行的原版基线，再逐步开展高速探索优化。

源码目录、启动入口和结果目录使用 **Diff_Exploration** 名称；ROS 包名遵循小写规范，使用 `diff_exploration`。原有内部包名、消息名、话题和算法参数保留，便于核对原版行为。来源名称和许可证不改写。

## 工作空间

宿主机：`/home/diffbot/ros1_ws/Exploration`；容器 `ros1_noetic`：`/root/ws/Exploration`。外层目录与远程仓库仍为 Exploration。

```text
Exploration/
├── src/Diff_Exploration/       # 上游源码及新增 bringup 启动包
├── src/dependencies/          # gflags_catkin / glog_catkin，脚本下载
├── deps/rotors_ws/            # 独立 RotorS 工作空间，脚本下载
├── scripts/                  # 依赖配置、编译、启动和观测
├── patches/                  # Noetic 环境兼容补丁
├── docs/upstream/            # 原始上游 README
├── dependencies.lock.json    # 外部依赖 commit 锁定
└── results/Diff_Exploration/ # 本机运行数据，不提交 Git
```

## 配置和运行

以下命令在宿主机执行，会自动进入 `ros1_noetic`；在容器对应目录执行也可。容器须已挂载 `/root/ws`，并具备显示和 OpenGL 支持。当前容器已验证 NVIDIA 硬件渲染。

```bash
cd /home/diffbot/ros1_ws/Exploration
./scripts/setup_dependencies.sh
./scripts/build.sh
./scripts/run_sim.sh
```

编译默认 `-j2 -l2`，可用 `BUILD_JOBS=4 ./scripts/build.sh` 调整。启动默认打开 Gazebo GUI 和原版 RViz；`./scripts/run_sim.sh gui:=false` 仅关闭 Gazebo GUI，原版 RViz 仍运行。

启动器等待三机机体里程计、相机里程计和深度图全部就绪，再通过原版 `/takeoff` 接口触发起飞。手动模式使用 `autostart:=false`，然后在同一 ROS master 发布一次 `std_msgs/Empty` 到 `/takeoff`。

ROS master 默认端口 **11331**，Gazebo master 默认端口 **11351**。可用 `DIFF_ROS_PORT` / `DIFF_GAZEBO_PORT` 修改；同一端口仅运行一个实例。终端 `Ctrl+C` 停止本次仿真。

### 原版参数

- maze4 场景，3 架 Firefly，RotorS 动力学和深度相机。
- 原版 MINCO；规划速度上限 **1.5 m/s**，加速度上限 **1.5 m/s²**。
- 本次不应用此前提出的 7 m/s，不替换传感器、不修改探索、分区、建图或轨迹算法。
- 原版统计数据：`results/Diff_Exploration/maze4/3/`；ROS 日志：`results/Diff_Exploration/roslog/`。

### 运行观测

另开终端，在仿真开始前后启动只读观测器：

```bash
docker exec -it ros1_noetic bash -lc 'source /root/ws/Exploration/devel/setup.bash; export ROS_MASTER_URI=http://127.0.0.1:11331 ROS_HOSTNAME=127.0.0.1; python3 /root/ws/Exploration/scripts/verify_sim.py'
```

观测器记录三机深度图、里程计、轨迹、任务通信、地图体积和上游结束标志；默认最多等待 600 秒，报告保存到 `results/Diff_Exploration/verification.json`。它不是碰撞安全或完整几何覆盖率证明。中途加入时，航程只覆盖观测时段。

## Noetic 兼容处理

1. RotorS 旧 xacro 路径改为 PATH 中的 `xacro`，补丁在 `patches/rotors-noetic-xacro.patch`。
2. 关闭本次仿真不使用的 MAVLink/HIL 可选接口构建，避开旧 RotorS 与当前 MAVROS/MAVLink 头文件冲突；不卸载已有 MAVROS/MAVLink。
3. 新增 launch 包覆盖轨迹执行节点的 `Exp/AutoTakeoff=false`，走已有 `/takeoff` 消息接口，避开原版自动起飞分支的空指针；不修改探索源码。
4. 覆盖原作者机器上的统计输出路径，其余场景参数保留。
5. 容器旧版 Git 对宿主机挂载目录要求 `safe.directory`；依赖脚本仅为锁定文件中的具体依赖目录添加容器级信任条目，不修改 Git 身份配置。

依赖检查使用 `rosdep check`。上游 `multiDTG` 包名会产生规范警告，暂保留原名。

实际编译和三机探索完成记录见 [原版基线验收报告](docs/baseline_validation.md)。

## Git 与历史

- origin：<https://github.com/KaireRiemann/Exploration.git>
- upstream：<https://github.com/NKU-MobFly-Robotics/GVP-MREP.git>
- local user.name：`KaireRiemann`
- local user.email：`guokaichen@stu.cdut.edu.cn`

源码由外层 Git 直接管理，不是 submodule；依赖按锁定文件重建，不纳入提交。来源见 [UPSTREAM.md](UPSTREAM.md)，原始说明见 [上游 README](docs/upstream/GVP-MREP.README.md)。

此前自研版本完整归档于 `/home/diffbot/ros1_ws/Exploration_initial_20261209`，含完整性清单。其旧编译产物含旧路径，重跑时应单独重新配置构建环境。
