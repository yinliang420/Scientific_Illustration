# huitu · 材料科学绘图

用 Python 把仪器导出的 TXT、CSV 或内存中的数组画成谱图、循环曲线和多面板图。支持 XRD、Raman、EIS、Rietveld 精修、BET、dQ/dV 等 46 个绘图函数，基于 Matplotlib，可继续修改坐标轴、颜色和标注。

[中文使用指南](https://github.com/yinliang420/Scientific_Illustration/blob/main/USAGE.md) · [示例代码与合成数据](https://github.com/yinliang420/Scientific_Illustration/tree/main/examples) · [函数索引](https://github.com/yinliang420/Scientific_Illustration/blob/main/SKILL.md) · [反馈问题](https://github.com/yinliang420/Scientific_Illustration/issues)

## 安装

需要 Python 3.9 或更高版本。建议在虚拟环境中安装。用 GitHub 源码可以同时获得六个示例和数据文件。

```bash
git clone https://github.com/yinliang420/Scientific_Illustration.git
cd Scientific_Illustration
python -m pip install .
python -c "import huitu; print(huitu.__version__)"
```

只需要 Python 包时，可以直接运行 `python -m pip install git+https://github.com/yinliang420/Scientific_Illustration.git`，需要本机已安装 Git。确认 [PyPI 项目页](https://pypi.org/project/huitu/) 的源码链接指向本仓库后，也可使用 `python -m pip install huitu`。

晶体结构绘制需要 ASE，在仓库根目录运行 `python -m pip install ".[crystal]"`。使用 Claude Code 或 Codex 的读者可另行[安装绘图技能](https://github.com/yinliang420/Scientific_Illustration/blob/main/USAGE.md#31-安装-skill-bundle)。普通 Python 脚本和 Jupyter 无需安装技能。

## 第一张图

下面用两个模拟衍射峰演示绘图。安装后可在任意空目录运行，不需要下载数据。

```python
import numpy as np
import huitu

angle = np.linspace(20, 60, 1001)
intensity = (100 * np.exp(-((angle - 28.4) / 0.35) ** 2)
             + 55 * np.exp(-((angle - 47.3) / 0.5) ** 2))
fig, ax = huitu.plot_xrd((angle, intensity), journal="nature", save="xrd.png")
fig.savefig("xrd.svg", bbox_inches="tight")
```

当前目录会生成 `xrd.png` 和 `xrd.svg`。如果下载了仓库，也可以运行 `python examples/quickstart.py`，查看 `examples/output/quickstart.png`。

## 换成自己的数据

把下列示例保存为 UTF-8 编码的 `sample.csv`，或换成自己的两列数据。第一列是 2θ（度），第二列是强度。表头可省略，数据行也可以用空格或制表符分隔。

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

x, y = huitu.read_xy("sample.csv")
print(len(x), x[0], y[0])  # 示例应读到 5 个点，首点为 (28.0, 12.0)
fig, ax = huitu.plot_xrd("sample.csv", normalize=False, save="sample.pdf")
```

`plot_xrd` 默认把每条谱线单独归一化到 0–1。要保留原始强度，使用 `normalize=False`。比较多条谱线时还要注意默认的纵向偏移。需要选择其他列时，先用 pandas 按列名取出数据，再把 `(x, y)` 传给绘图函数。

| 要画的图 | 输入列顺序 | 调用方式 |
|---|---|---|
| Nyquist | Z′、−Z″ | `huitu.plot_eis("eis.csv", save="eis.svg")`。若第二列是原始 Z″，加 `negate_imag=True` |
| Bode | 频率、阻抗模值、相位角（度） | `huitu.plot_bode("bode.txt", save="bode.pdf")` |
| Rietveld | 2θ、实测强度、计算强度，可选背景 | `huitu.plot_rietveld("refinement.txt", save="fit.pdf")` |
| 循环性能 | 循环序号、比容量，可选库仑效率（%） | `huitu.plot_cycle("cycle.csv", save="cycle.png")` |
| dQ/dV | 电压、容量，或同一电压下的充电容量和放电容量 | `huitu.plot_dqdv("gcd.csv", save="dqdv.pdf")` |

图中的 Rietveld 计算曲线须由用户提供。该函数绘制已有精修结果和差值。各函数的参数和返回值可用 `help(huitu.plot_rietveld)` 等命令查询。

## 示例图

在仓库根目录运行 `python docs/showcase/render.py` 可以用合成数据重新生成这九张图。

| Multi-panel Nature Fig 1 | Rietveld refinement | Operando XRD + galvanostatic |
|---|---|---|
| ![archetype](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/01_archetype_schematic_led.png) | ![rietveld](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/02_rietveld_refinement.png) | ![operando](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/03_operando_xrd_echem.png) |

| BET isotherm + linear (v0.6) | dQ/dV multi-cycle (v0.6) | Bump — rank evolution |
|---|---|---|
| ![bet](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/04_bet_isotherm.png) | ![dqdv](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/05_dqdv_multi_cycle.png) | ![bump](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/06_bump_publications.png) |

| Ridgeline distributions | Pourbaix (E-pH) diagram | Palette catalog |
|---|---|---|
| ![ridgeline](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/07_ridgeline_distributions.png) | ![pourbaix](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/08_pourbaix_diagram.png) | ![palettes](https://raw.githubusercontent.com/yinliang420/Scientific_Illustration/main/docs/showcase/09_palette_catalog.png) |

## 📑 覆盖的图类型（46 个）

| 类别 | 函数 |
|---|---|
| 表征谱图 | `plot_xrd` · `plot_xps` · `plot_raman` · `plot_ftir` · `plot_uvvis` · `plot_pl` · `plot_thermal` · `plot_rietveld` · `plot_bet` · `plot_operando` |
| 电化学 | `plot_cv` · `plot_gcd` · `plot_cycle` · `plot_eis` · `plot_bode` · `plot_tafel` · `plot_dqdv` |
| 第一性原理 | `plot_band` · `plot_dos` · `plot_cohp` · `plot_pourbaix` · `plot_phase_diagram` |
| 晶体结构 | `plot_crystal_ase` · `plot_crystal_vesta` |
| 通用数据图 | `plot_bar` · `plot_scatter` · `plot_line` · `plot_heatmap` · `plot_box_violin` · `plot_radar` · `plot_density` · `plot_shap` |
| **统计 / 比较** ✨ | `plot_ridgeline` · `plot_dumbbell` · `plot_slope` · `plot_bump` · `plot_parallel` · `plot_waffle` · `plot_streamgraph` · `plot_connected_scatter` |
| **原位 / Operando** ✨ | `plot_operando_waterfall` · `plot_operando_xrd_echem` · `plot_operando_3d_surface` · `plot_operando_diffmap` · `plot_operando_peak_evolution` · `plot_operando_contour` |
| 排版 | `make_subplots` · `add_inset` · `share_axes` · `panel_tag` · `supertitle` · `make_pdf_report` |
| **Nature archetype** ✨ v0.5 | `archetype.schematic_led` · `archetype.dark_image_plate` · `archetype.clinical_triptych` · `archetype.asymmetric_hero` |
| **投稿 QA** ✨ v0.5 | `role` · `check_redundancy` · `print_redundancy_report` · `reviewer_checklist` |

## 导出和排版

### 1. SVG 与 PDF

预设将 `svg.fonttype` 设为 `"none"`，将 `pdf.fonttype` 设为 `42`。SVG 保留文本节点，PDF 嵌入 TrueType 字体。能否直接编辑取决于字体和编辑器。PNG 默认导出为 600 dpi，投稿前请核对期刊对成图尺寸和分辨率的要求。

### 2. 语义调色板：按"科学角色"取色

```python
import huitu

fig, ax = huitu.make_subplots(panel_labels=False)
ax.plot([1, 2, 3], [150, 148, 147], color=huitu.role("hero"), label="Sample")
ax.plot([1, 2, 3], [145, 140, 133], color=huitu.role("baseline"), label="Reference")
ax.set(xlabel="Cycle", ylabel="Capacity (mAh/g)", xticks=[1, 2, 3])
ax.legend()
fig.savefig("comparison.pdf", bbox_inches="tight")
```

18 个角色键值对：

| 类别 | 键 | 用途 |
|---|---|---|
| 自己的方法 | `hero` / `hero_2` / `hero_soft` | 主方法、第二变体、第三变体 |
| 对照 / 参比 | `baseline` / `baseline_2` / `baseline_soft` | 控制组、副参比 |
| 方向性 | `positive` / `positive_soft` / `negative` / `negative_soft` | 涨 ↑ / 跌 ↓ |
| 中性 | `neutral` / `neutral_light` / `neutral_dark` / `neutral_black` | 背景、参考线 |
| 强调 | `accent_gold` / `accent_teal` / `accent_violet` / `accent_magenta` | callout、荧光通道 |

也可以一次性切换全图：`huitu.use_palette("semantic")`。

### 3. 多面板图

在仓库根目录运行以下代码，用样例文件画 XRD 与 EIS。需要主图和支撑图组合时，可参考 [multi_panel.py](https://github.com/yinliang420/Scientific_Illustration/blob/main/examples/multi_panel.py)。

```python
from pathlib import Path
import huitu

data = Path("examples/sample_data")
fig, axes = huitu.make_subplots(1, 2, journal="nature", figsize=(7, 3))
huitu.plot_xrd(data / "xrd.txt", ax=axes[0])
huitu.plot_eis(data / "eis.txt", ax=axes[1])
fig.savefig("panel.pdf", bbox_inches="tight")
```

### 4. Anti-redundancy 检查

```python
import huitu

huitu.print_redundancy_report([
    {"id": "a", "question": "What is the composition?",
     "encoding": "stacked_bar",     "level": "overview"},
    {"id": "b", "question": "What is atypical per group?",
     "encoding": "z_score_heatmap", "level": "deviation"},
    {"id": "c", "question": "How do tumor and immune % co-vary?",
     "encoding": "bubble_scatter",  "level": "relationship"},
])
# → [OK] no redundancy issues detected (3 panels).
```

会自动报警的情况：

- 两个 panel 在回答**同一个**科学问题
- 同一份 data slice 被两种图重复表达（堆叠柱 + 饼图）
- 缺少 **Overview → Deviation → Relationship** 三层信息层级中的某一层
- 两个 ranked-bar（应该把其中一个换成散点 / 气泡）

### 5. Reviewer-risk checklist

```python
import huitu

rep = huitu.reviewer_checklist(
    figure={
        "core_conclusion": "Cu-doped MnO2 raises capacity by 32 %",
        "archetype": "schematic-led",
        "final_size": "183 mm × 130 mm",
    },
    quantitative={
        "n": "n=12 cells / group",
        "biological_replicates": 3,
        "center": "median", "spread": "IQR",
        "test": "two-sided Wilcoxon",
        "source_data": "fig3.csv",
    },
    image={"scale_bar": "50 µm", "raw_file": "raw/fig3a.tif"},
)
# 打印 PASS / FAIL，列出 [OK] [!!] required 缺失 / [??] recommended 缺失
# 还返回结构化 dict 给 CI 用：rep["pass"], rep["n_required_missing"]
```

默认检查 `figure` 和 `quantitative` 两组信息。传入 `image` 或 `machine_learning` 时会增加对应检查。
检查结果仅用于提示缺失信息，具体要求以目标期刊为准。

---

## 🎨 调色板

```python
import huitu

huitu.list_palettes()              # 55 个，按字母排序
huitu.use_palette("met-hiroshige") # 全局应用
cmap = huitu.get_cmap("crameri-batlow")
```

* **ggsci** — npg, aaas, jco, lancet, jama, nejm, frontiers, bmj, futurama,
  simpsons, startrek, tron, uchicago, d3, observable10
* **MetBrewer** — hiroshige, hokusai1/3, isfahan1, vangogh3, cassatt2,
  okeeffe2, tam, archambault, renoir, manet, derain, juarez, redon, johnson,
  egypt, klimt, kandinsky, monet
* **Financial Times** — categorical, diverging, sequential, night
* **基础** — tol-bright/muted/vibrant, okabe-ito, carto-safe/bold, nord,
  editorial, viridis6, nature-cat, nature-muted, science-cat, crameri-batlow,
  crameri-roma, bold-qualitative

---

## 📐 期刊预设

| 预设 | 默认色卡 | figsize | DPI |
|---|---|---|---|
| `default` | editorial | 3.5 × 2.8 in | 600 |
| `nature` | nature-cat | 89 × 70 mm | 600 |
| `science` | science-cat | 110 × 88 mm | 600 |
| `acs` | bold-qualitative | 3.33 × 2.5 in | 600 |
| `rsc` | tol-vibrant | 3.26 × 2.6 in | 600 |
| `wiley` | nord | 3.35 × 2.6 in | 600 |
| `elsevier` | okabe-ito | 90 × 70 mm | 600 |
| `ieee` | carto-safe | 3.5 × 2.5 in | 600 |

---

## 📚 文档

* **[SKILL.md](https://github.com/yinliang420/Scientific_Illustration/blob/main/SKILL.md)** — 完整 API catalog · 期刊预设详表 · quirks · 数据格式规范 · inline 快速上手代码块
* **[REPO_LAYOUT.md](https://github.com/yinliang420/Scientific_Illustration/blob/main/REPO_LAYOUT.md)** — 仓库结构 · 每个目录职责 · "怎么加新 plot 类型"
* **[CHANGELOG.md](https://github.com/yinliang420/Scientific_Illustration/blob/main/CHANGELOG.md)** — 版本变更记录
* `examples/` — 6 个核心示范脚本（quickstart · multi_panel · bet · dqdv · pdf_report · reviewer_checklist），逐函数 API 见每个 `plot_*` 的 docstring

---

## 测试与打包

在仓库根目录运行以下命令，可安装开发工具和可选的 ASE，运行测试并构建 wheel 和源码包。

```bash
python -m pip install -e ".[dev,crystal]"
python -m pytest -q
python -m build
python -m twine check --strict dist/*
```

## 🤝 贡献

新加一种图的最小步骤：

1. 在对应 `huitu/<subpackage>/` 下写新 `plot_*` 函数
2. 在 `huitu/__init__.py` 顶层导出
3. 在 `SKILL.md` 的 Plot catalogue 表格加一行（Function + Source + Notes）；调用示例放在函数 docstring 里
4. 在 `tests/test_smoke.py` 参数化列表里加 preset 覆盖

完整清单见 [REPO_LAYOUT.md](https://github.com/yinliang420/Scientific_Illustration/blob/main/REPO_LAYOUT.md)。

---

## 📄 License

MIT — 详见 [LICENSE](https://github.com/yinliang420/Scientific_Illustration/blob/main/LICENSE)。
