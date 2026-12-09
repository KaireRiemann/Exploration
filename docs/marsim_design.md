# Diff_Exploration 激光雷达仿真

## 数据链路

```text
场景 PCD ──> MARSIM Mid360 遮挡渲染 ──> /drone_N/cloud (world 坐标)
                   ↑                            │
            perfect_drone 位姿                   ├─> 原版点云建图与前沿
                   ↑                            │      ↓
       /drone_N/position_command                │  图划分 / 集群任务分配
                   ↑                            │      ↓
        MultiDOF → PositionCommand              └─> MINCO 规划
                   ↑                                   │
         原版轨迹采样器 <──────── /Murder/TrajN ──────────┘
```

三机独立运行 MARSIM 和 `perfect_drone`，共享 world 坐标系。雷达版没有 Gazebo、RotorS 动力学或 Lee 控制节点。`perfect_drone` 理想跟随 P/V/A/yaw 指令，按微分平坦性生成姿态并输出里程计；本阶段不验证真实控制器的跟踪误差。

## 迁移来源与独立性

从本机 `real_planner/src/General-Planner/src/Planner/mars_uav_sim` 复制 MARSIM 渲染器和 perfect_drone_sim，从其 `src/Utils/quadrotor_msgs` 复制消息包。源码与依赖均在当前工作空间编译，不 source 或链接 real_planner 的 devel，也不修改原工作空间。

原始复制文件的 SHA-256 与来源 commit 在 `marsim_source_manifest.json`。保留源码作者声明；未复制约 1 GB 的 PCD 集合和 79 MB 无人机外观网格，使用轻量机体标记。当前 maze4 点云由本项目脚本从原版碰撞几何生成，运行时无需 Gazebo。

迁移后的平台调整：补齐 Catkin 构建依赖、允许配置文件相对 PCD 路径、独立机体 TF、每机初始位置参数及轻量显示。雷达扫描/遮挡算法和 perfect_drone 的理想跟踪模型保持迁入实现。

## 输入约定

| 接口 | 类型 | 约定 |
| --- | --- | --- |
| `/drone_N/cloud` | sensor_msgs/PointCloud2 | world 坐标，包含当前扫描的遮挡，不是全局真值地图 |
| `/drone_N/odom` | nav_msgs/Odometry | world 下机体位姿，供点云同步和规划状态使用 |
| `/drone_N/sampled_trajectory` | trajectory_msgs/MultiDOFJointTrajectory | 原版 MINCO 采样器每帧一个瞬时指令点 |
| `/drone_N/position_command` | quadrotor_msgs/PositionCommand | 转换后的 P/V/A/yaw/yaw_dot，perfect_drone 直接执行 |
| `/drone_N/global_cloud` | sensor_msgs/PointCloud2 | 仅仿真真值展示，规划器不订阅 |
| `/diff_exploration/start` | std_msgs/Empty | 初始化后触发三机执行器，不经过原版空消息通信桥 |

默认 Mid360：10 Hz、水平 360°、垂直约 -7°～52°、安装俯仰角 0°、量程 5 m；初始位置为 `(0,0,1)`、`(0,1.5,1)`、`(0,-1.5,1)`。传感器 range 和前沿视场参数相互匹配。没有命中障碍物的射线在 MARSIM 中以 2 倍量程点输出，BlockMap 把这些超过量程的点作为自由空间射线，不标记为障碍。

本轮保持 1.5 m/s 的规划上限，建立与原版对照的雷达基线。7 m/s 尚需结合感知距离、制动距离、轨迹重规划与避碰约束单独验证。

## 启动初始化

原版低分辨率图实际以 0.7 m 单元检查完整已知空间；静止 Mid360 的近身盲区导致起始单元包含未知体素，无法建立拓扑根节点。

启动器先等待三机非空点云、里程计与建图输出，再执行 6 秒原地竖直扫描：`z(t)=z0+0.4 sin³(2πt/6)`，位置、速度、加速度在起止均连续衔接悬停。扫描结束等待一秒再释放控制并触发原版探索。所需空间是初始悬停点上下 0.4 m 的空柱，当前 maze4 的三个起点已按几何检查。更换场景时必须选择满足该条件的起点。

地图初始化来自实际渲染点云，不注入全局地图、不把未知区域直接设置为空闲。执行器只增加默认关闭的 `Exp/start_in_hover` 参数及该模式下的里程计订阅，原版 MINCO、任务分配、建图和前沿算法文件保持原样。

## 使用

```bash
cd /home/diffbot/ros1_ws/Exploration
./scripts/setup_dependencies.sh
./scripts/build.sh
./scripts/run_sim.sh
```

`run_sim.sh` 默认进入 MARSIM，等价于 `run_marsim.sh`；`rviz:=false` 可以关闭 RViz，但 OpenGL 点云渲染仍需可用的显示环境。独立 ROS master 端口默认 11341。Ctrl+C 退出当前仿真。

```bash
# 另一个终端，在启动仿真前运行观测器，可捕获完整初始化和任务时长
docker exec -it ros1_noetic bash -lc 'source /root/ws/Exploration/devel/setup.bash; export ROS_MASTER_URI=http://127.0.0.1:11341 ROS_HOSTNAME=127.0.0.1; python3 /root/ws/Exploration/scripts/verify_marsim.py'
```

数据在 `results/Diff_Exploration/marsim/`。观测器记录输入点云、规划轨迹、实际指令、航程、结束状态、地图增长、机间距离和采样点到原始墙体的距离。perfect_drone 不执行碰撞动力学，观测到中心未进入墙体并不等价于连续机体体积无碰撞。

原版 Gazebo 对照通过 `./scripts/run_gazebo.sh` 启动，端口 11331。保留它用于回归；MARSIM 运行不会启动任何 Gazebo 进程。
