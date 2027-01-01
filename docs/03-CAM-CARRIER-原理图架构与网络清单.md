# CAM-CARRIER — 原理图架构与网络清单（原理图前准备）

日期：2026-12-29  
状态：**架构草案，不是最终原理图**；用于在 Phase 0 通过后快速进入 KiCad 原理图。所有涉及 CM0 GPIO、LT-9281 引脚和 FSIN/STROBE 电平的条目必须在 Phase 0 / 实物核对后回填。

## 1. 已建立的 KiCad 层次图（2026-12-29）

工程：`kicad/MotraCAM-CARRIER-V1.1.kicad_pro`，根图：`kicad/MotraCAM-CARRIER-V1.1.kicad_sch`。

| 页 | 文件名 | 内容 |
|---|---|---|
| 1 | `MotraCAM-CARRIER-V1.1.kicad_sch` | 根图/层次索引（A2），电源树与冻结说明 |
| 2 | `01_POWER.kicad_sch` | 20V RJ45 入口、F1/SMBJ24A/反接、TPS54360→5V_CM0、TPS25947 OVP、LT3012B 3V3_MCU、TPS7A2033 3V3_SENSOR |
| 3 | `02_CM0.kicad_sch` | CM0_132 四单元符号/封装、去耦、GLOBAL_EN/RUN_PG/nRPIBOOT、GPIO_VREF/SD_VREF、USB-C 数据、SWD |
| 4 | `03_CAMERA.kicad_sch` | LT-9281-V2.0 FPC15 + CTRL5、3V3_SENSOR、I²C 隔离、FSIN/STROBE/SHUTTER 安全缓冲 |
| 5 | `04_UART_RS485.kicad_sch` | THVD1452D、120Ω 终端、UART MUX、CM0_TX 隔离缓冲 |
| 6 | `05_IR_SYNC.kicad_sch` | J4 IR 4-pin、IR_STROBE/EN_DBG、保护与测试点 |
| 7 | `06_MECH_IO.kicad_sch` | 板框/安装孔、RJ45/USB-C/LED/测试点、机壳地 |

注：2026-12-29 已将 6 张子图推进到标签式初版（ERC 根图 0 error）；自定义符号库 `lib/MotraCAM.kicad_sym` 和 CM0 封装 `lib/MotraCAM.pretty/CM0_132_LCC_39x33mm_P1.0mm.kicad_mod` 已生成。LT-9281 针序/封装、SWD 接插件、机械尺寸与部分器件 MPN 仍待冻结，不投板。

## 2. 连接器与接口网络（固定）

### J3 — RJ45 8P8C（非标 20V）

| 引脚 | 网络名 | 方向/类型 | 备注 |
|---|---|---|---|
| 1 | `CAM_RX_P` | 输入差分 | 接 THVD1452 A/B? 依数据手册 pin 定义；本端预留 100/120Ω 终端焊盘 |
| 2 | `CAM_RX_N` | 输入差分 | 与 pin1 同对 |
| 3 | `CAM_TX_P` | 输出差分 | 接 THVD1452 Y/Z? 依数据手册 pin 定义 |
| 4 | `PORT_VCC` | 20V 输入 | 与 pin5 并联，入口 TVS/电容 |
| 5 | `PORT_VCC` | 20V 输入 | 与 pin4 并联 |
| 6 | `CAM_TX_N` | 输出差分 | 与 pin3 同对 |
| 7 | `GND` | 地 | 与 pin8 并联 |
| 8 | `GND` | 地 | 与 pin7 并联 |
| SH | `CHASSIS_GND` | 机壳/屏蔽 | 经 0Ω/RC 单点接 GND，具体台架定；不与 20V 回流混接 |

> THVD1452 引脚号、A/B/Y/Z 与 RX/TX 极性必须对照 TI 数据手册；不得仅凭旧原理图沿用。
> RJ45 丝印：`20V NON-STANDARD / NOT PoE — CONNECT TO CTRL-8PORT ONLY`。

### J2 — USB-C 调试/刷机（仅数据 + 可选 VBUS）

| 网络 | 说明 |
|---|---|
| `USB_DP / USB_DM` | 90Ω 差分到 CM0 USB；ESD 保护 |
| `USB_CC1 / USB_CC2` | 各 5.1kΩ 下拉到 GND |
| `USB_VBUS` | 经双向阻断网络到 `5V_CM0` 调试支路（拓扑未定）；禁止反灌 Hub/20V |
| `GND` | 信号地；屏蔽壳处理按结构 |

### J1 — LT-9281-V2.0 15-pin FPC

