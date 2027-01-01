# CAM-CARRIER V1.1 r4 — 接口冻结与 Hub place21 差异核对

日期：2026-12-29  
目的：把 CAM-CARRIER V1.1 r3 的相机端定义与 MotraHub-8PORT V4.4 place21 的最终端口行为对齐，作为后续原理图/PCB 的唯一接口输入。  
结论：**线序和主供电架构可继续沿用；V1.1 中基于旧 CTRL-8PORT V2.4 的 5V 默认/24k/30k 描述必须修订。**

## 1. RJ45 接口（两端冻结）

| RJ45 pin | 双绞对 | 方向（相对相机） | 相机端网络 | Hub place21 网络 | 说明 |
|---|---|---|---|---|---|
| 1 | 橙白 | 输入 | `CAM_RX+` | `Pn_TX_P` | THVD1452 RX+；相机侧仅本对预留 100–120Ω 终端 |
| 2 | 橙 | 输入 | `CAM_RX−` | `Pn_TX_N` | 与 pin1 同对 |
| 3 | 绿白 | 输出 | `CAM_TX+` | `Pn_RX_P` | 相机发送；本端不放终端 |
| 4 | 蓝白 | 电源 | `PORT_VCC` | `Pn_VCC` | 20V，与 pin5 并联 |
| 5 | 蓝 | 电源 | `PORT_VCC` | `Pn_VCC` | 与 pin4 并联 |
| 6 | 绿 | 输出 | `CAM_TX−` | `Pn_RX_N` | 相机发送 |
| 7 | 棕白 | 回流 | `GND` | `GND` | 与 pin8 并联 |
| 8 | 棕 | 回流 | `GND` | `GND` | 与 pin7 并联 |
| SH/壳 | 屏蔽 | 机壳 | `CHASSIS_GND` | `CHASSIS_GND` | 相机侧接机壳/屏蔽；不与 20V 功率回流混接 |

核对结果：

- Hub place21 的端口定义与 CAM V1.1 §2 完全一致，pin1–8 不再有歧义。
- Hub 侧 RX 对（pin3/6）在控制器侧放 1 颗 100–120Ω；相机侧 RX 对（pin1/2）放 1 颗 100–120Ω；同一对不重复放。终端值仍由 5m Cat5e 台架在 100Ω/120Ω 之间二选一定稿。
- Hub place21 **没有** 硬件 Sync（pin7/8）；相机按 REV_1_0+ 的 UART `PACKET_SOF` 同步，不得把 pin7 当 FSIN。
- Hub place21 端口为 **20V 非标 RJ45**，禁止接 PoE/普通以太网设备；线缆两端标注 `NOT PoE / 20V NON-STANDARD`。

## 2. 与 Hub place21 的差异清单（需要修订 CAM V1.1）

