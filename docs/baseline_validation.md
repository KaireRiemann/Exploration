# Diff_Exploration 原版基线验收

验收日期：2026-12-09（Asia/Shanghai）。容器：`ros1_noetic`；Ubuntu 20.04、ROS Noetic、Gazebo 11、GCC 9.4、Eigen 3.3.7。显示使用既有 X11 与 NVIDIA OpenGL。

## 结果

- RotorS 独立工作空间和 Diff_Exploration 主工作空间均完成 Release 编译，退出码 0。
- `rosdep check`：All system dependencies have been satisfied。
- 启动原版 maze4 场景、3 架 Firefly、深度相机、Lee 控制器、原版探索节点、Gazebo GUI 和 RViz。
- 三机都输出原版 `id: N, finish!!!`，地面站输出 `ground finish!!!====`。
- 运行期间没有 ROS 节点异常退出；验收后已通过本次 roslaunch 的 SIGINT 正常关闭实例，未终止其他 ROS 工作空间的进程。
- 239 个上游文件逐字节一致，原始 README 移至历史文档目录。原始算法源码、消息和 YAML 参数未修改。

## 只读观测数据

观测器在起飞后加入，持续 66.07 秒，下表只覆盖这一观测窗口，并非完整任务航程。

| 指标 | UAV 1 | UAV 2 | UAV 3 |
| --- | ---: | ---: | ---: |
| 里程计消息 | 13211 | 13211 | 13210 |
| 深度图消息 | 832 | 832 | 832 |
| 规划轨迹消息 | 47 | 50 | 54 |
| 观测航程 m | 67.72 | 69.15 | 72.90 |
| 最大实测速度 m/s | 1.75 | 1.92 | 1.71 |
| 收到原版完成标志 | 是 | 是 | 是 |

任务消息发送和接收各 4644 条。地面站统计的已知地图体积由 1387.06 m³ 增至 2369.70 m³。该数值是原版体素统计，不等同于独立计算的覆盖率。

三机在仿真时间约 118.749、119.349、119.354 秒先后发出完成标志。规划速度参数保持 1.5 m/s，实测动态速度存在超调；本次没有进行 7 m/s 验证，也不据此宣称无碰撞或满足实机安全要求。

## 原版残留日志与兼容边界

- 起飞时通信桥产生 4 条零长度消息 `Buffer Overrun` 报错，未导致节点退出，后续任务消息和地图通信正常。为保持算法基线未改动该通信实现，保留为后续排查项。
- 原版将 `finish!!!` / `finishhhhhh` 正常结束日志写为 ERROR 级别，不能直接按 ERROR 行数判定仿真失败。
- 起飞和重规划期间出现原版 `collide!!!!!` / `Infeasible1` / `vp infeasible` 日志。它们不构成经过独立碰撞检测的安全结论。
- Noetic 兼容处理限于外部 RotorS 的 xacro 路径、关闭可选 MAVLink/HIL 编译、使用已有手动起飞消息分支及统计路径覆盖，见根 README。
- 上游 `multiDTG` 包名不符合 ROS 小写规范但可以编译运行；本次保留以便核验原版。

## 本机证据

- 编译日志：`results/build.log`
- 首次 MAVLink/HIL 失败日志：`results/build-first-attempt.log`
- 全程启动日志：`results/baseline_roslaunch.log`
- 观测报告与体积时间序列：`results/Diff_Exploration/verification.json`
- 观测进度：`results/verification-progress.log`
- 原版统计输出：`results/Diff_Exploration/maze4/3/2026_12_9_2_12_3_{0,1,2,3}/`

原版统计目录名使用容器自身时区。本机 results 保留，未纳入 Git。依赖版本由 `dependencies.lock.json` 固定，重新运行命令见根 README。
