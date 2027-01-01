# Changelog

## v1.2.0 — 2026-12-31

首个 routed_polish 审签通过版本（90 × 80 mm，4 层）。

### 审签状态

- KiCad 9.0.9 DRC：violations=0、schematic_parity=0、unconnected_items=0。
- 3624 → 3632 段走线（收尾 USB 折返 8 段），653 个过孔，总长 4390.3 mm；via-in-pad=0；最小线宽 0.15 mm。
- 布局冻结：142 个封装全部 F.Cu，坐标/旋转与 opt6 一致。

### P0 / P1 整改

- SW_BUCK 全部回 F.Cu：0 过孔、19.16 mm、0.40/0.50 mm。
- CSI_D2 等长：56.99 / 57.00 mm（Δ0.01，原 11.92），过孔 4/4 对称。
- CSI_CK 跨分割消除：In2.Cu 增加 5V_CM0 左上 0.3–8.8 × 18.0–20.5 mm 半岛，5V_BUCK 左边界收至 x=9.4；CK 底层全程在连续 5V_CM0 上。
- 5V_BUCK：L1.2→C6/C8 新增 F.Cu 0.80 mm 直连，过孔引线 0.50 mm，长竖段 0.40 mm。
- 20V_PROTECTED / 20V_IR / PORT_VCC 收尾加粗：113 段；20V_PROTECTED 无 0.30 mm 段（最小 0.35 mm）；PORT_VCC_RAW 仅 6 段 0.25 mm 引脚扇出保留。
- USB_DP / DN 等长：32.90 / 32.88 mm（Δ0.025，原 3.62），过孔 4/4。
- 底部板名丝印：1.0 mm 高，中心 (55, 77.0)，无叠字/无压焊盘。
- job.gbrjob：Finish 改 LF-HASL，Revision V1.2；Gerber/钻孔/坐标/BOM/DFM 预检同步。

### 仍保留项

- CAM_TX_P/N Δ4.97 mm、CAM_RX_P/N Δ4.83 mm（RS-422 低速，可接受）。
- CSI_CK/D1 过孔 8/8（跨 20V 主干与 CSI 束必需，P1 保留）。
- 4 项外部/结构确认待打样前闭环：CM0 CSI 映射（当前 D1+D2）、J1 FPC15 上下接、J6 CTRL5 型号针序、J5-L1 0.28 mm 间隙与插卡方向。
