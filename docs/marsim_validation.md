# MARSIM 雷达适配验收与问题报告

日期：2026-12-09（Asia/Shanghai）。结论：**适配链路可编译运行，完整三机探索未通过验收。** 用户确认保留原版规划算法，本次仅提交适配与问题记录，不修复 MINCO 优化、偏航规划或任务分配实现。

## 已完成

- 从 real_planner 独立迁入 MARSIM 渲染器、perfect_drone 和 quadrotor_msgs；原工作空间未修改。
- 在 ros1_noetic 中完成编译，运行不依赖 real_planner 的 devel 或动态库。
- 3 架 perfect_drone，Mid360 10 Hz 世界坐标点云，已有 Livox 建图与前沿分支，MINCO 瞬时指令转 PositionCommand。
- 三机初始位置和 TF 独立，启动扫描后成功开始探索；不启动 Gazebo、RotorS 或 Lee 控制器。
- 238 个原始文件逐字节未变；唯一上游源文件适配为 traj_exc 的可选悬停启动与该模式的里程计订阅。原版基线保存在 commit `127cba7`。
- 配置、构建、启动、观测、作图和来源清单均随代码保存。

## 实测

本轮持续观测 279.47 秒，扫描初始化后约第 7.96 秒触发探索。三机结束标志均未收到。最终合并地图体积 1819.11 m³，不据此推断已完成覆盖。

| 项目 | UAV 1 | UAV 2 | UAV 3 |
| --- | ---: | ---: | ---: |
| 点云频率 Hz | 10.00 | 10.00 | 10.00 |
| 点云帧数 | 2785 | 2784 | 2784 |
| 空点云 / 非 world 帧 | 0 / 0 | 0 / 0 | 0 / 0 |
| 规划轨迹条数 | 83 | 203 | 237 |
| 位置指令条数（含初始化） | 8497 | 8486 | 8474 |
| 航程 m | 69.41 | 184.49 | 异常指令污染，不作为有效航程 |
| 完成探索 | 否 | 否 | 否 |

任务消息发送/接收各 665 条。正常阶段实际位置可随 MINCO 指令运动，观测到的最小机间距离约 1.016 m。单独裁剪后的速度字段最大 1.5 m/s，**这不能证明位置指令连续或满足速度约束**：UAV 3 的位置发生异常跳变，而速度字段仍被原执行器裁剪。

![运行轨迹与地图增长](evidence/marsim_20261209.png)

图中标注 UAV 3 的异常时刻；为保持可读尺度，绘图省略该时刻之后的巨大位置坐标。原始 JSON 完整保留，验收标志为 false。

## 问题 1：规划回调长时间阻塞

UAV 1 运行约 69 秒后停在 `(-5.95, 2.45, 1.75)`，不再产生新轨迹，但 MARSIM 点云持续 10 Hz。进程 CPU 约 75%，常驻内存约 1.44 GB。附加调试器捕获到主线程调用链：

```text
MurderFSM::FSMCallback
  -> Murder::LocalPlan
  -> Murder::TrajPlanB
  -> Murder::PlanYaw
  -> YawPlanner::Plan
  -> Eigen::FullPivLU::computeInPlace
```

源码中 `YawPlanner::SampleT` 按轨迹时长划分片段，`Plan` 构造 `6m × 6m` 稠密矩阵并求解，未限制片段数。这与观测到的耗时和内存增长相符，但本次未捕获当时的完整矩阵、时长及优化器输入，**尚不能确认导致异常规模的最初原因**。

UAV 2 后来也停止产生新轨迹，停在 `(-7.35, -5.25, 1.05)`，内存约 1.79 GB；未单独捕获其堆栈，不能断言与 UAV 1 完全同因。

相关文件：`Trajectory/yaw_planner/src/yaw_planner.cpp` 的 `SampleT` / `Plan`；`Exploration/murder_swarm/src/murder.cpp` 的 `PlanYaw`。

## 问题 2：巨大位置指令直接进入理想执行模型

观测时间约 **189.94 秒**，UAV 3 位置成为：

```text
x = -8.826361424051085e16 m
y = -1.5890103857403267e17 m
z = -2.822971506475007e15 m
```

观测器同时记录到最大指令位置跳变约 `1.818e17 m`。MARSIM 直接按 PositionCommand 设置状态，因此暴露了该异常；没有证据表明是雷达点云掉帧造成。

原执行器只裁剪速度、加速度和偏航导数，没有对多项式采样位置做数值/连续性检查。优化器包装层仅检查优化代价是否为 infinity、轨迹片段数是否大于零。这些是后续调查入口，**并非本轮已经完成的根因修复**。异常可能涉及轨迹优化结果、序列化精度或采样时刻，需要后续采集完整轨迹消息和优化上下文定位。

相关文件：`Trajectory/traj_exc/src/traj_exc_node.cpp` 的 `RunCallback` / `TryUpdateTraj`，`Trajectory/gcopter/src/traj_opt.cpp` 的 `Optimize`。本轮没有修改上述采样/优化逻辑，也没有加入指令截断来掩盖失败。

## 复现与证据

```bash
cd /home/diffbot/ros1_ws/Exploration
./scripts/build.sh
# 另一个终端先运行 docs/marsim_design.md 中的观测命令
./scripts/run_sim.sh
```

故障时刻可能因调度和规划结果不同而变化。复现结束后 Ctrl+C；本次验收实例已停止，不影响其他工作空间的 ROS master。

本机完整证据（未纳入 Git）：

- `results/build-marsim.log`、`results/build-marsim-pose.log`
- `results/marsim_roslaunch.log`
- `results/marsim-verification-progress.log`
- `results/marsim-uav1-stack.log`
- `results/Diff_Exploration/marsim/verification.json`
- `results/Diff_Exploration/marsim/roslog/43aa8c26-f378-11f1-a81d-f068e322ab4c/`

随 Git 保存的紧凑观测摘要：`docs/evidence/marsim_summary.json`；运行图：`docs/evidence/marsim_20261209.png`；UAV 1 堆栈：`docs/evidence/marsim_uav1_stack.txt`。

后续若获准修复，先捕获异常 MINCO 片段/时间/边界条件，再处理偏航求解规模、轨迹结果验证和执行入口约束；本轮不实施这些改动。7 m/s 高速测试未进行。
