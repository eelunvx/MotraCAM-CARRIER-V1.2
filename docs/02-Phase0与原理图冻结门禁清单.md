# CAM-CARRIER Phase 0 与原理图冻结门禁清单

日期：2026-12-29  
原则：**Phase 0 未通过，不冻结原理图；关键器件/结构/反灌拓扑未核实，不进入 PCB 布局。**

## A. Phase 0 软件栈（CM0 官方 IO 板，Go/No-Go）

- [ ] piCore 16.x 启动到用户态，确认 CM0000000/RP3A0 设备树存在且无内核 panic
- [ ] `bcm2835-unicam` / V4L2 识别 LT-9281-V2.0（OV9281，I²C 0x3E）
- [ ] `1280×800@120fps` 连续出图，记录帧率/丢帧/错误日志
- [ ] QPU 邮箱 / `vcgencmd` / `mmal` blob 检测可用，QPU 光点检测链路跑通
- [ ] PL011 UART 8MBaud、8N2，5m Cat5e + RS-422 台架 0 误码
- [ ] UART `PACKET_SOF` 同步，FSIN 时序与相机曝光对齐
- [ ] `gpiod` 线号映射与 `camera_mcu` / `config_impl.h` REV_1_0+ 一致
- [ ] OTP 硬件描述串、BOOT0 option bytes、nRPIBOOT 刷机路径走通
- [ ] USB 枚举/CM0 刷机链路走通

## B. 硬件/结构实物核对

- [ ] LT-9281-V2.0 15-pin FPC：pin1 位置、上接/下接、线序、3V3 引脚、2-lane CSI 映射
- [ ] FSIN/STROBE 实际电平（1.8V/2.8V/3.3V）与 IR_STROBE 极性/脉宽
- [ ] EDATEC CM0 官方 IO 板 KiCad 参考已取得并核对 5V/去耦/nRPIBOOT/USB/GLOBAL_EN/TF
- [ ] CM0 5V 输入上限 5.25V、GLOBAL_EN 内部 10k 上拉、CM0_3.3V/1.8V 总 600mA 限制确认
- [ ] 板框/安装孔/光轴/连接器朝向：65×65 工作假设 vs 55×55/60×50；IR-RING 55×55 堆叠确认
- [ ] RJ45、USB-C、15-pin FPC、IR 4-pin 连接器 3D 模型与板边净空检查
- [ ] Hub place21 端口 0.5A 热/压降与冷启动实测数据回填

## C. 关键器件选型（必须先有 MPN/LCSC 与封装）

- [ ] 入口 TVS：SMBJ24A，钳位/功率与 50V 后级匹配
- [ ] `3V3_MCU` LDO：≥50V、带散热焊盘、4.75V 输入仍稳 3.3V，θJA/热过孔满足 0.67–0.84W
- [ ] `20V→5V` Buck：5.00V±3%、峰值 ≥3A、软启动 5–10ms、OVP ≤5.25V、输入电容 ≤10µF/50V
- [ ] `3V3_SENSOR` LDO：3.3V/≥0.5A，从 5V_CM0 派生
- [ ] USB VBUS/5V_CM0 双向阻断：理想二极管/电源 MUX/负载开关，压降与反向漏电核实
- [ ] UART MUX：≥8MBaud、断电保护/partial power-down，切换控制脚定义
- [ ] I²C 隔离/总线开关：0x3E、上拉只接 3V3_MCU、CM0 断电不反灌
- [ ] THVD1452D：VCC 3.3V、DE/RE 上下拉、100–120Ω 终端兼容焊盘
- [ ] IR 侧：TPS26625（250mA 预充限流）、TPS922055、SFH 4715AS A01、880µF/50V 位置在 IR 板
- [ ] CM0、TF 卡座、USB-C、RJ45、FPC、IR 4-pin 连接器封装与供应链核实

## D. 原理图冻结前必须写死的结论

- [ ] 5V-only 仅外部台架，Hub place21 不提供 5V；相机正常工况仅 20V
- [ ] 端口验收按 Hub place21 0.60A 标称/0.57A 保守下限、0.5A 首板测试；不再写 24k/30k
- [ ] 20V 到相机端 15.5–16.5V 开启/13.5–14.5V 关断、20–50ms 延时
- [ ] 相机不承诺带电热插拔；冻结为仅冷插拔，先接线后上电；丝印/上电单/测试流程禁止带电插拔
- [ ] 所有 20V 侧器件按 TVS 后 ≥50V 选型；Buck 输入电容 ≤10µF/50V
- [ ] `5V_CM0=5.00V±3%`、OVP≤5.25V；禁止 5.30V 直通
- [ ] 终端电阻仅在接收端，相机 pin1/2 放；值待 100/120Ω 台架定稿
- [ ] IR-RING 4-pin 定义、IR_STROBE 单稳态 ≤0.5ms、EN_DBG 低电流调试
- [ ] 板框与连接器位置冻结后，再开始原理图符号/封装入库

---

> **2026-12-30 状态同步**：以 `docs/07-PCB当前状态与剩余阻塞-2026-12-30.md` 与 `docs/03-CAM-CARRIER-原理图架构与网络清单.md` 为准。当前工作板 `kicad/MotraCAM-CARRIER-V1.1.kicad_pcb`（stage75l）：板框 80×80 mm；4 层 1.6 mm，嘉立创 JLC04161H-3313，外层 1 oz / 内层 0.5 oz；优先 F.Cu 单面贴装。J1 已由旧 0.5 mm 占位封装改为 15-pin 1.0 mm pitch 候选封装（`LT9281_FPC15_1.0mm_CANDIDATE`，源 KiCad 官方 `Molex_200528-0150_1x15-1MP_P1.00mm_Horizontal`，位于 (3.95,17.8) rot90、开口朝左板边），但 J1 实物接触面/上接下接/pin1 对向仍待确认，**候选封装未冻结**。当前 DRC 2 项（仅 J5 Pad11 CHASSIS_GND 两条历史预期 `copper_edge_clearance`）；unconnected 51 项，与 stage73 基线逐网络一致；`J1.3 I2C_SCL_CM0` 未连通为基线已有项。仍非 GO、不投板；J6 CTRL5 针序、J5 结构件、J1 官方 STEP 模型与最终 BOM/制造冻结仍为硬阻塞。本文中早期“板框 65×65/55×55、J1/J6 封装待确认”等表述均为历史记录，以同步状态为准。
