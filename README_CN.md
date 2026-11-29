<div align="center">

# `sci-paper-figure`

**顶刊出版级、零 AI 味科研论文插图引擎 & Agent Skill**

*Illustrator 可编辑矢量 SVG · 真矢量 PDF · 3D Phong 混合渲染器 · 61 个芯片/网络复用模块 · 11 维防 AI 味质检器*

[![Version](https://img.shields.io/badge/version-v3.1.0-1B3B5A.svg)](./CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-1D6F6C.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-2B5B84.svg)](./pyproject.toml)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-SKILL.md-B47B1B.svg)](./SKILL.md)
[![Modules](https://img.shields.io/badge/Canonical_Modules-61-C24E2D.svg)](./scripts/canonical_modules.py)

[English](./README.md) | **简体中文**

</div>

---

`sci-paper-figure` 是一套面向 *Nature*、*Nature Electronics/Photonics*、*Science*、*IEEE TPAMI*、*ICLR*、*ISSCC*、*JSSC* 与 *IEEE TIM* 的**出版级科研插图代码化引擎与 AI Agent Skill**，同时覆盖 **Fig. 1 芯片/系统/网络总览架构图** 与 **多子图定量数据图**。

与直接用图像生成模型“抽卡”（字迹乱码、暗黑荧光霓虹、无法二次编辑、PPT 套框味重）不同，本项目全部采用 **毫米级确定性 Python/SVG + 顶刊风格 Matplotlib + 无伪影等轴测 3D Phong 混合渲染**，设计法则提炼自 **1,590 幅真实顶刊插图定量取证**、**120 幅 VLM 美术总监深度拆解** 与 **78 篇严格零偷看盲绘对抗训练**（含 NVIDIA A100 `OpenCLIP ViT-L-14 + DINOv2-Large + Qwen2.5-VL-7B` 感知校准）。

---

## 视觉效果实拍（100% 纯 Python 代码原生生成）

> 以下全部展示图均由本仓库代码从零生成，**不包含任何第三方期刊受版权保护的原图**。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./assets/gallery/chip_cqd_roic_hero.png" alt="单片集成 CQD-on-CMOS 成像芯片"/>
      <br/><sub><b>顶通栏 3D Phong 单片 PbS CQD + CMOS ROIC 成像芯片</b>（<i>Nature Electronics</i> 风格 · 94/100 PASS）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./assets/gallery/chip_dualfin_qd_hero.png" alt="300mm CMOS 双鳍硅量子点芯片"/>
      <br/><sub><b>左通高 Hero + 3D 双鳍 7 栅 CMOS 量子点芯片</b>（<i>Nature Electronics</i> 风格 · 100/100 PASS）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./assets/gallery/net_sa2va_mllm_sam2.png" alt="Sa2VA MLLM+SAM2 网络架构"/>
      <br/><sub><b>全景 3D 特征金字塔 + 分块 FlashAttention + SAM-2 FPN</b>（<i>IEEE TPAMI</i> 风格 · 94/100 PASS）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./assets/gallery/chip_memristor_mosaic.png" alt="全模拟忆阻器储层计算芯片 5 面板马赛克"/>
      <br/><sub><b>Nature 5 面板非对称马赛克 · 全模拟忆阻器储层计算</b>（<i>Nature Electronics</i> 风格 · 94/100 PASS）</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="./assets/gallery/net_mamba_operator.png" alt="Adaptive Mamba Neural Operator"/>
      <br/><sub><b>顶通栏 Mamba 状态空间神经算子 + Pareto 效率气泡图</b>（<i>ICLR</i> 风格 · 94/100 PASS）</sub>
    </td>
    <td width="50%" align="center">
      <img src="./assets/gallery/net_finerpp_inr.png" alt="FINER++ 变周期隐式神经表征"/>
      <br/><sub><b>三列非对称布局 · 变周期隐式神经表征（INR）架构</b>（<i>IEEE TPAMI</i> 风格 · 94/100 PASS）</sub>
    </td>
  </tr>
</table>

### 3D Phong 混合渲染器（`hybrid_3d_renderer.py`）与高密度复用模块库（`canonical_modules.py`）

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./assets/gallery/v31_hybrid3d_proof.png" alt="3D Phong 混合渲染器实拍"/>
      <br/><sub><b>精确拓扑排序 <code>Iso3DScene</code> 3D 引擎</b>：2.5D Chiplet+HBM3E 硅中介层、3D GAA 纳米片晶体管、3D 神经张量金字塔、硅片宏单元热分布图</sub>
    </td>
    <td width="50%" align="center">
      <img src="./assets/gallery/v31_modules_proof.png" alt="8 个 v3.1 高密度芯片与网络模块"/>
      <br/><sub><b>v3.1 新增 8 个高保真模块（库总数 61 个）</b>：6T-SRAM/CIM、5 端口 NoC 路由器、脉动阵列 MAC、SerDes AFE、FlashAttention、DiT adaLN、Conv-FPN、稀疏 MoE</sub>
    </td>
  </tr>
</table>

---

## 核心特性（v3.1）

1. **彻底打破 2×2 四宫格模板惯性**：内置 5 套非对称顶刊 Hero 网格（`layout_hero_left_stack_right`、`layout_top_panorama_bottom_triple`、`layout_hero_top_asymmetric_bottom`、`layout_mosaic_nature_5panel`、`layout_triple_column_center_hero`），按论文物理叙事动态构建视觉重心。
2. **大字第一铁律（Zero-Squint Max-Fill）**：基于真实 TrueType 字形度量从大到小（`14–24 pt`）自动搜索最佳 `Enter` 分行，锁死边界框内可容纳的最大字号（中位 `9.5–12 pt`），并由 **Gate 11 (`svg_large_typography`)** 机械拦截蚂蚁字回退。
3. **去方框化图文穿插**：提供 `draw_leader_callout`（自动选择不穿字的锚点边）、`draw_bus_label`（带位宽斜杠的 VLSI/张量总线）与 `draw_frameless_tag`（极简左/顶色条标签），告别笨重的圆角大套框。
4. **纯 Python 无伪影 3D 混合管线**：`hybrid_3d_renderer.py` 绕开 `mplot3d` 遮挡 bug，以 380 DPI 渲染带真实 Phong 光照和高光倒角的 3D 芯片/晶体管/张量栈，直接嵌入开放 SVG 画布，同时保持所有文字与引线 **100% 矢量可编辑**。
5. **61 个可一键换色的顶刊标准模块**：涵盖芯片/存算/互连/模拟前端、硅光/量子计算与 Transformer/Diffusion/FPN/MoE/3DGS 等经典结构，支持 `steel / teal / terracotta / amber / slate / plum` 一键统一论文色板。
6. **11 维防 AI 味自动审计器**：一键检测暗黑背景、荧光霓虹、色度超标、留白空洞、对齐度不足及小字退化，输出量化评分与修复建议。

---

## 快速上手

### 方式一：作为 AI Agent Skill 安装（推荐）

支持 **Antigravity**、**Claude Code**、**Codex**、**Cursor** 等一切兼容 `SKILL.md` 的 AI 编程/科研 Agent：

```bash
# Antigravity 全局安装
git clone https://github.com/wwwwwwall/sci-paper-figure.git ~/.gemini/config/skills/sci-paper-figure

# Claude Code 全局安装
git clone https://github.com/wwwwwwall/sci-paper-figure.git ~/.claude/skills/sci-paper-figure
```

安装后可直接用自然语言驱动：
> *“使用 `sci-paper-figure` Skill，帮我画一幅 Nature Electronics 双栏 Fig. 1：左侧 3D 存算一体 Chiplet 封装 + 引线标注，右侧三联电学性能曲线，导出可编辑 SVG 和矢量 PDF。”*

### 方式二：作为独立 Python 库与命令行工具运行

**环境依赖**：
- Python `>= 3.10`
- 系统安装 **Google Chrome / Chromium** + **Ghostscript (`gs`)**（或 `pdftoppm` / `librsvg` / `ImageMagick`）用于高精度 SVG → 矢量 PDF → PNG 导出：
  - macOS：`brew install ghostscript`（Chrome 自动探测）
  - Ubuntu / Debian：`sudo apt-get install chromium-browser ghostscript fonts-liberation`
  - 自定义浏览器路径：`export SCI_FIG_CHROME=/path/to/chrome`

```bash
git clone https://github.com/wwwwwwall/sci-paper-figure.git
cd sci-paper-figure
pip install -e ".[dev]"

# 运行 v3.1 芯片 3D Hero 与网络架构旗舰示例
python examples/v31_chip_3d_hero_demo.py
python examples/v31_net_arch_hero_demo.py

# 使用 11 维防 AI 味质检器审计任意论文图
sci-fig-lint examples/out/gl_v3_cqd_cmos_imager.png --venue nature --role fig1

# 运行完整自动化测试集
pytest -v
```

---

## 开源协议与声明

本项目基于 [MIT License](./LICENSE) 开源。仓库内所有代码、经验统计资源与展示图均为纯原创与代码生成内容，不包含任何受期刊版权保护的第三方论文插图。欢迎提交 PR 贡献更多芯片/电路/网络架构复用模块（详见 [CONTRIBUTING.md](./CONTRIBUTING.md)）。