| 编号 | CAM V1.1 r3 旧描述 | Hub place21 最终事实 | 对 CAM-CARRIER 的冻结结论 |
|---|---|---|---|
| D1 | 5V 默认由控制器提供，仅用于 5V-only 台架/辅助 | Hub place21 **无 5V_DEFAULT、无 J1/PD 供电**；J2 USB-C 仅数据 | CAM 端“5V-only”改为**仅外部台架电源**，不是 Hub 正常输出；正常工况只有 20V |
| D2 | 端口限流 24k→0.5A，30k→0.4A；8 颗 IR 按 0.5A/24k | Hub 每口 TPS26600 固定 20k：**0.60A 标称 / 0.57A 保守下限**；首板按 0.5A/口、8 口同测验收 | 删除 24k/30k 两档表述；8 颗 IR 灯环按 0.5A/口设计/验收；0.4A 只可作为设计裕量参考，不作为 Hub 档位 |
| D3 | 20V 由控制器全局 20V_BUS 建立后常供，相机端 15.5–16.5V 开门限 | Hub place21 20V 由唯一 J3 XT30 输入，经 F2/理想二极管至 8 口，无逐口关断、无带电热插拔 | 相机端本地 15.5–16.5V 门限、13.5–14.5V 关断、20–50ms 延时保留；相机必须先接线后上电，**不承诺带电插拔** |
| D4 | 相机 VCC 范围 10–24V，正常 20V | Hub place21 正常输入 18–22V（首板工程窗）；每口 20V 输出 | CAM 正常输入按 **18–22V** 设计；器件仍按 TVS 后 ≥50V 选型；低于 ~14.5V Buck 不启动 |
| D5 | 5V_CM0 目标 5.00V±3%，不得用 5.30V 直通 | Hub 无 5V 默认，J2 不供电；CM0 5V 上限 5.25V | 保留 `5V_CM0 = 5.00V ±3%`、OVP ≤5.25V；USB-C 调试 VBUS 与 5V_CM0 必须双向阻断 |
| D6 | 20V 侧输入电容 ≤10µF/50V；IR 880µF 仅在 IR 板限流后 | Hub 首板上电 0.5A/口、8 口同时；不承诺热插拔 | 保留输入电容限制和 IR 板本地预充；CAM 板不得在 20V 入口放大容量电容 |
| D7 | 板框 55×55 或 60×50（V1.1 §1） | 旧会话后续为布局空间提出 65×65 暂定；IR-RING 为 55×55 堆叠 | **待冻结**：工作假设 65×65，四角 M3 孔距 50×50，兼容 IR-RING 55×55；布局前用实际器件占位决定，不先写死 |
| D8 | 5V-only 下 MCU 工作，CM0/OV9281/IR 断电 | Hub 不提供 5V 默认 | 外部 5V 台架只供 `3V3_MCU`；要求 50V LDO 在 4.75–5.25V 输入仍能稳 3.3V；Buck 门限保证 CM0/传感器/IR 断电 |
| D10 | 原写“5.00V ±3%，峰值 ≥3A”；官方 CM0 典型工作电流 675 mA@5V | CM0 5V 输入 4.75–5.25V，典型 idle 225 mA / operation 675 mA，CM0_3.3V/1.8V 输出各限 600 mA；上电必须单调、5V 先于任何 IO | Buck 仍按 ≥3A 峰值/≥1A 连续能力设计并满足 5.00V±3%；CM0 负载按 ≥0.8A 留裕量；所有 CM0 IO 在 5V 未建立前不得被外围供电 |
| D9 | 未明确带电热插拔 | Hub place21 无热插拔控制/检测，不承诺带电热插拔 | **仅允许冷插拔**：断电后插 RJ45，再上电；丝印/上电单/软件流程均禁止带电插拔；相机板保留输入 TVS、软启动、5V_CM0 OVP 仅作为风险降低，不宣称支持热插拔 |

## 3. 冻结的端口与电源树（建议）

```text
RJ45 pin4/5 PORT_VCC (Hub place21: 20V 标称, 18–22V 工程窗, 非标 RJ45)
  ├─ SMBJ24A 入口 TVS（钳位约 38.9V，后级按 50V 选型）
  ├─ [低压常开] 50V LDO（带散热焊盘，4.75–22V 工作，低端需支持 5V 台架）
  │     └─ 3V3_MCU → STM32G030 + THVD1452 + UART MUX
  └─ [高压使能] 15.5–16.5V 开启 / 13.5–14.5V 关断，20–50ms 延时
        ├─ 20V→5V Buck（5.00V ±3%，峰值 ≥3A，OVP ≤5.25V，软启动 5–10ms）
        │     └─ 5V_CM0 → CM0 + TF 卡
        │           └─ 3V3_SENSOR LDO → LT-9281-V2.0 (OV9281)
        └─ 20V_IR → IR-RING 4-pin（IR 板本地 TPS26625 预充 + 880µF/50V）

外部台架 5V（仅维修/验证，经 RJ45 或测试点；不是 Hub 输出）
  └─ 3V3_MCU 工作；Buck 关闭；CM0/OV9281/IR 必须断电

USB-C 调试口（仅数据 + 可选 VBUS）
  └─ VBUS 与 5V_CM0/Buck 输出双向阻断（拓扑待定：理想二极管 ORing / 电源 MUX）
```