| 信号 | 方向 | 备注 |
|---|---|---|
| `3V3_SENSOR` | 输出到模块 | 来自独立 LDO，不从 `3V3_MCU` 取电 |
| `GND` | 地 | 与 3V3_SENSOR 回流最短 |
| `MCP/MCN` | 差分时钟 | **MIPI 时钟对**（不是数据 lane）；100Ω 差分；L2 GND |
| `MDP1/MDN1` | 差分数据 | MIPI lane 1；100Ω 差分；对内等长 ≤0.15mm；L2 GND |
| `MDP2/MDN2` | 差分数据 | MIPI lane 2；100Ω 差分；对内等长 ≤0.15mm；L2 GND |
| `FSIN` | 输入 | 顶部 5-pin 控制座（3V3/SHUTTER/STROBE/FSIN/GND，底视图顺序）；STM32→传感器；5V_CM0 未上电时不得驱动；电平转换焊盘预留 |
| `STROBE` | 输出 | 曝光同步脉冲；传感器→STM32/IR；1.8/2.8/3.3V 兼容焊盘预留 |
| `SHUTTER` | 控制/状态 | 快门/光门引脚；按实物与规格书确认方向与电平；预留测试点 |

> **封装间距测量（2026-12-30）**：按用户提供的 LT-9281-V2.0 尺寸图，以 21.0 mm 水平孔距和 12.5 mm 垂直孔距两种标尺标定，15-pin 红色焊盘排中心距分别为 1.001 mm / 1.002 mm，确认是 **1.00 mm pitch、15 pin、焊盘排总跨约 14.0 mm**。当前 `LT9281_FPC15_PENDING` 是 0.5 mm pitch，必须替换为 1.0 mm pitch 15-pin FPC 封装；接触面/上接下接仍需实物确认。
>
> **图片核对结果（2026-12-29）**：15-pin 表为 1=3.3V、2=SDA、3=SCL、4/5=NC、6=GND、7/8=MCP/MCN（MIPI 时钟）、9=GND、10/11=MDP2/MDN2、12=GND、13/14=MDP1/MDN1、15=GND。模块顶部另有一组 **5-pin** 控制座：3V3、SHUTTER、STROBE、FSIN、GND（底视图顺序；顶视图镜像）。FPC pin1、上接/下接、控制座针序与 FSIN/STROBE/SHUTTER 电平在实物核对前不得锁定封装。

### J4 — IR-RING 4-pin 带锁接口

| Pin | 网络 | 说明 |
|---|---|---|
| 1 | `20V_IR` | 来自 `PORT_VCC`，建议串 0.5A 慢断保险丝/PTC（压降需核算）；IR 板本地 TPS26625 限流预充 |
| 2 | `IGND` | 灯环脉冲大电流回流；与数字地星型单点汇接 |
| 3 | `IR_STROBE` | 3.3V 逻辑；来源 STM32 或 OV9281 STROBE（跳线/0Ω 选择），IR 板单稳态 ≤0.5ms |
| 4 | `EN_DBG` | 3.3V 有效、低电流调试常亮；不绕过 IR 板限流/单稳态 |

### J5 — SWD / 调试排针

| Pin | 网络 | 说明 |
|---|---|---|
| 1 | `3V3_MCU` | 参考电压（只检测/不对外供电） |
| 2 | `SWDIO` | STM32 SWDIO |
| 3 | `SWCLK` | STM32 SWCLK |
| 4 | `GND` | 地 |
| 其他 | `NRST` / `UART_TX` / `UART_RX` / `GND` | 调试串口与复位，按空间预留 1×6 或 1×8 排针 |

## 3. 电源域与关键网络

| 网络 | 来源 | 电压/电流 | 保护/去耦要求 |
|---|---|---|---|
| `PORT_VCC` | RJ45 pin4/5 | 20V 标称，18–22V 工程窗 | SMBJ24A；输入电容 ≤10µF/50V + 100nF；无热插拔 |
| `20V_PROTECTED` | TVS 后/保险丝后 | 20V | 所有负载器件 ≥50V 耐压；供 LDO、Buck 输入、IR 支路 |
| `3V3_MCU` | 50V LDO | 3.3V，稳态 <50mA | 带散热焊盘 LDO；输入 4.75–5.25V 台架时仍稳压；去耦 10µF+100nF/每颗 IC |
| `5V_CM0` | 20V→5V Buck | **5.00V ±3%（4.85–5.15V）**，峰值 ≥3A | OVP ≤5.25V；软启动 5–10ms；Buck EN 15.5–16.5V 开/13.5–14.5V 关；输出电容/去耦按 CM0 官方参考 |
| `3V3_SENSOR` | 独立 LDO from 5V_CM0 | 3.3V / ≥0.5A | 只供 LT-9281；不接 3V3_MCU；输入/输出去耦靠近 FPC |
| `20V_IR` | PORT_VCC 经 0.5A 保险丝/PTC | 20V | 大容量 880µF 只在 IR 板 TPS26625 之后；相机板入口不得接大电容 |
| `CHASSIS_GND` | RJ45 屏蔽壳/机壳 | — | 与 GND 单点 0Ω/RC，待 EMC 台架定 |
| `USB_VBUS` | USB-C | 5V | 与 5V_CM0 双向阻断；不向 PORT_VCC/20V_IR 反灌 |

