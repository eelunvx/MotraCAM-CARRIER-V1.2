# MotraCAM-CARRIER-V1.2 整板布线评审包（SI/PI 整改 + 收尾完善版，90×80 mm）

本包是 opt6 冻结布局后的**整板布线完成版 + SI/PI P0 整改 + 收尾完善版**：布局/封装坐标完全沿用 opt6，完成走线、In1/In2 电源分区，并修正 SW_BUCK、CSI_D2 等长、CSI_CK 跨分割、20V/5V 功率线宽、USB 等长、残存功率细段加粗、板名丝印及制造设置，供最终放行审核。

请按以下顺序看：

1. **《评审说明-V1.2整板布线终审.md》**：SI/PI 整改、功率线宽分布、USB 等长、丝印与 DFM 结论、终审关注项。
2. **review/routed_full.png**（及 `.svg`）：整板 F.Cu + B.Cu 布线渲染。
3. **review/routed_in1.png / routed_in2.png**：In1 整面 GND 与 In2 5V_BUCK / 5V_CM0 分区渲染。
4. **review/zoom_u1_power.png / zoom_u3_ilm.png / zoom_u14_mcu.png**：U1/SW、U3/ILM、U14 重点区域放大。
5. **review/DRC报告.json**：KiCad DRC 原始报告；violations=0、schematic_parity=0、unconnected_items=0。
6. **review/DFM预检与制造备注.md** 与 `manufacturing/制造备注-下单参数.txt`：制前 DFM 数据与下单参数。
7. **review/positions_all.csv / pin_netlist.csv**：142 封装与 531 引脚坐标/网络（布局与 opt6 一致）。
8. **kicad/V1.2/**：KiCad 9 工程，打开 `kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb`。
9. **lib/**：相对路径依赖的 MotraCAM 符号库/封装库，请保持目录结构。
10. **manufacturing/**：最终 Gerber（11 文件含 job）、PTH/NPTH 钻孔、钻孔报告/图、贴片坐标、BOM、下单备注。

## 本轮核心结果

- 布局：142 封装全部 F.Cu，坐标/旋转与 opt6 完全一致。
- 布线：**3632 段走线 / 653 过孔**，总长 4390.3 mm；**0 未连接、0 DRC 违规、0 原理图一致性差异**。
- 三项 P0：SW_BUCK 全 F.Cu 0 过孔 19.16 mm；CSI_D2 Δ0.01 mm 且 4/4 过孔；CSI_CK 不再跨 In2 分割（5V_CM0 半岛 + 5V_BUCK 收边）。
- 收尾完善：
  - **USB_DP 32.90 mm / USB_DN 32.88 mm，差 0.025 mm**（原 3.62 mm），过孔 4/4；
  - **20V_PROTECTED 无 0.30 mm 段，最小 0.35 mm**（0.60 占 68.2 mm、0.50 占 19.6 mm、0.40 占 21.8 mm）；20V_IR / PORT_VCC_FUSED 最小 0.35 mm；PORT_VCC_RAW 仅余 6 段 0.25 mm（共 9.4 mm 引脚扇出区）；
  - 板名丝印改 1.0 mm 高并移至 (55, 77.0)，渲染清晰无重影/无压焊盘；
  - job 表面处理改 LF-HASL、Revision V1.2，并完成 DFM 预检。
- 仍为 P1/外部项：CAM_TX/RX 差约 4.9 mm（RS-422 低速未补偿）；CSI_CK/D1 过孔仍 8/8；4 项外部确认（J5-L1 间隙与插卡方向、CM0 CSI D0+D1 vs D1+D2、J1 上下接、J6 CTRL5 针序）需打样前闭环。
