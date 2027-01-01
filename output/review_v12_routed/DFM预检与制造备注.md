# MotraCAM-CARRIER-V1.2 制前 DFM 预检与制造备注

日期：2027-01-01（本机时间）
依据：最终版 `kicad/V1.2/MotraCAM-CARRIER-V1.2.kicad_pcb`（SHA256 前缀 见包内 SHA256SUMS）、KiCad 9.0.9 DRC、导出 Gerber/钻孔。

## 1. 预检结论

**未发现会阻塞嘉立创标准 4 层工艺的 DFM 问题。** 所有项目均在常规能力范围内；无需修改板框或加价工艺（阻抗控制与叠层按指定型号下单即可）。

## 2. 量化检查结果

| 检查项 | 实测值 | 规则/工艺要求 | 结论 |
|---|---:|---|---|
| 板框尺寸 | 90 × 80 mm（Edge.Cuts 外沿 90.1 × 80.1 含线宽） | 按设计 | OK |
| 铜到板边最小距离 | **0.50 mm**（F.Cu 51.2–51.8, y=0.5 的 3V3_MCU 过孔） | 板内规则 ≥0.50 mm；嘉立创常规 ≥0.30 mm | OK |
| 最小走线宽度 | **0.15 mm** | 板内规则 0.15 mm；嘉立创 1 oz 外层常规 ≥0.127 mm | OK |
| 最小线距（DRC 实测规则） | 0.15 mm（DRC 0 clearance 违规） | 板内规则 0.15 mm | OK |
| 过孔 | 全部 **0.60 / 0.30 mm**，共 653 个；最小环宽 **0.15 mm** | 嘉立创常规过孔 ≥0.30/0.20、环宽 ≥0.13 mm | OK |
| PTH 钻孔 | 676 孔（0.30×653、0.60 槽×4、0.65×5、0.89×8、1.00×4、1.57×2） | 常规机械钻孔 | OK |
| NPTH 钻孔 | 8 孔（0.65×2、3.20×4、3.25×2） | 安装孔/定位孔 | OK |
| 最密 SMD 焊盘边距 | **0.20 mm**（J2 USB-C 16P 相邻焊盘；U1 QFN 为 0.22 mm） | 常规阻焊桥 ≥0.10 mm | OK，阻焊桥可保留 |
| 表面处理（job） | LF-HASL（无铅喷锡） | 下单可选 LF-HASL 或 ENIG | OK |
| 叠层 | 4 层 1.6 mm，外层 1 oz / 内层 0.5 oz | JLC04161H-3313 默认 | OK，未升铜厚 |
| 封装/贴装面 | 142 个封装全部在 F.Cu | — | 单面贴装 |
| 过孔在焊盘内 | 0 | 板内规则禁止 | OK |

## 3. 需在下单备注/结构确认中保留的事项

1. **叠层型号**：JLC04161H-3313（4 层、1.6 mm、外层 1 oz、内层 0.5 oz）。
2. **阻抗控制**：USB 差分 90 Ω；RS-422 与 CSI 差分 100 Ω；请板厂按该叠层确认成品线宽/间距；工程文件走线宽度为 0.15 mm（USB/CSI/RS-422 差分对）。
3. **表面处理**：默认按成本选 LF-HASL；如需沉金改 ENIG（成本更高）。
4. **板名丝印**：F.Silkscreen 底部 `MotraCAM-CARRIER-V1.2` 单行 1.0 mm 高，已远离焊盘与板边。
5. **外部结构仍待确认（不影响 Gerber 生成，但影响装配）**：
   - J5 与 L1 的 0.28 mm 间隙、microSD 插卡方向和高度；
   - CM0 2-lane CSI 映射：当前 D1+D2，需确认是否 D0+D1；
   - J1 FPC15 上接/下接；
   - J6 CTRL5 型号与针序。
6. **测试点**：TP1–TP35 未贴片，已从 positions_routed.csv 与 BOM 剔除；H1–H4 安装孔同样剔除。

## 4. 制造文件一致性

- Gerber 11 个文件：F.Cu、GND（In1）、PWR（In2）、B.Cu、F.Paste、B.Paste、F.Silkscreen、B.Silkscreen、F.Mask、B.Mask、Edge.Cuts，加 job.gbrjob。
- 钻孔：PTH 676 孔、NPTH 8 孔，与位置/封装统计一致。
- 贴片坐标：positions_routed.csv 103 行；BOM 126 行 / 138 颗。
- DRC：violations=0、schematic_parity=0、unconnected_items=0（KiCad 9.0.9）。
