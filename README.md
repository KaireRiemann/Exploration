# Diff_Exploration

基于 GVP-MREP 的 ROS Noetic 集群探索项目。默认平台为从 `real_planner` 迁入的 **MARSIM + Mid360 + perfect_drone**，使用原有点云探索分支、集群分配和 MINCO；原版深度相机 Gazebo 基线保留作对照。

源码目录、启动入口和结果目录使用 **Diff_Exploration** 名称；ROS 启动包名为 `diff_exploration`。保留原有内部包名、消息名和话题，来源名称和许可证不改写。详细接口与初始化设计见 [雷达仿真设计](docs/marsim_design.md)。

**当前状态：雷达与 perfect_drone 接口已运行，完整探索验收未通过。** 测试触发上游偏航求解阻塞和异常轨迹位置，已按用户要求保留算法并停止验收实例。数据与复现方法见 [问题报告](docs/marsim_validation.md)。

## 工作空间

宿主机：`/home/diffbot/ros1_ws/Exploration`；容器 `ros1_noetic`：`/root/ws/Exploration`。外层目录与远程仓库仍为 Exploration。

```text
Exploration/
├── src/Diff_Exploration/       # 上游源码、Simulation/MARSIM 与 bringup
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

编译默认 `-j2 -l2`，可用 `BUILD_JOBS=4 ./scripts/build.sh` 调整。`run_sim.sh` 默认启动三机 MARSIM 和 RViz，不启动 Gazebo。`./scripts/run_sim.sh rviz:=false` 关闭 RViz，雷达渲染仍使用 OpenGL。

三机在初始悬停位姿生成点云，启动器完成 6 秒上下扫描以初始化近身地图，再触发自主探索。轨迹由原版 MINCO 执行器采样，经消息适配器转换为 `PositionCommand` 直接送入 `perfect_drone`。

MARSIM 的 ROS master 默认端口 **11341**，可用 `DIFF_ROS_PORT` 修改；同一端口仅运行一个实例。终端 `Ctrl+C` 停止仿真。原版对照使用 `./scripts/run_gazebo.sh`，ROS/Gazebo 端口分别为 11331/11351。

### 当前雷达基线

- maze4 场景，由原版碰撞几何生成激光 PCD；3 架 perfect_drone，10 Hz Mid360。
- 原版 MINCO；规划速度上限 **1.5 m/s**，加速度上限 **1.5 m/s²**。
- 保留原版探索、分区、建图和 MINCO 算法，配置切换到已有 Livox 分支。执行器仅增加初始悬停模式和该模式的里程计订阅。
- 默认仍为 1.5 m/s，7 m/s 尚未验证。perfect_drone 是理想跟踪模型，不代表实机控制性能。
- 雷达版数据：`results/Diff_Exploration/marsim/`；原版数据：`results/Diff_Exploration/maze4/3/`。

### 运行观测

另开终端，在仿真开始前后启动只读观测器：

```bash
docker exec -it ros1_noetic bash -lc 'source /root/ws/Exploration/devel/setup.bash; export ROS_MASTER_URI=http://127.0.0.1:11341 ROS_HOSTNAME=127.0.0.1; python3 /root/ws/Exploration/scripts/verify_marsim.py'
```

观测器记录点云、里程计、指令、轨迹、任务通信、地图体积、墙体距离和结束标志；报告保存到 `results/Diff_Exploration/marsim/verification.json`。它不是连续机体体积安全证明。原版深度仿真仍可用 `verify_sim.py` 在 11331 端口观测。

运行结束后绘图：`python3 scripts/plot_marsim.py`，结果为 `results/marsim_trajectories.png` / `.svg`。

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
