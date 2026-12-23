# HW-Lab Hardware Laboratory

硬件实验室项目目录，包含各类硬件设计项目。

## 目录结构

```
hw-lab/
├── circuit/              # 电路设计项目
│   ├── simple/           # 简单 LED 电路示例
│   └── wifi-controller/  # WiFi 控制器 (ESP32)
```

## ESP32 相关资源

### 官方 SDK 与工具链

| 项目 | 链接 | 说明 |
|------|------|------|
| **ESP-IDF** | <https://github.com/espressif/esp-idf.git> | Espressif 官方 IoT 开发框架，支持 ESP32/ESP32-S2/S3/C3 等 |
| **ESP-Home** | <https://github.com/esphome/esphome.git> | 基于 ESPHome 的智能家居固件框架，YAML 配置零代码开发 |
| **ESP-HAL** | <https://github.com/esp-rs/esp-hal.git> | Rust 生态的 ESP32 硬件抽象层 (HAL)，支持 no_std 开发 |

### 相关工具

| 工具 | 安装方式 | 说明 |
|------|----------|------|
| **espflash** | `nix-shell -p espflash` / `cargo install espflash` | ESP32 固件烧录工具 (Rust) |
| **cargo-espmonitor** | `nix-shell -p cargo-espmonitor` | ESP 串口监控工具 |
| **esp-idf-size** | `pip install esp-idf-size` | 固件大小分析工具 |

### 快速开始 ESP-IDF

```bash
# 官方方式安装
git clone --recursive https://github.com/espressif/esp-idf.git
cd esp-idf
./install.sh esp32
. ./export.sh

# 创建新项目
idf.py create-project my_project
cd my_project
idf.py build flash monitor
```

### Docker 方式 (推荐 CI/CD)

```bash
# 使用官方 Docker 镜像
docker run --rm -v $PWD:/project -w /project espressif/idf:latest idf.py build
```

### Rust 生态开发

```bash
# 安装 Rust ESP 工具链
cargo install espflash espmonitor
rustup target add xtensa-esp32-espidf

# 使用 esp-hal 开发
# 参考: https://github.com/esp-rs/esp-hal
```

---

## WiFi Controller 项目

位于 `circuit/wifi-controller/`，包含完整的 ESP32 WiFi 控制器设计：

- ✅ 原理图设计 (ERC 验证通过)
- ✅ PCB 布局 (DRC 验证通过)
- ✅ 导出文件: PDF, SVG, STEP 3D 模型
- ✅ ERC/DRC 验证报告

### 主要元件

| 元件 | 型号 | 用途 |
|------|------|------|
| MCU | ESP32-WROOM-32 | WiFi + Bluetooth 双核处理器 |
| 稳压器 | AMS1117-3.3 | 5V 转 3.3V LDO |
| USB-UART | CH340 | 固件烧录与调试 |
| 指示灯 | LED × 2 | 电源/状态指示 |

---

*最后更新: 2026-12-23*