## 4. 控制/通信网络

| 网络 | 端点 | 说明 |
|---|---|---|
| `UART_MCU_TX / UART_MCU_RX` | STM32G030 USART? | 8 MBaud/8N2，8N2 帧格式按源码；引脚 Phase 0 核对 |
| `UART_CM0_TX / UART_CM0_RX` | CM0 PL011 | 8 MBaud；CM0 断电时不得被 3V3_MCU 反灌 |
| `THVD_RO / THVD_DI` | THVD1452 ↔ STM32/MUX | RX 常送 STM32；TX 经 MUX 选择 MCU/CM0 |
| `UART_MUX_SEL` | STM32 GPIO | 选择 MCU_TX 或 CM0_TX；上电默认态必须确定，建议默认 CM0 断开 |
| `5V_CM0_PG` | 电源监控/使能 | 5V_CM0 建立后才允许释放 CM0 侧 I²C/UART/FSIN/STROBE 隔离；5V 未建立前全部高阻/断开 |
| `I2C_SCL / I2C_SDA` | CM0↔STM32 | 地址 0x3E；上拉只接 3V3_MCU（经隔离后）；CM0 断电不反灌 |
| `FSIN` | STM32/CM0? → LT-9281 | 电平转换焊盘；默认 0Ω 直通/分压可选；实际驱动源按源码确认 |
| `STROBE_SENSOR` | LT-9281 → 电平兼容 → STM32/IR | 1.8/2.8/3.3V 兼容；预留比较器/电平转换焊盘 |
| `IR_STROBE` | STM32 或传感器（0Ω/跳线选择）→ J4.3 | 3.3V，IR 板单稳态 ≤0.5ms |
| `EN_DBG` | STM32 GPIO → J4.4 | 3.3V 有效，低电流调试 |
| `nRPIBOOT` | 按键/跳线 → CM0 | 刷机；上拉/按键极性按官方 IO 板 |
| `GLOBAL_EN` | CM0 pin62 | 内部 10k 上拉到 5V；5V 上升后 GLOBAL_EN 上升；如需 STM32 控制，用开漏并确保 5V_CM0 未建立时不拉低/不反灌 |
| `RUN_PG` | CM0 pin61 | 内部 10k 上拉到 CM0_3.3V；可经 220Ω 强制低复位；预留测试点 |
| `GPIO_VREF` | CM0 pin120 | 必须接 CM0_3.3V（pin41/119），不能悬空或接地 |
| `SD_VREF` | CM0 pin122 | CM0 Lite 必须接 CM0_3.3V；用于 SD 卡 3.3V I/O |
| `CM0_3V3 / CM0_1V8` | CM0 输出 | 总负载 ≤600mA；测试点，不向外取大电流 |

## 5. 测试点/可测性（原理图阶段预留）

- 电源：`PORT_VCC`、`20V_PROTECTED`、`3V3_MCU`、`5V_CM0`、`3V3_SENSOR`、`20V_IR`、`USB_VBUS`、`CHASSIS_GND` 对 `GND`。
- 控制：`THVD_RO`、`THVD_DI`、`UART_MUX_SEL`、`IR_STROBE`、`FSIN`、`STROBE_SENSOR`、`nRPIBOOT`、`GLOBAL_EN`、`I2C_SCL/SDA`。
- 关键热/电流测点：LDO 输入/输出、Buck 输入/输出、IR 支路入口；预留 0Ω/跳线断点便于串入电流表。
- 机械：H1–H4 安装孔、Mark 点、板名丝印、20V/NOT PoE 警告。

## 6. 原理图阶段禁止/待确认

- 禁止把 `3V3_SENSOR` 接到 `3V3_MCU`；
- 禁止把 `5V_CM0` 直接接到 Hub 5V（不存在）或未阻断 USB VBUS；
- 禁止让 `3V3_MCU` 经 I²C/UART/GPIO 给未上电 CM0 反灌；
- 禁止在 `20V` 入口放大容量电容或省略 IR 板本地预充；
- 禁止把 `CAM_RX` 终端电阻放到相机发送端或两端重复；终端值待台架；
- 禁止在 `5V_CM0` 未建立时给 CM0 的 I²C/UART/GPIO 任何引脚加电；
- 禁止把 `GPIO_VREF` pin120 悬空或接地；必须接 `CM0_3.3V`；
- 禁止把 `SD_VREF` pin122 悬空或接地；CM0 Lite 必须接 `CM0_3.3V`；
- 禁止宣称热插拔；所有上电/测试文档写“先接线、后上电”。