### 3.1 电流/功率验收口径（按 Hub place21）

- Hub 单口：TPS26600 0.60A 标称、0.57A 保守下限；首板 0.5A 单口、8 口同时 0.5A（总 4.0A）为验证条件。
- CAM-CARRIER 正常负载预算：CM0+OV9281+TF+Buck 约 3.5W（20V 侧约 0.21A，按 85% 效率）；8 颗 IR 灯环 2.0A/0.30ms/120fps 约 2.17W（20V 侧约 0.11A）；合计约 6.3W，18V 时约 0.35A，低于 0.5A 验收点和 0.57A 保守下限。
- IR-RING 8 颗配置只在 0.5A/口验收；若未来需要更多 IR 或更高脉冲电流，必须重新做 Hub 单口热/限流和输入总功率核算，不得在相机端硬扛。

## 4. 相机端接口与网络基线

| 项目 | 冻结值/要求 |
|---|---|
| 相机 MCU | STM32G030K8T6，REV_1_0+（UART Sync，SYNC_PIN=N/A） |
| 核心模组 | EDATEC CM0 `CM0000000`，5V 输入 4.75–5.25V，LPDDR2 512MB，132-pin 邮票孔 |
| 传感器 | LT-9281-V2.0 / OV9281，1280×800@120fps，15-pin FPC，3V3/FSIN/STROBE/GND |
| RS-422 | THVD1452D，3.3V，8N2/8MBaud；DE=3V3，/RE=GND；相机 RX 对 pin1/2 终端待 100/120Ω 实测 |
| UART 路由 | THVD1452 RO 常送 STM32；TX 经 ≥8MBaud、带断电保护的 2:1 MUX 在 MCU/CM0 间切换 |
| I²C | CM0↔STM32 地址 0x3E；需隔离/断电保护，禁止 3V3_MCU 经 CM0 ESD 二极管反灌 |
| CM0 存储 | TF 卡槽必配（Lite 版），SDIO + 10k 上拉 + ESD |
| 调试/烧录 | USB-C（90Ω、CC 5.1k×2、VBUS 反灌阻断）、nRPIBOOT 按键/跳线、Linux 调试串口 |
| GLOBAL_EN | 预留测试点/0Ω；默认按官方 IO 板上拉；若由 STM32 控制用开漏 |
| 传感器接口 | 15-pin 1.0mm FPC；MIPI 2-lane 100Ω 差分，对内等长 ≤0.15mm；L2 完整 GND |
| FSIN/STROBE | 1.8/2.8/3.3V 实际电平未确认；必须预留双向电平兼容/分压/比较器焊盘 |
| IR 接口 | 4-pin 带锁：`20V_IR / IGND / IR_STROBE / EN_DBG`；IR_STROBE 3.3V，IR 板单稳态 ≤0.5ms |
| CM0 上电时序 | 5V 先单调上升到 ≥4.75V → GLOBAL_EN 上升 → CM0_3.3V → CM0_1.8V（晚 ≥1ms）；**5V 建立前任何引脚不得有电**；GLOBAL_EN pin62 内部 10k 上拉到 5V；RUN_PG pin61；nRPI_BOOT pin121；GPIO_VREF pin120 接 CM0_3.3V；SD_VREF pin122 接 CM0_3.3V（Lite） |
| MCU/传感器隔离 | 因 5V_CM0 建立前 CM0 引脚不得有电：I²C 必须隔离；UART MUX 必须选断电保护型；FSIN/STROBE/SHUTTER 及相关 GPIO 必须有 5V_CM0 未上电时的隔离/高阻或默认 DNP 路径 |
| 叠层 | 4 层 1.6mm，JLC04161H-3313，外层 1oz/内层 0.5oz；L2 GND，L3 PWR；无盘中孔/盲埋孔 |
| 丝印 | `20V NON-STANDARD / NOT PoE — CONNECT TO CTRL-8PORT ONLY`；IR 接口旁 `20V NON-STANDARD — IR-RING ONLY` |

