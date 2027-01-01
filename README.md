# MotraCAM-CARRIER-V1.2

MotraCAM 相机载板（90 × 80 mm，4 层，RP/EDATEC CM0 相机 + USB-C + RS-422 + microSD + 20V/5V 电源链路）硬件设计仓库。

**状态：routed_polish 终审通过，已满足打样放行条件。** DRC 0 违规 / 0 未连接 / 0 原理图一致性差异；出 Gerber 打样前仍需闭环 4 项外部/结构确认（见下）。

发布包：[Release v1.2.0](https://github.com/eelunvx/MotraCAM-CARRIER-V1.2/releases/tag/v1.2.0)

## 最终指标（routed_polish）

- 板框 90 × 80 mm，4 层；142 个封装全部 F.Cu（单面贴装），坐标/旋转与布局冻结版 opt6 一致。
- 走线 **3632 段**（F.Cu 2151 / B.Cu 1481），过孔 **653 个**（0.60 / 0.30 mm），总长 **4390.3 mm**；via-in-pad = 0；最小线宽 0.15 mm。
- 叠层：嘉立创 **JLC04161H-3313**（4 层、1.6 mm、外层 1 oz / 内层 0.5 oz，不升铜厚）。
- 表面处理：**LF-HASL**（job.gbrjob 已设置；下单可选 ENIG）。
- 内层：In1.Cu 整面 GND；In2.Cu 为 5V_BUCK 与 5V_CM0 两个电源区（5V_CM0 含左上 x=0.3–8.8、y=18.0–20.5 半岛，CSI_CK 不再跨分割）。
- 关键模拟反馈 COMP_BUCK / COMP_RC / FB_5V 全部 F.Cu 单层直连、0 过孔。

## SI/PI 与收尾整改结果

| 项目 | 结果 |
|---|---|
| SW_BUCK | 全部收回 F.Cu，0 过孔，19.16 mm，线宽 0.40 / 0.50 mm（原 26.12 mm、含 8.5 mm B.Cu + 2 过孔） |
| CSI_D2_P / N | 56.99 / 57.00 mm，Δ = 0.01 mm，过孔 4 / 4（原 Δ11.92 mm、4 / 2） |
| CSI_CK 跨分割 | In2.Cu 重构 5V_CM0 半岛 + 5V_BUCK 左边界收至 x=9.4，CK 底层走线全程位于连续 5V_CM0 铜皮上方 |
| USB_DP / DN | 32.90 / 32.88 mm，Δ = 0.025 mm，过孔 4 / 4（原 Δ3.62 mm） |
| 20V_PROTECTED | 0.35–0.60 mm（无 0.30 mm 段；0.60 占 68.2 mm、0.50 占 19.6 mm、0.40 占 21.8 mm） |
| 20V_IR / PORT_VCC_FUSED | 0.35–0.50 mm |
| PORT_VCC_RAW | 主干 0.35–0.50 mm；仅引脚扇出区保留 6 短段 0.25 mm（共 9.4 mm） |
| 5V_BUCK | L1.2 → C6/C8 新增 F.Cu 0.80 mm 直连；过孔引线 0.50 mm；长竖段 0.40 mm |
| 丝印 | 底部板名 `MotraCAM-CARRIER-V1.2` 1.0 mm 高、单行清晰、无叠字/无压焊盘 |
| DFM 预检 | 铜到板边最小 0.50 mm；最密 SMD 焊盘边距 0.20 mm；过孔环宽 0.15 mm；PTH 676 / NPTH 8，均满足嘉立创标准 4 层工艺 |

## 出 Gerber 前仍需确认的 4 项外部/结构项

1. **CM0 2-lane CSI 映射**：当前按 D1+D2 布线，需确认官方模块/设备树不是 D0+D1。
2. **J1（1.0 mm FPC15）触点朝向**：上接还是下接。
3. **J6（CTRL5）** 最终连接器型号与针序。
4. **J5（microSD）与 L1 的 0.28 mm 装配间隙**、插卡方向与高度是否干涉。

下单备注：JLC04161H-3313 叠层；LF-HASL 或 ENIG；阻抗要求 USB 差分 90 Ω、RS-422 与 CSI 差分 100 Ω。

## 仓库内容

- `kicad/V1.2/`：最终 KiCad 9 工程（建议直接打开 `MotraCAM-CARRIER-V1.2.kicad_pcb` / `.kicad_pro`）。
- `kicad/` 其余文件：V1.1 阶段性工程（历史基线，不投板）。
- `lib/`：MotraCAM 符号库与封装库（`kicad/V1.2/*-lib-table` 使用相对路径引用）。
- `docs/`：接口冻结、原理图架构、电源树、布局评审等设计文档。
- `output/review_v12_routed/`：最终审核包内容（DRC 报告、渲染图、坐标/网表、DFM 预检、制造文件）。
- `scripts/`：布局/布线/整改/检查/导出脚本（依赖 chroot 内 `/work` 挂载与 KiCad 9 pcbnew，仅作过程复现参考）。
- `reference/`：CM0 官方数据手册与引脚表（只读参考资料）。

最终审核说明见 `output/review_v12_routed/评审说明-V1.2整板布线终审.md`；DFM 与下单参数见 `output/review_v12_routed/DFM预检与制造备注.md` 与 `output/review_v12_routed/manufacturing/制造备注-下单参数.txt`。

## 许可与使用

自有硬件设计，未声明开源许可；如需引用请联系仓库所有者。参考的第三方数据手册与开源封装/符号库遵循各自原始许可。
