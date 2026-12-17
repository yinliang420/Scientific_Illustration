# huitu 使用指南

> 一份**完整的从安装到出图**操作手册，覆盖两类用户：
>
> - **路径 A** — 你**没有** Claude Code / Codex 等智能体平台，纯靠 Python 调用
> - **路径 B** — 你**有** Claude Code / Codex，希望让 agent 自动激活 huitu 帮你画图
>
> 两条路径**互不冲突**，可以同时使用。

---

## 目录

1. [huitu 是什么](#1-huitu-是什么)
2. [路径 A：纯 Python 用户](#2-路径-a纯-python-用户)
   - 2.1 [环境准备](#21-环境准备)
   - 2.2 [第一张图（30 秒）](#22-第一张图30-秒)
   - 2.3 [数据格式约定](#23-数据格式约定)
   - 2.4 [按图类型查源码位置](#24-按图类型查源码位置)
   - 2.5 [六个开箱即用的示范脚本](#25-六个开箱即用的示范脚本)
   - 2.6 [期刊预设与导出格式](#26-期刊预设与导出格式)
   - 2.7 [多面板拼版与 Nature archetype](#27-多面板拼版与-nature-archetype)
3. [路径 B：Claude Code / Codex 智能体用户](#3-路径-bclaude-code--codex-智能体用户)
   - 3.1 [安装 skill bundle](#31-安装-skill-bundle)
   - 3.2 [触发词：让 agent 自动激活 huitu](#32-触发词让-agent-自动激活-huitu)
   - 3.3 [如何"锁定"到某一种图](#33-如何锁定到某一种图)
   - 3.4 [典型 prompt 模板](#34-典型-prompt-模板)
4. [常见问题与故障排查](#4-常见问题与故障排查)

---

## 1. huitu 是什么

`huitu`（绘图）是一个**材料科学一键出图**的 Python 包：

- **46 个 `plot_*` 函数**，覆盖 XRD / XPS / Raman / FTIR / UV-Vis / PL / TGA-DSC / Rietveld / BET / CV / GCD / EIS / Tafel / dQ/dV / band / DOS / COHP / Pourbaix / 相图 / 晶体结构 / 散点 / 柱 / 折线 / 热图 / 箱线 / 雷达 / KDE / SHAP / ridgeline / bump / streamgraph / parallel-coords / 6 种 operando 等
- **8 个期刊预设**：`nature` / `science` / `acs` / `rsc` / `wiley` / `elsevier` / `ieee` / `default`
- **4 个 Nature 排版 archetype**：`schematic_led` / `dark_image_plate` / `clinical_triptych` / `asymmetric_hero`
- **600 dpi + 可编辑 SVG/PDF 文字**默认开启
- **投稿前 QA 工具**：`check_redundancy()` + `reviewer_checklist()`

XRD、Raman 和 EIS 等两列曲线支持文件路径、NumPy 数组、`(x, y)` 元组和 pandas DataFrame。多数函数返回 `(fig, ax)`，可继续用 Matplotlib 修改。多面板函数的返回值有所不同，如 `plot_bet` 返回 `(fig, (ax_iso, ax_lin), metrics)`。

---

## 2. 路径 A：纯 Python 用户

适合你的情况：**写脚本、跑 Jupyter、不依赖任何 agent 平台**。

### 2.1 环境准备

#### 基础依赖

| 依赖 | 最低版本 |
|---|---|
| Python | 3.9 |
| matplotlib | 3.7 |
| numpy | 1.23 |
| pandas | 1.5 |
| scipy | 1.10 |
| scienceplots | 2.0 |
| Pillow | 9.0 |

#### 推荐：用虚拟环境隔离

```bash
# conda
conda create -n huitu python=3.11 -y
conda activate huitu

# 或 venv
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows
```

#### 安装 huitu

在新环境内选择一种安装方式。如果希望跟着下文运行仓库中的示例，请下载源码。

```bash
git clone https://github.com/yinliang420/Scientific_Illustration.git
cd Scientific_Illustration
python -m pip install .
```

在源码目录内，画晶体结构时可用 `python -m pip install ".[crystal]"` 安装 ASE。修改源码或运行测试时用 `python -m pip install -e ".[dev]"`。

已有本地 wheel 的用户可以在文件所在目录执行 `python -m pip install ./huitu-0.6.4-py3-none-any.whl`，文件名按实际版本替换。安装完成后，换到源码目录之外验证所用解释器和包的位置。

```bash
python -c "import sys, huitu; print(sys.executable, huitu.__version__, huitu.__file__)"
```

### 2.2 第一张图（30 秒）

在仓库根目录运行 `python examples/quickstart.py`，打开 `examples/output/quickstart.png`。只装了包的用户，可以直接运行 [README 的模拟谱图示例](README.md#第一张图)。

**用自己的文件画图**。将以下五行合成数据和表头保存为 UTF-8 文件 `xrd.csv`，在同一目录运行下面的 Python 代码。

```csv
two_theta,intensity
28.0,12
28.2,46
28.4,105
28.6,51
28.8,13
```

```python
import huitu

angle, intensity = huitu.read_xy("xrd.csv")
print(len(angle), angle[0], intensity[0])  # 5 28.0 12.0
fig, ax = huitu.plot_xrd((angle, intensity), normalize=False, journal="nature")
ax.set_ylabel("Intensity (counts)")
fig.savefig("xrd.pdf", bbox_inches="tight")
fig.savefig("xrd.png", dpi=600, bbox_inches="tight")
```

`plot_xrd` 默认按每条曲线的最小值和最大值归一化，并隐藏纵轴刻度。示例使用 `normalize=False` 保留输入强度。若仪器导出了额外的序号、时间或备注列，先明确选择需要的列。下面假设表头包含 `two_theta` 和 `intensity`。

```python
import pandas as pd
import huitu

df = pd.read_csv("xrd.csv")
huitu.plot_xrd(df[["two_theta", "intensity"]], normalize=False, save="selected.svg")
```

### 2.3 数据格式约定

数值文件使用小数点，可有一行文字表头。以 `#` 或 `%` 开头的行按注释处理。把仪器说明、样品名称和单位说明放在注释行，避免把它们当成测量值。`read_xy` 只读取前两列。所读列中有空值、无穷大或无法转成数字的内容时，先按错误提示核查原文件。先核对行数、首尾点和单位，再使用归一化或拟合选项。

| 图类型 | 数据格式 |
|---|---|
| XRD / XPS / Raman / FTIR / UV-Vis / PL / CV / GCD / Tafel | 两列 `x, y`，空格、制表符、逗号或分号分隔 |
| Nyquist | `Z′, −Z″`。第二列为原始虚部 Z″ 时用 `negate_imag=True`，不要对已经取负的列再翻转 |
| Bode | `频率, 阻抗模值, 相位角（度）`。输入 `频率, Z′, Z″` 时用 `input_format="complex"` |
| Rietveld | `2θ, 实测强度, 计算强度`，可选第四列背景。返回 `(fig, ax_main)`，差值轴为 `fig.axes[1]` |
| 循环性能 | `循环序号, 比容量`，可选第三列库仑效率（%） |
| dQ/dV | `V, Q`，或共用电压网格的 `V, Q_charge, Q_discharge`。三列时按充电、放电顺序传入两个标签。不同电压网格可传 `[(v1, q1), (v2, q2)]` |
| 误差棒散点图 | 文件或 DataFrame 前两列为 `x, y`，第三列默认作为 `yerr` |
| 柱图 / 折线 | 有表头的 CSV，首列为类别或横坐标，其余列为系列，列名用于图例 |
| TGA + DSC 双轴 | 两个独立的 `(x, y)`，用 `plot_thermal(tga_data, mode="both", dsc_data=dsc_data)` |
| 二维 operando 矩阵 | 二维 NumPy 数组 `Z[M, N]` 与一维 `x`、`y` 坐标向量 |
| Pourbaix / 相图 | 每个区域用一个字典表示，如 `[{"label": "A", "vertices": [(0, 0), (1, 0), (1, 1)]}]` |

在仓库根目录可以直接试用三种输入格式。下列文件都是合成数据。

```python
from pathlib import Path
import huitu

data = Path("examples/sample_data")
huitu.plot_eis(data / "eis.txt", save="examples/output/eis.svg")
huitu.plot_bode(data / "bode.txt", save="examples/output/bode.pdf")
fig, ax = huitu.plot_rietveld(data / "rietveld.txt", save="examples/output/fit.png")
print(len(ax.lines[0].get_xdata()))  # 1200
```

### 2.4 按图类型查源码位置

**所有出图代码都在 `huitu/` 下**，按学科分子包。下表是常用查找索引（完整版见 [SKILL.md](SKILL.md) 的 Plot catalogue）：

| 你想画的图 | 函数名 | 源码位置 |
|---|---|---|
| XRD | `plot_xrd` | `huitu/characterization/xrd.py` |
| XPS（含拟合峰） | `plot_xps` | `huitu/characterization/xps.py` |
| Raman | `plot_raman` | `huitu/characterization/raman.py` |
| FTIR | `plot_ftir` | `huitu/characterization/ftir.py` |
| UV-Vis / Tauc | `plot_uvvis` | `huitu/characterization/uvvis.py` |
| PL | `plot_pl` | `huitu/characterization/pl.py` |
| TGA / DSC | `plot_thermal` | `huitu/characterization/thermal.py` |
| Rietveld（双面板） | `plot_rietveld` | `huitu/characterization/rietveld.py` |
| BET 等温线（双面板 + 自动标 S_BET） | `plot_bet` | `huitu/characterization/bet.py` |
| Operando 热图 | `plot_operando` | `huitu/characterization/operando.py` |
| CV | `plot_cv` | `huitu/electrochem/cv.py` |
| GCD | `plot_gcd` | `huitu/electrochem/gcd.py` |
| 循环 + CE 双 Y | `plot_cycle` | `huitu/electrochem/cycle.py` |
| EIS Nyquist | `plot_eis` | `huitu/electrochem/eis.py` |
| Bode | `plot_bode` | `huitu/electrochem/bode.py` |
| Tafel | `plot_tafel` | `huitu/electrochem/tafel.py` |
| dQ/dV | `plot_dqdv` | `huitu/electrochem/dqdv.py` |
| 能带（含 pymatgen 输入） | `plot_band` | `huitu/computational/band.py` |
| DOS / PDOS | `plot_dos` | `huitu/computational/dos.py` |
| COHP / ICOHP | `plot_cohp` | `huitu/computational/cohp.py` |
| Pourbaix E-pH | `plot_pourbaix` | `huitu/computational/pourbaix.py` |
| 二元相图 | `plot_phase_diagram` | `huitu/computational/phase_diagram.py` |
| 晶体结构 | `plot_crystal_ase` / `plot_crystal_vesta` | `huitu/computational/crystal.py` |
| 柱状（分组 / 堆叠） | `plot_bar` | `huitu/general/bar.py` |
| 散点 + 拟合 | `plot_scatter` | `huitu/general/scatter.py` |
| 折线（双 Y 轴） | `plot_line` | `huitu/general/line.py` |
| 热图 / 等高线 | `plot_heatmap` | `huitu/general/heatmap.py` |
| 箱线 / 小提琴 | `plot_box_violin` | `huitu/general/box_violin.py` |
| 雷达 | `plot_radar` | `huitu/general/radar.py` |
| 2D KDE | `plot_density` | `huitu/general/density.py` |
| SHAP 风格 | `plot_shap` | `huitu/general/shap_like.py` |
| Ridgeline | `plot_ridgeline` | `huitu/pro/ridgeline.py` |
| Dumbbell / Slope / Bump / Parallel / Waffle / Streamgraph / Connected | `plot_dumbbell` 等 | `huitu/pro/comparison.py` · `huitu/pro/advanced.py` |
| 6 种 operando 进阶 | `plot_operando_waterfall` 等 | `huitu/pro/operando_pro.py` |
| 拼版工具 | `make_subplots` / `add_inset` / `share_axes` / `make_pdf_report` | `huitu/layout/*.py` |
| Nature archetype（4 种） | `archetype.schematic_led` 等 | `huitu/archetype.py` |
| QA 工具 | `check_redundancy` / `reviewer_checklist` | `huitu/review.py` |

**找代码的实用技巧**：

```bash
# 直接 grep 函数名
grep -rn "def plot_xrd" huitu/

# 或者在 Python 里查
python -c "import huitu; import inspect; print(inspect.getfile(huitu.plot_xrd))"
```

### 2.5 六个开箱即用的示范脚本

仓库 `examples/` 下有六个**完整可运行**的范例，配套合成数据放在 `examples/sample_data/`：

| 脚本 | 演示什么 |
|---|---|
| `examples/quickstart.py` | 一行出 XRD，最小示范 |
| `examples/multi_panel.py` | archetype + role + 多个 `plot_*` 组合 |
| `examples/bet.py` | BET 等温线（双面板 + 自动算 S_BET / V_m） |
| `examples/dqdv.py` | 多 cycle dQ/dV 老化对比 |
| `examples/pdf_report.py` | 把若干 figure 合成多页 PDF 报告 |
| `examples/reviewer_checklist.py` | 投稿前 anti-redundancy + reviewer checklist |

运行方式：

```bash
# 在仓库根目录
python examples/quickstart.py
# 输出会进 examples/output/（gitignored，可随便重跑）
```

**推荐工作流**：找最接近你需求的那个脚本，**复制一份到你自己的项目里**，然后改数据路径 + 改几行参数就能出图。

### 2.6 期刊预设与导出格式

```python
# 全局切预设
import huitu
huitu.use_journal("nature")
huitu.plot_xrd("xrd.txt", save="x.pdf")

# 或显式切换预设，之后的默认样式也会受到影响
huitu.plot_xrd("xrd.txt", journal="acs", save="x.pdf")
```

| 预设 | 字号 | figsize | 默认色卡 |
|---|---|---|---|
| `default` | 8 pt | 3.5 × 2.8 in | editorial |
| `nature` | 7 pt | 89 × 70 mm | nature-cat |
| `science` | 7 pt | 110 × 88 mm | science-cat |
| `acs` | 8 pt | 3.33 × 2.5 in | bold-qualitative |
| `rsc` | 8 pt | 3.26 × 2.6 in | tol-vibrant |
| `wiley` | 8 pt | 3.35 × 2.6 in | nord |
| `elsevier` | 8 pt | 90 × 70 mm | okabe-ito |
| `ieee` | 8 pt | 3.5 × 2.5 in | carto-safe |

**导出格式建议**：

- `save="fig.pdf"` 或 `save="fig.svg"` → 文字可在 Illustrator/Inkscape 编辑（投稿首选）
- `save="fig.png"` → 600 dpi 栅格（PPT、邮件、博客）
- 同时保存多个：手动 `fig.savefig("fig.pdf"); fig.savefig("fig.png", dpi=600)`

### 2.7 多面板拼版与 Nature archetype

**简单两图并排**：

```python
from huitu import make_subplots, plot_xrd, plot_raman

fig, axes = make_subplots(1, 2, journal="acs")
plot_xrd("xrd.txt",   ax=axes[0])
plot_raman("raman.txt", ax=axes[1])
fig.savefig("panel.pdf")     # 自动加 (a)(b) panel label
```

**Nature 风格论证型排版（v0.5）**：

```python
import huitu

# 顶部一个大示意图 + 底下三个支撑性 quantitative panel
fig, ax = huitu.archetype.schematic_led(journal="nature", n_supports=3)
ax["hero"].imshow(mechanism_cartoon)
huitu.plot_xrd("xrd.txt", ax=ax["supports"][0])
huitu.plot_cv ("cv.txt",  ax=ax["supports"][1], color=huitu.role("hero"))
huitu.plot_eis("eis.txt", ax=ax["supports"][2])
fig.savefig("fig1.svg")
```

四个 archetype 各自适用场景：

| Archetype | 适用 |
|---|---|
| `schematic_led` | 机理 / 材料论文最常见 — 顶部大示意图 + 底部 quant 支撑 |
| `dark_image_plate` | 显微 / 荧光 / TEM grid，黑底无 spine |
| `clinical_triptych` | 纵向研究 → forest plot → summary bars 三段式 |
| `asymmetric_hero` | UMAP / 圆形基因组 / 单张大图占满一列，其他小图围绕 |

**多图组合 PDF 报告（v0.6）**：

```python
huitu.make_pdf_report(
    [fig_xrd, fig_cv, fig_eis, fig_gcd],
    save="reports/sample.pdf",
    title="MnO₂-Cu sample — 2026-05",
    captions=["Fig 1. XRD", "Fig 2. CV", "Fig 3. EIS", "Fig 4. GCD"],
)
```

---

## 3. 路径 B：Claude Code / Codex 智能体用户

适合你的情况：**装了 Claude Code 或 Codex CLI**，希望直接用"画 XRD"这种自然语言让 agent 自动写出 huitu 代码、保存图。

### 3.1 安装 skill bundle

先在智能体实际使用的 Python 环境中按 [§2.1](#21-环境准备) 安装包。再从含有 `SKILL.md` 的仓库根目录运行对应命令。以下命令适用于 macOS 和 Linux，只复制说明文件。示例和数据仍在原仓库中。

**Claude Code**

```bash
mkdir -p ~/.claude/skills/huitu
cp SKILL.md ~/.claude/skills/huitu/SKILL.md
```

**Codex**

```bash
mkdir -p ~/.agents/skills/huitu
cp SKILL.md ~/.agents/skills/huitu/SKILL.md
```

重新打开会话，确认技能列表中有 `huitu`。用本地数据尝试“用 huitu 读取当前目录的 xrd.csv，先核对行数和列名，再画出未归一化的 XRD 并保存为 xrd.svg”。卸载时仅移除上面复制的 `huitu/SKILL.md` 即可。Python 包可单独卸载。

### 3.2 触发词：让 agent 自动激活 huitu

智能体根据技能描述和当前上下文选择是否加载。要指定绘图工具，可以在请求里明确写出 `huitu` 和函数名。

#### 中英文图名与缩写

以下是 `plot_xrd` 的常见说法。

| 你怎么说 | 等价说法 |
|---|---|
| `XRD` | X-ray diffraction · Powder diffraction · 衍射 · X 衍射 · 粉末衍射 · X 射线衍射 · 粉末 X 射线衍射 |

再如 `plot_eis` 触发词：

| 你怎么说 | 等价说法 |
|---|---|
| `EIS` | Nyquist · Electrochemical impedance spectroscopy · Impedance spectrum · 阻抗 · 奈奎斯特 · EIS 图 · Nyquist 图 · 电化学阻抗谱 · 阻抗谱 |

**完整的 4 列对照表**（46 个 `plot_*` × 4 种说法）见 [SKILL.md → Aliases](SKILL.md#aliases--中英文简称--全称--函数对照表) — 这是 agent 在会话里实际读取的权威表。下面给出按类别压缩的速查版本。

#### 速查表（按类别）

| 类别 | 你可以这么说（任意一种） |
|---|---|
| **动词** | plot / draw / render / generate / make · 画 / 绘制 / 出图 / 渲染 / 生成 |
| **表征 / Characterization** | XRD / 衍射 / X 射线衍射 · XPS / 光电子能谱 · Raman / 拉曼 / 拉曼光谱 · FTIR / IR / 红外 / 傅里叶变换红外光谱 · UV-Vis / Tauc / 紫外可见 / 紫外可见吸收光谱 · PL / 荧光 / 光致发光 · TGA / DSC / 热重 / 热分析 / 差示扫描量热 · Rietveld / 精修 / 全谱拟合 · BET / 等温线 / 氮吸附 / 比表面 |
| **电化学 / Electrochem** | CV / 循环伏安 / 循环伏安法 · GCD / 充放电 / 恒流充放电 · cycling / 循环 / 循环性能 / 库伦效率 / CE · EIS / Nyquist / 阻抗 / 奈奎斯特 / 电化学阻抗谱 · Bode / 伯德图 · Tafel / 塔菲尔 · dQ/dV / 差分容量 / 微分容量 |
| **DFT** | band / 能带 / 能带结构 · DOS / PDOS / 态密度 / 分波态密度 · COHP / ICOHP / 哈密顿布居 · Pourbaix / E-pH / 电位-pH / 普尔贝图 · phase diagram / 相图 / 二元相图 · crystal / 晶体 / 晶胞 / 晶体结构 |
| **原位 / Operando** | operando / in-situ / 原位 / 原位热图 / 原位演化 / 时间分辨 |
| **图种** | bar / 柱图 / 柱状图 · scatter / 散点 / 散点图 · line / 折线 / 折线图 · heatmap / contour / 热图 / 热力图 / 等高线 · box / violin / 箱线 / 箱型 / 小提琴 · radar / spider / 雷达 / 蜘蛛图 · KDE / density / 密度 / 核密度 · SHAP / SHAP 重要性 / 蜂群图 · ridgeline / 山脊 / 山脊图 · bump / 排名图 / 名次图 · streamgraph / 河流图 · parallel / PCP / 平行坐标 · waffle / 华夫图 · dumbbell / 哑铃图 · slope / 斜率图 · connected scatter / 连接散点 |
| **排版 / 拼版** | schematic-led / 示意主导 · image plate / 显微 grid · clinical triptych / 临床三段 · asymmetric hero / 不对称 · multi-panel / 多面板 · subplots / 子图 · inset / 局部放大 · share axes / 共享坐标轴 · multi-page PDF / 多图组合 PDF / 报告 PDF |
| **QA** | anti-redundancy / 冗余检查 · reviewer checklist / 审稿清单 / 投稿前自检 |
| **输出 / Output** | journal-ready / 期刊级 · Nature 风格 · editable SVG / PDF · 可编辑 SVG · 600 dpi |

#### 容易混淆的简称 — agent 怎么消歧

| 简称 | 消歧规则 |
|---|---|
| **IR** | 单独说 IR → `plot_ftir`（huitu 里 FTIR 是唯一 IR helper） |
| **DOS / PDOS / LDOS** | 三种都路由到 `plot_dos`；带 `orientation="vertical"` 可贴 `plot_band` 旁边 |
| **Nyquist** vs **Bode** | Nyquist → `plot_eis`；Bode → `plot_bode`。永远不混 |
| **cycle / cycling** | 电化学语境 → `plot_cycle`（容量 + CE）；排名演化语境（出版数、运动名次） → `plot_bump` |
| **heatmap** | 不带原位 → `plot_heatmap`；带 "原位 / in-situ / time-resolved" → `plot_operando` 家族 |
| **crystal** | 默认 → `plot_crystal_ase`（需要 ASE）；提到 VESTA 或配了 `VESTA_BIN` → `plot_crystal_vesta` |
| **density** | `(x, y)` 数据 → `plot_density`（2D KDE）；带 "electronic" → `plot_dos` |

#### 不会激活 huitu 的场景

下列情况 huitu **故意不激活**（避免抢错事）：

- 交互式 / web 绘图（`plotly` / `bokeh` / `altair` / `dash` / `streamlit`）
- GIS / 地图（`folium` / `geopandas`）
- 3D 分子动力学渲染（`ovito` / 光线追踪）
- 纯 Illustrator / Figma 自由排版
- 纯数据分析（没有图形交付物）

### 3.3 如何"锁定"到某一种图

agent 加载 huitu 之后，下一步是**让它选对函数**。锁定精度从低到高：

#### 锁定级别 1：只说图类（agent 自己猜函数）

```
帮我画一张 XRD
```

agent 会推断 → `plot_xrd`。够用但**模糊场景下可能猜错**（"画热图" 可能选 `plot_heatmap` 也可能选 `plot_operando`）。

#### 锁定级别 2：图类 + 数据特征

```
我有一个 XRD 数据，文件 data/sample.txt，两列，第一列 2θ，第二列 intensity，
要 Nature 期刊格式，保存成 fig1.pdf
```

agent 现在能确定：
- 函数 = `plot_xrd`
- 输入 = `"data/sample.txt"`
- `journal="nature"`
- `save="fig1.pdf"`

这是**推荐的默认精度**。

#### 锁定级别 3：直接点名函数

```
用 huitu.plot_dqdv 画我的多 cycle 数据，cycle 1 / 50 / 200 三条曲线叠在一起
```

或：

```
用 archetype.schematic_led 排版，hero 放示意图，3 个 support 分别放 XRD / CV / EIS
```

agent 直接照搬，不再"猜哪个函数最像"。**当你已经知道想要哪个函数时用这个**。

#### 锁定级别 4：贴关键参数

最严格 — 当默认 quirk 跟你的数据约定不一样时（比如 EIS 的虚部符号、Tafel 的拟合区间）：

```
画 Tafel 曲线，数据 tafel.csv，拟合区间 η ∈ [50, 200] mV，期刊 acs
```

→ agent 会带 `fit_range=(0.05, 0.2)` 调 `plot_tafel`。

#### 容易猜错的几对函数（建议显式点名）

| 含糊说法 | 可能命中 | 推荐说法 |
|---|---|---|
| "画 operando 图" | `plot_operando` / `plot_operando_xrd_echem` / `plot_operando_waterfall` / `plot_operando_3d_surface` / `plot_operando_diffmap` / `plot_operando_peak_evolution` / `plot_operando_contour` | "画 operando XRD + 电化学双轴" → `plot_operando_xrd_echem`；"原位 waterfall" → `plot_operando_waterfall` |
| "画热图" | `plot_heatmap` / `plot_operando` | 明确说"普通二维矩阵热图" 或 "原位 operando 热图" |
| "画带 fit 的散点" | `plot_scatter` | 加 `fit=True`：直接说"用 plot_scatter 加线性拟合" |
| "画晶体结构" | `plot_crystal_ase` / `plot_crystal_vesta` | 没装 VESTA 就说"用 ASE 渲染晶体结构" |
| "画 cycle" | `plot_cycle`（电化学循环） vs `plot_bump`（排名变化） | 说清楚是"电池循环 + CE" 还是"年份排名变化" |

### 3.4 典型 prompt 模板

直接套用：

#### 模板 A — 单图

```
我的 {图类型} 数据在 {路径}，{描述列含义}，
用 huitu 出图，期刊预设 {nature/acs/...}，保存为 {filename}
```

例子：

```
我的 XRD 数据在 data/MnO2.txt，第一列 2θ，第二列 intensity，
用 huitu 出图，期刊预设 nature，保存为 figs/MnO2_xrd.pdf
```

#### 模板 B — 多面板

```
帮我用 huitu archetype {archetype 名} 排版，
{每个面板放什么图、对应哪份数据}，
期刊 {nature/...}，存成 {filename}
```

例子：

```
用 archetype.schematic_led 排版，n_supports=3。
hero 面板放 schematic.png；
support 0 放 plot_xrd(data/xrd.txt)；
support 1 放 plot_cv(data/cv.txt)，颜色用 role("hero")；
support 2 放 plot_eis(data/eis.txt)。
期刊 nature，存成 figs/fig1.svg
```

#### 模板 C — 自动比较 + 二次编辑

```
先用 plot_dqdv 画 cycle 1 / 50 / 200 三条叠加；
然后在峰值 3.7 V 处加红色 axvline 和 "(de-)lithiation" 注释；
再加一个 zoom inset 看 3.5–3.9 V 范围；
存成 figs/dqdv.pdf 和 .png
```

agent 会顺序调用 `plot_dqdv` → `ax.axvline` → `ax.annotate` → `add_inset` → `fig.savefig` 两次。

#### 模板 D — 投稿前 QA

```
我的 figure 1 有 5 个 panel：
(a) 反应机理 schematic
(b) plot_xrd（4 个样品叠加）
(c) plot_cycle（500 圈 capacity + CE）
(d) plot_eis（4 个样品的 Nyquist）
(e) plot_dqdv（cycle 1 vs 200）
帮我跑 huitu.check_redundancy 和 reviewer_checklist，
告诉我有没有冗余、有没有 Nature 投稿 checklist 漏掉的字段
```

---

## 4. 常见问题与故障排查

### Q1：`pip install` 报错说找不到 scienceplots？

```bash
pip install scienceplots
# 或更新整个解析器
pip install -U pip setuptools wheel
pip install -e .
```

### Q2：图里 `cm⁻¹` 显示成方块 / 字体不对？

huitu v0.6.3 已把所有单位 superscript 改成 mathtext（`r"cm$^{-1}$"`），渲染跨字体一致。如果你自己加 label 也建议用 mathtext，不要直接打 unicode 上下标。

### Q3：导出 SVG 后在 Illustrator 里文字不能选中？

确认你的 huitu ≥ v0.5.0。`use_journal()` 会自动设置：

```python
import matplotlib as mpl
mpl.rcParams["svg.fonttype"] = "none"
mpl.rcParams["pdf.fonttype"] = 42
```

如果你手动覆盖了 `rcParams`，记得保留这两项。

### Q4：Claude Code 没自动激活 huitu？

按顺序检查：

1. `ls ~/.claude/skills/huitu/SKILL.md` — 文件存在？
2. `head -3 ~/.claude/skills/huitu/SKILL.md` — 前三行是 frontmatter `---` / `name:` / `description:`？
3. 你的输入是否包含 [§3.2](#32-触发词让-agent-自动激活-huitu) 列出的关键词？
4. 使用 `/reload-skills` 或重新打开会话

### Q5：在集群 / 无图形界面环境出图？

```python
import matplotlib
matplotlib.use("Agg")  # 必须在 import huitu 之前
import huitu

huitu.plot_xrd("xrd.txt", save="fig.pdf")
# 不要调用 plt.show()，直接 save
```

### Q6：想加一种 huitu 还没覆盖的图类型？

四步：

1. 在对应 `huitu/<subpackage>/` 下加 `<name>.py`，写 `plot_<name>` 函数
2. 在 `huitu/__init__.py` 顶层 import 并加进 `__all__`
3. 在 `SKILL.md` 的 Plot catalogue 表格加一行
4. 在 `tests/test_smoke.py` 参数化列表里加期刊覆盖

详见 [REPO_LAYOUT.md](REPO_LAYOUT.md#add-a-new-plot-type)。

### Q7：测试有没有覆盖我的用法？

```bash
python -m pip install -e ".[dev,crystal]"
python -m pytest tests/ -q
```

视觉抽查：

```bash
python tests/visual_audit/render_all.py
# 在 tests/visual_audit/output/ 下生成 52 张 PNG（gitignored，可随便重跑）
```

---

## 延伸阅读

- [README.md](README.md) — 项目主页 + 调色板 + 路线图
- [SKILL.md](SKILL.md) — 完整 API catalog + 期刊预设详表 + 每个函数的 quirk
- [REPO_LAYOUT.md](REPO_LAYOUT.md) — 仓库目录结构 + 如何加新图类型
- [CHANGELOG.md](CHANGELOG.md) — 版本变更
- `examples/` — 六个可直接跑的示范脚本
- `docs/showcase/` — 九张 README 用的 HD 展示图（`python docs/showcase/render.py` 一键重生）