## 5. 仍然不能冻结的阻塞项

1. **Phase 0 软件栈**：CM0 官方 IO 板上 piCore 16.0.0 启动、CM0 设备树、OV9281 V4L2 1280×800@120、QPU blob、PL011 8MBaud、gpiod 映射。
2. **LT-9281-V2.0 实物**：15-pin FPC pin1/上接下接、3V3 引脚、FSIN/STROBE 实际电平、2-lane CSI 映射。
3. **CM0 官方 IO 板 KiCad 参考**：核对 CM0000000 5V 输入、去耦、nRPIBOOT、USB、GLOBAL_EN、TF 卡。
4. **关键器件 MPN/LCSC**：50V 带散热焊盘 LDO（4.75V 输入仍稳 3.3V）、20V→5V 3A 低噪声 Buck（5.00V±3%）、USB 双向阻断/电源 MUX、≥8MBaud 断电保护 UART MUX、I²C 隔离器、SMBJ24A、TPS26625、TPS922055、SFH 4715AS A01。
5. **板框尺寸**：55×55/60×50 与 65×65 工作假设之间二选一，需用 CM0+FPC+RJ45+USB-C+IR 连接器占位确认。
6. **USB 与 20V/5V 的双向反灌拓扑**：原理图前确定理想二极管/MUX 方案并做反灌路径核实。
7. **RS-422 终端值**：100Ω vs 120Ω，5m Cat5e、8MBaud、0 误码台架定稿。
8. **Hub 首板验证**：place21 单口 0.5A/8 口 0.5A 热/压降、TPS26600 0.57–0.65A 限流、冷启动浪涌；相机板设计需等待这些实测回填。
9. **热插拔策略**：已冻结为“禁止带电热插拔、仅冷插拔”；若未来要求真热插拔，需另立 Hub 硬件改版（逐口开关/电流检测/故障回读或顺序针脚连接器）+ 相机端热插拔控制，不在本版范围内。

---

> **2026-12-30 状态同步**：以 `docs/07-PCB当前状态与剩余阻塞-2026-12-30.md` 与 `docs/03-CAM-CARRIER-原理图架构与网络清单.md` 为准。当前工作板 `kicad/MotraCAM-CARRIER-V1.1.kicad_pcb`（stage75l）：板框 80×80 mm；4 层 1.6 mm，嘉立创 JLC04161H-3313，外层 1 oz / 内层 0.5 oz；优先 F.Cu 单面贴装。J1 已由旧 0.5 mm 占位封装改为 15-pin 1.0 mm pitch 候选封装（`LT9281_FPC15_1.0mm_CANDIDATE`，源 KiCad 官方 `Molex_200528-0150_1x15-1MP_P1.00mm_Horizontal`，位于 (3.95,17.8) rot90、开口朝左板边），但 J1 实物接触面/上接下接/pin1 对向仍待确认，**候选封装未冻结**。当前 DRC 2 项（仅 J5 Pad11 CHASSIS_GND 两条历史预期 `copper_edge_clearance`）；unconnected 51 项，与 stage73 基线逐网络一致；`J1.3 I2C_SCL_CM0` 未连通为基线已有项。仍非 GO、不投板；J6 CTRL5 针序、J5 结构件、J1 官方 STEP 模型与最终 BOM/制造冻结仍为硬阻塞。本文中早期“板框 65×65/55×55、J1/J6 封装待确认”等表述均为历史记录，以同步状态为准。
