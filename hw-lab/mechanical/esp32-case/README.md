# ESP32-S3 开发板保护壳（ESP32-S3-DevKitC-1 类）

用 FreeCAD 1.1.3 + `freecad-mcp`（MCP RPC）参数化建模的两件式外壳：**底座 base + 卡扣式盖子 lid**，
无螺丝（盖子自带压配止口压在腔体内壁上）。全部尺寸单位 mm，原点在板中心，Z=0 为底座底面。

## 文件

| 文件 | 说明 |
|---|---|
| `esp32s3_case.FCStd` | FreeCAD 工程（Part 参数化对象树：Base / Lid 两个成品实体 + 中间布尔对象，改 Box 尺寸即可改壳） |
| `esp32s3_case.step` | 中性格式（base + lid 两个 solid） |
| `base.stl` / `lid.stl` | 直接送切片软件（已按 0.05mm 线性公差网格化） |
| `build_case.py` | 参数化生成脚本（源真），改 `PARAMS` 后重新执行即可重建整个工程 |
| `docs/preview_iso.png` `preview_top.png` `preview_usb_end.png` | FreeCAD 等轴 / 俯视 / USB 端视图截图 |

重新生成（FreeCAD 内或通过 freecad-mcp 的 `execute_code`）：

```python
exec(compile(open('/home/he/ai/hw-lab/mechanical/esp32-case/build_case.py').read(),
             'build_case.py', 'exec'))
```

## 板子假定

| 项 | 值 |
|---|---|
| 板框 | 63.0 × 25.5 mm（PCB 厚 1.6 mm） |
| 型号 | ESP32-S3-DevKitC-1 类（+X 端双 USB-C 连接器，-X 端 WROOM 模组天线，中前部 BOOT/RESET/RGB LED） |
| 排针 | 2×22 2.54 mm 沿两条长边（**壳内按未焊排针/向上短排针设计**，见下） |

## 主要尺寸

| 项 | 值 (mm) |
|---|---|
| 外形 | 69.0 × 31.5 × 15.6（底座 13.2 + 盖 2.4） |
| 内腔 | 64.2 × 26.7（单边间隙 0.6） |
| 壁厚 / 底板 | 2.4 / 2.0 |
| PCB 落座面 Z | 6.0（底部中心筋 + 4 个角垫 4.0 高，给板下 2.54 排针留空间） |
| PCB 顶面 Z | 7.6 |
| 盖内底面 Z | 13.2（板顶到盖内底面 5.6；止口环处 4.1） |
| 止口环（tongue） | 厚 1.6，高 1.5，外侧单边间隙 0.15（压配） |

## 接口开孔 / 预留

| 位置 | 尺寸 | 说明 |
|---|---|---|
| +X 端壁 USB-C 槽（`Cut_USB_Slot`） | 20.0(W) × 4.4(H)，Z 6.8–11.2 | 贯穿端壁，覆盖两个 USB-C 座子（Y ±10） |
| 盖 · 控制窗口（`Cut_Ctrl_Window`） | X 10…24 × Y ±8 | 覆盖 BOOT / RESET 按键 + RGB LED 区域；因各版本按键位置略有差异，用整窗保证可按下且不猜孔位 |
| 盖 · 天线窗口（`Cut_Ant_Window`） | X −30…−20 × Y ±9 | WROOM 天线区域开窗，避免塑料遮挡 RF |
| 盖 · 散热槽 ×3（`Cut_Vent_1..3`） | 12.0 × 2.0，Y = −4 / 0 / +4 | 模组上方散热 |

## 装配与打印

- 底座底面朝下打印，盖子翻面（外表面朝下）打印：止口环是竖直薄壁，无支撑；
- 唯一需要留意的是 +X 端壁 USB 槽上方的 20 × 1.8 mm 横梁桥接，PLA/PETG 一般可桥，想漂亮可开支撑；
- 盖子靠止口 0.15 mm 单边间隙压配；若个体打印机偏紧/偏松，改 `PARAMS["tongue_clear"]`（0.10…0.25）重生成；
- 板子放在中心筋 + 4 角垫上，四周 0.6 mm 间隙，盖合后不外露焊点；
- 若你的板子沿长边焊了 2.54 mm 长排针（向下或向上 8.5 mm），需要加大 `PARAMS["rail_h"]` / `PARAMS["headroom"]` 后重生成。

## 已做几何校验（freecad-mcp `execute_code`）

- Base / Lid 均为 **1 个有效 solid**（`isValid()=True`，solids=1），体积 10538.2 / 4492.1 mm³
- Base 与 Lid 干涉体积 = **0.0000 mm³**
- PCB 实体（63×25.5×1.6 @ Z6.0）与 Base / Lid 干涉 = **0.0000 mm³**
- 器件包络（板面以上 5.6 mm 满板框）与 Base 干涉 0；与 Lid 的 297.4 mm³ 仅来自止口环伸入板边角区（止口底 Z=11.7，即板面以上 4.1 mm 才向下卡），非干涉错误
- USB 槽、控制窗口、天线窗口探针实体干涉均为 0（孔确实贯通）

## 待确认（可一键改参重生成）

1. 板子实测尺寸（默认 63.0 × 25.5）——若你的板是 44pin 通用版（约 68 × 28）或 DevKitM-1（25.4 × 54），改 `board_L/board_W`；
2. 两个 USB-C 座的实测 Y 偏移与厚度——默认按 20 mm 整窗覆盖；
3. 是否需要螺丝柱（当前为纯压配盖；要在四角加 M2 自攻柱需把外形再放大 ~12 mm）；
4. 是否需要把按键窗口改成两个 ø5 圆孔（需要按键中心坐标）。
