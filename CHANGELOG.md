# Changelog

All notable changes to **huitu** are recorded here.

## [0.6.4] — Unreleased

- Keep the first measurement in headerless and comment-prefixed Rietveld,
  Bode, band, COHP, DOS, cycling and scatter files. Read aligned whitespace,
  tab, comma and semicolon tables with an optional text header.
- Invalid or missing numeric data in the selected columns now raises a
  `ValueError` identifying the file and location. Check exported files for
  incomplete rows before plotting. `read_xy` reads only the first two columns.
- Plot both charge and discharge from three-column dQ/dV input. Labels
  follow the order of the displayed traces.
- Accept pandas and NumPy curve labels, keep unlabeled trajectories in
  connected scatter plots, and support numeric parallel-coordinate color
  scales on current Matplotlib and pandas versions.
- Preserve inverted limits when sharing axes. Reject coordinate lengths
  inconsistent with the matrix in `plot_operando_diffmap`.
- Run examples from outside the checkout and use a self-contained XRD
  example in the installation guide. The crystal test requires the ASE extra.

## [0.6.3] — 2026-05-22

Round-6 axis-label 查缺补漏 pass. An audit subagent walked every public
`plot_*` helper and categorised the xlabel/ylabel/zlabel/cbar_label state.
24 domain-specific helpers already had correct hardcoded labels; 4 generic
helpers had placeholder defaults that forced callers to override, and 5
labels mixed unicode super/subscripts (`cm⁻¹`) with the codebase's mathtext
convention (`cm$^{-1}$`). All are resolved here.

### Breaking (cosmetic)

- **`plot_bar`, `plot_scatter`, `plot_box_violin`** no longer render
  placeholder axis labels by default. Old defaults `xlabel="x"` /
  `ylabel="y"` / `ylabel="Value"` are replaced with `None` — callers must
  pass explicit labels (recommended) or the axis stays silently
  unlabelled. `plot_box_violin` additionally falls back to the
  long-format `x=` / `y=` column name when no explicit label is supplied.

### Added

- **`plot_streamgraph` gains `xlabel` / `ylabel` kwargs.** Previously the
  function had no way to label its time axis without post-hoc
  `ax.set_xlabel(...)`. Setting `ylabel` does not re-show the hidden left
  spine (the spine stays detached from label rendering by design).

### Fixed

- **Unicode → mathtext consistency.** `plot_raman` / `plot_ftir` / `plot_bet`
  / `plot_tafel` axis labels and BET annotations now use mathtext
  `cm$^{-1}$`, `cm$^{-2}$`, `cm$^{3}$ g$^{-1}$`, `m$^{2}$ g$^{-1}$` etc.
  Unicode `cm⁻¹` / `cm⁻²` characters renders inconsistently across the
  Helvetica / Times Roman / STIX fonts used by huitu's 8 journal presets;
  mathtext renders identically everywhere.

### Visual audit harness

- `tests/visual_audit/render_all.py` now passes proper `xlabel`/`ylabel`
  on every generic-plotter demo (bar: Sample/Capacity; scatter: Predicted/
  Measured (eV); line: Time/Signal; box_violin: Group/Score; density:
  Feature 1/2; dumbbell: Accuracy; slope: Accuracy; streamgraph: Month/
  Composition; connected_scatter: PC1/PC2; 3d_surface: full xyz) so the
  audit PNGs all read as publication-ready demos.

## [0.6.2] — 2026-05-21

Round-5 visual-audit release. A new 52-figure harness (one PNG per huitu
plot helper) was reviewed by 8 strict subagents (one per category) and 7
parallel fixer subagents applied minimal-diff fixes for the P0/P1 defects.
A code-reviewer subagent then flagged 4 must-fix items in the combined
diff, all resolved in this release. `pytest tests/` stays green at 237/237.

### Fixed

- **`plot_eis` Nyquist semicircle no longer squished** — `set_aspect("equal",
  adjustable="box")` collapsed the box at wide figsizes. Now uses
  `adjustable="datalim"` + `set_box_aspect(1.0)` so the semicircle reads
  as a true circle.
- **`plot_tafel` always draws a fit line + "NN mV/dec" legend** by default
  (new `fit: bool = True` kwarg). Pass `fit=False` for marker-only. Closes
  the regression where the auto-fit window silently filtered out every
  point.
- **`plot_shap` bee-swarm gets a colored gradient + colorbar** — points
  colored by feature value (fallback `|shap|`) with a single global vmax;
  feature rows centered on integer y-ticks with ±0.5 padding so top/bottom
  rows don't clip.
- **`share_axes` works on 1-D axes arrays** (e.g. `plt.subplots(1, 3)`).
  Detects row vs column via `math.isclose(arr[0].get_position().y0,
  arr[-1].get_position().y0)` and hides labelleft/labelbottom on the inner
  cells. Was silently a no-op for the 1-D case.
- **`make_subplots` panel letters no longer collide with the first y-tick**
  — letter sits at `xytext=(-2, 6)` outside the axes top-left, above the
  first y-tick label.
- **`add_inset` connectors visible when inset abuts zoom region** — now
  uses near-corner pairing (matplotlib `mark_inset` idiom) so connectors
  don't cross the zoom rectangle. Caller should pass non-abutting `bounds`
  for visible connector length.
- **`make_pdf_report` cover page no longer malformed** under empty
  metadata — dropped `bbox_inches="tight"` for the cover (A4 sheet
  preserved); empty-metadata branch re-centers title to 0.58 + footer to
  0.40 vertical fraction.
- **`plot_pourbaix` species formulas render with proper sub/superscripts**
  — `_format_species` now handles `Fe2O3`, `Fe(OH)3`, `Fe2+`, `NH4+`,
  unicode subscripts/superscripts (`Fe₂O₃`, `Fe³⁺`). Legend gets an opaque
  white frame so dashed water-stability lines no longer merge with region
  labels.
- **`plot_band` accepts k-path labels** — new `k_labels=["Γ","X","M","Γ"]`
  + `k_ticks=[0.0, 0.25, 0.5, 0.75]` kwargs with faint vertical guides at
  each high-symmetry tick.
- **`plot_crystal_ase` vs `plot_crystal_vesta` now visibly differ** —
  renderer banner ("rendered via ASE" / "rendered via VESTA fallback") +
  atom-symbol Patch legend + 2 Å scale bar + closed decorative box. PNGs
  no longer byte-identical.
- **`plot_xrd` hkl labels** clear the dashed peak line via white-halo
  bbox; `ax.margins(y=0.08)` prevents top-clipping.
- **`plot_raman` and `plot_rietveld` peak headroom** — `ax.margins(y=...)`
  prevents top clipping for both.
- **`plot_connected_scatter` start↔end collision** — closed-trajectory
  detection (`dist < 2 %` of axis diagonal) renders a single
  "start↔end" label instead of two stacked annotations.
- **`plot_parallel` defaults** — `linewidth=1.0` + `alpha=0.7` (was 0.7/
  0.55) so polylines read at journal sizes; numeric y-ticks `[0, 0.5, 1]`
  shown when `normalize=True`.
- **`plot_operando_3d_surface`** ships default axis labels (`"2θ (°)"`,
  `"time"`, `"Intensity"`), `figsize=(6.0, 4.5)`, lighter wireframe
  (`linewidth=0.1`, `edgecolor="#BBBBBB"`).
- **`plot_operando_waterfall`** gets `auto_stagger: bool = False` flag —
  opt-in fraction-of-peak scaling. Default `stagger=0.08` (absolute units)
  is back-compatible with pre-round-5 callers. `figsize=(6.5, 4.5)`.
- **`plot_operando_xrd_echem`** — `width_ratios=(2.5, 1.0)`, figsize width
  → 6.0, `MaxNLocator(3)` on the echem x-axis prevents tick collision.
- **`archetype_asymmetric_hero`** GridSpec restructured — `a=[:2,:2]` is
  the largest panel by area; `e=[:,3]` remains the tallest spanning
  column.
- **`archetype_clinical_triptych`** — figsize `(7.2, 6.8)` → `(7.2, 7.2)`
  + `constrained_layout_pads(h_pad=0.08)` prevents bottom-row tick
  clipping.
- **`archetype_dark_image_plate`** — `constrained_layout_pads(w_pad=0.005,
  h_pad=0.005, wspace=0.01, hspace=0.01)` shrinks the white gutters that
  were dominating the composition.
- **`plot_scatter`** gets an OLS 95% CI band around the fit line via
  `fill_between(..., y_fit ± 1.96 × se)`.
- **`plot_heatmap`** accepts `xlabel`, `ylabel`, `cbar_label` kwargs
  (defaults `None` for back-compat).

### Added

- **`tests/visual_audit/`** — 52-figure harness (`render_all.py`) that
  renders one PNG per huitu plot helper across 8 category subdirectories.
  Output `tests/visual_audit/output/` is gitignored.
- **`huitu/computational/pourbaix._format_species`** — public helper for
  rendering "Fe2O3"/"Fe(OH)3"/"Fe2+" → mathtext.

### Out of scope (deferred)

- P2 cosmetic nits on `plot_bar`, `plot_line`, `plot_radar`, `plot_box_violin`
  (no value labels, twin-axis, patch legend, violin half).
- `set_constrained_layout_pads` deprecation warnings on
  `archetype.py:226/288` — pending matplotlib hard-deprecation.

## [0.6.1] — 2026-05-21

Polish release surfaced by a 4-agent (A/B/C/D) iteration on real-data showcase
figures. The user pointed at the Pourbaix showcase and called out four
concerns; this release addresses all four with 93 new pytest regression cases.

### Fixed

- **Per-journal typography** — every preset now ships its own
  `font.family` + `mathtext.fontset`. `science` and `ieee` switch to
  Times Roman + STIX (matching their house styles); `default`, `nature`,
  `acs`, `rsc`, `wiley`, `elsevier` stay on the Helvetica-stack +
  `dejavusans` mathtext. Closes "默认都是各个期刊的字体默认" — until now
  all 8 presets quietly resolved to Helvetica.
- **Unified mathtext / body font** — even after pinning `mathtext.fontset`,
  characters absent from the body font (e.g. `\circ` U+2218 not in
  Helvetica) leaked into the SVG as a second `STIXGeneral` family. A
  new savefig hook rewrites those fallback families at SVG write time
  when `svg.fonttype="none"`, so the saved file has one consistent
  font-family attribute throughout.
- **`prepare_axes` no longer wipes user rcParams overrides** — previously
  every `plot_*(ax=None)` call re-applied `use_journal("default")` via
  `mpl.rcdefaults()`, silently clobbering any direct rcParams override.
  New `_ACTIVE_PRESET` cache + explicit-vs-implicit kwarg discrimination
  means `huitu.use_journal("nature"); mpl.rcParams["font.family"] = [...];
  huitu.plot_xrd(...)` now preserves the override.
- **Pourbaix water-stability dashed lines no longer pass through region
  labels** — `_draw_regions` got a white halo bbox + `zorder=4` on the
  centroid text, water-stability lines get `zorder=2`, and a new
  `label_position="top"` option moves Pourbaix region labels 8 % below
  polygon ymax so they clear the dashed line's window-extent.
- **`plot_phase_diagram` invariant annotations** — same halo + zorder
  applied so eutectic / peritectic markers don't sit on region labels.
- **`plot_dqdv` legend** — was using `loc="best"` which lands legends on
  tall peaks. Now routes through `place_legend(..., legend="auto",
  pad_top=0.18)` so the y-axis gets 18 % headroom before the legend
  draws.
- **`plot_operando_xrd_echem` + `plot_parallel`** — both now create their
  figure with `constrained_layout=False`, eliminating the
  "incompatible with subplots_adjust" UserWarning.
- **File-descriptor leak** in the SVG font-unify hook at
  `huitu/style.py:92` — second `open(path, "rb").read()` was not closed.
  Now wrapped in `with open(...) as fh:`.

### Added

- **`huitu.use_font(family, *, mathtext=None, size=None)`** — new top-level
  helper for explicit font override. Accepts a string or list of family
  names; sets `font.family` and (optionally) `mathtext.fontset` and
  `font.size`. Survives subsequent `plot_*` calls thanks to the new
  `_ACTIVE_PRESET` cache. Direct response to "能自己选字体这种吧".
- **`label_position="top"` kwarg** on `huitu._common._draw_regions`
  (used by `plot_pourbaix` / `plot_phase_diagram`) — pinning the centroid
  label near the top of the polygon instead of the geometric center.
- **`tests/polish/`** — 4 new test files (`test_01_font_consistency.py`,
  `test_02_svg_editability.py`, `test_03_semantic_palette.py`,
  `test_04_layout_precision.py`) plus a `conftest.py` and a `run_all.sh`
  driver. 93 cases total; was 80/13 first pass, now **93/93 after fix**.
  Real-data driven (uses `examples/sample_data/`) with synthetic data
  only where unavoidable.

### Changed

- `pyproject.toml` 0.6.0 → 0.6.1.
- `SKILL.md` preset table now lists each preset's font family
  explicitly so the per-journal differentiation is discoverable
  without reading the source.

### Verification

- `pytest tests/` 237/237 pass (was 144/144; the new polish suite
  contributes 93 cases that all pass at HEAD).
- All 6 canonical `examples/*.py` still run end-to-end.
- `docs/showcase/render.py` regenerates all 9 HD figures cleanly.
- Independent code-reviewer subagent verdict: ship (after the file-
  descriptor leak fix in this same commit).

## [0.6.0] — 2026-05-21

Minor release: four new functions long advertised in the roadmap, plus a
documentation overhaul that distinguishes "library source" from "demo
script" everywhere it had been ambiguous.

### Added — four new plot helpers

- **`plot_bet`** (`huitu/characterization/bet.py`) — Brunauer–Emmett–Teller
  N₂ adsorption isotherm in two panels: raw isotherm + BET linear plot
  with monolayer capacity ``V_m``, BET surface area ``S_BET``, BET
  constant ``C``, and fit quality ``R²`` annotated inline. Optional
  desorption branch + IUPAC default fit window ``0.05 ≤ P/P₀ ≤ 0.30``.
- **`plot_dqdv`** (`huitu/electrochem/dqdv.py`) — Differential capacity
  ``dQ/dV`` vs ``V`` for battery characterisation. Optional
  Savitzky–Golay smoothing (`smooth="savgol"`); accepts a list of cycles
  for multi-cycle overlay (peak shift / broadening on ageing).
- **`make_pdf_report`** (`huitu/layout/pdf_report.py`) — multi-figure PDF
  compositor. Bundle any list of figures into one PDF with optional
  cover page + metadata block + per-page captions. Uses matplotlib's
  ``PdfPages``; PDF text remains selectable thanks to v0.5's global
  ``pdf.fonttype=42``.
- **pymatgen support in `plot_band`** — `huitu/computational/band.py` now
  accepts `BSVasprun` and `BandStructureSymmLine` objects directly. High-
  symmetry k-points are auto-extracted from the band structure's branches,
  so callers don't need to pass `kpoints=` manually. Spin-polarised
  calculations have their two channels concatenated. The pymatgen import
  is optional — pure-text input still works without pymatgen installed.

### Documentation

- **`REPO_LAYOUT.md`** (new, repo root) — one-stop reference for every
  directory's purpose, the tracked-vs-local boundary, the "add a new
  plot type" checklist.
- **`SKILL.md` Plot catalogue table rewritten** to add a `Source` column
  pointing at the file where each function is *implemented*. Previously
  the catalogue only listed the `examples/` demo path, which suggested
  the demo scripts were the implementation. They aren't — every demo is
  a 10–30 line wrapper that imports from `huitu`. The new format
  eliminates the ambiguity.

### Tests / examples

- `examples/bet.py`, `examples/dqdv.py`, `examples/pdf_report.py` — one
  thin demo per new function, following the existing house style.
- 4 new unit tests added to `tests/test_smoke.py` covering the new
  functions across the standard preset matrix.

### Version

- `pyproject.toml` 0.5.2 → 0.6.0 (minor bump because the public API
  grew by four functions).

## [0.5.2] — 2026-05-21

Polish release after the three-round hardening loop closed (see
[`docs/hardening-case-study.html`](docs/hardening-case-study.html) for
the full engineering writeup).

### Changed

- **Dead-import sweep.** Eight stale imports removed across `huitu/`:
  `Iterable` (in `archetype.py`, `general/radar.py`, `computational/band.py`),
  `Path` (in `characterization/xrd.py`), `place_legend` (in
  `pro/ridgeline.py`), `_GRADIENT_PALETTES` top-level reference (in
  `pro/operando_pro.py`), and `numpy as np` (in `electrochem/cv.py` +
  `gcd.py`). No behavior change; pytest stays 82/82.
- **Version bump.** `pyproject.toml` 0.5.1 → 0.5.2 — the v0.5.1 string
  had lagged behind the Round 2 + Round 3 fixes that already shipped
  in the codebase via PR #2.

### Added

- **Three "fusion" examples** under `examples/nature_*.py` that
  reproduce visual patterns from `figures4papers` using huitu's own API
  (`role()`, `archetype.schematic_led`, semantic palette):
  - `nature_immunostruct_bars.py` — 4-method grouped bar with
    monotone-emphasis colour mapping.
  - `nature_vigil_trend.py` — alpha-graduated trend lines with direct
    end-of-line labels (no detached legend).
  - `nature_schematic_led_demo.py` — end-to-end `archetype.schematic_led`
    walkthrough: synthetic three-stage mechanism schematic in the hero
    panel plus real XRD/CV/EIS + a capacity-by-stage bar in the four
    support panels.
- **100-figure random gallery** at
  `real_data_test/random_gallery/render_100.py` — exercises every
  public plot entry point (all 44 `plot_*` plus 4 archetypes) with
  synthetic data + varied journal presets. 100 successful PNGs in ~14 s,
  every category reached. Output gitignored.

## [0.5.1] — 2026-05-06

Patch release: bug fixes surfaced by a 3-agent test-review-fix iteration
(`real_data_test/test_v05_features/`). All v0.5 features remain unchanged
in scope, just hardened.

### Fixed

- **`huitu.review.check_redundancy`** — three sites used `p["id"]` without a
  default, raising `KeyError` when a panel dict lacked `id`. Now produces a
  proper `PanelIssue` with `"?"` placeholder. Reproducer:
  `check_redundancy([{"question": "Q?", "encoding": "stacked_bar"}])`.
- **`huitu.review.reviewer_checklist` section policy** — explicit split
  between *core* and *opt-in* sections:
  - `figure` and `quantitative` are core: ``None`` → ``{}`` so they always
    run, surfacing missing required fields. A bare `reviewer_checklist()`
    call now correctly fails on missing core scaffolding (Fig 1 conclusion,
    final size, n / center / spread / test / source data).
  - `image` and `machine_learning` are modality opt-ins: omitting the
    parameter (`None`) skips silently; passing any dict (even ``{}``)
    enables the section. Closes a v0.5.0 regression where `machine_learning={}`
    was silently dropped.
- **`huitu.archetype.{schematic_led, dark_image_plate, clinical_triptych,
  asymmetric_hero}`** — switched to `constrained_layout=True` (was
  `False`, defeating the library-wide default). Eliminates panel-`b`
  tick labels touching panel `a`, restores the missing colorbar in
  `asymmetric_hero`'s panel `f`, and balances support panels in
  `schematic_led` when one is `equal_aspect=True` (e.g. `plot_eis`).
- **`huitu.archetype._label`** — switched panel-letter placement from
  axes-fraction (`x=-0.06, y=1.02`) to absolute point-pad (`xpad=-18,
  ypad=4`) via `ax.annotate(..., textcoords="offset points")`. Letters
  now sit in the figure margin instead of overlapping the panel's
  y-axis label on tight grids.
- **`huitu.style`** — removed `"Liberation Sans"` from the font family
  fallback stack. Never installed on macOS or vanilla Windows; matplotlib
  still falls through to `DejaVu Sans`. Eliminates ~24 `findfont` warnings
  per draw.
- **`huitu.review.PanelIssue.__str__`** — `"/".join(self.panels)` crashed
  with `TypeError` when a panel's `id` field was a non-string (int, tuple,
  None, etc.). All four sites in `check_redundancy` that pull `p["id"]`
  into the issue tuple now coerce via `str(...)`, so `PanelIssue` is safe
  to format regardless of what the caller stuffs into `id`.
- **`huitu.review.check_redundancy`** — added a duplicate-id rule: two
  panels sharing the same letter (e.g. both `"a"`) now raise a `warn`-level
  `PanelIssue`, since every Nature panel needs a unique label. Also now
  accepts generators / non-sized iterables — the body materialises the
  input into a list on entry so `len(panels)` and the multi-pass loops
  work uniformly.
- **`huitu.style.SEMANTIC_PALETTE`** and **`huitu.PALETTES`** — both
  registries are now wrapped in `types.MappingProxyType`, so accidental
  in-place mutation (`huitu.SEMANTIC_PALETTE["hero"] = "#FFFFFF"`) raises
  `TypeError` instead of silently corrupting every figure in the session.
  `PALETTES` is frozen *after* `huitu.pro` registers its premium palettes,
  so the full registry is still available — just immutable.
- **Tightened `SEMANTIC_PALETTE` freeze (Round 3 follow-up)** — backing
  storage is now a tuple-stored `_FrozenStrMap` rather than a
  `MappingProxyType(dict)`, closing a `gc.get_referents()` bypass channel
  that allowed silent corruption of `role()` lookups. Previously, an
  attacker could run `gc.get_referents(huitu.SEMANTIC_PALETTE)` to obtain
  the wrapped dict and mutate it; the snapshot now lives in a single
  immutable tuple slot, so `gc.get_referents` only surfaces the tuple and
  the class object. `_PALETTES_BACKING` remains the documented trust root
  for the `PALETTES` registry — it is intentionally writable so
  `register_pro_palettes()` can extend it, and its `__getitem__` already
  hands out defensive `list` copies.

  **Breaking-name note:** `type(huitu.SEMANTIC_PALETTE).__name__` changed
  from `'mappingproxy'` to `'_FrozenStrMap'`. The public contract
  (immutable mapping with `__getitem__`, `__contains__`, `__iter__`,
  `__len__`, `keys()`, `items()`, `values()`, `get()`, `copy()`) is
  unchanged. If you depend on the exact type name, use
  `isinstance(huitu.SEMANTIC_PALETTE, collections.abc.Mapping)` instead.
  `dict(huitu.SEMANTIC_PALETTE)` remains the documented serialization
  escape hatch and continues to round-trip through pickle / json /
  deepcopy.

### Future

- Optional placeholder-string detection in `reviewer_checklist`
  (`"todo"`, `"tbd"`, `"?"`) — needs a UX call before shipping because
  `source_data="n/a"` is sometimes legitimate.

### Tests

- 5 new end-to-end test scripts in `real_data_test/test_v05_features/`
  exercising every v0.5 feature against real sample data
  (`test_01_editable_text.py`, `..._semantic_palette`, `..._archetypes`,
  `..._redundancy`, `..._reviewer_checklist`) plus a `run_all.sh` driver.
  Used by the 3-agent iteration; output PNG/SVG dir is gitignored.
- 5 adversarial test scripts in `real_data_test/test_v06_adversarial/`
  hammering the same surface with edge-case inputs (non-string panel ids,
  generators, duplicate ids, `MappingProxyType` mutation attempts, etc.).
- 5 Round-2 adversarial scripts in `real_data_test/test_v07_adversarial/`
  probing `MappingProxyType` escape hatches (subscript / `update` / `pop`,
  `importlib.reload`, pickle / `copy.copy` / `deepcopy`, threading / fork,
  and review-module corner-cases) — the type-name checks accept either
  `'mappingproxy'` or `'_FrozenStrMap'` to track the Round-3 freeze upgrade.
- 6 Round-3 adversarial scripts in `real_data_test/test_v08_adversarial/`
  including a new `test_06_semantic_gc_bypass.py` that verifies the
  `gc.get_referents` channel is closed.
- Existing pytest suite still **82/82 passing**.

## [0.5.0] — 2026-05-06

Five Nature-style upgrades inspired by the
[`Yuan1z0825/nature-skills`](https://github.com/Yuan1z0825/nature-skills)
reference collection. The headline goal: turn `huitu` from "data → figure"
into "conclusion → figure", and make the saved file something an editor or
co-author can edit, not just admire.

### Added

- **Editable SVG/PDF text** — every preset (`default` / `nature` / `science` /
  `acs` / `rsc` / `wiley` / `elsevier` / `ieee`) now sets
  `svg.fonttype="none"`, `pdf.fonttype=42`, `ps.fonttype=42`. Text saved to
  `.svg` stays as `<text>` nodes (selectable, editable in
  Illustrator / Inkscape) instead of outlined paths; `.pdf` text is searchable
  and copy-able. No API change required — just save and the file is editable.
- **Semantic role palette** — new `huitu.role(name)` lookup and a
  `"semantic"` palette name. Map color to *scientific role* rather than
  category index:

  ```python
  ax.plot(x, y_mine, color=huitu.role("hero"),     label="Ours")
  ax.plot(x, y_ref,  color=huitu.role("baseline"), label="Baseline")
  ax.scatter(xg, yg, color=huitu.role("positive"), marker="^")  # gain
  ax.scatter(xd, yd, color=huitu.role("negative"), marker="v")  # drop
  ```

  18 keyed roles: `hero` / `hero_2` / `hero_soft`, `baseline` / `baseline_2` /
  `baseline_soft`, `positive` / `positive_soft`, `negative` / `negative_soft`,
  `neutral` / `neutral_light` / `neutral_dark` / `neutral_black`,
  `accent_gold` / `accent_teal` / `accent_violet` / `accent_magenta`. The
  `SEMANTIC_PALETTE` dict is also exported.
- **Four Nature-style figure archetypes** — new `huitu.archetype` module:
  - `archetype.schematic_led(n_supports=4)` — hero panel up top + a row of
    supporting quant panels; returns `{"hero": Axes, "supports": [Axes…]}`.
  - `archetype.dark_image_plate(rows=3, cols=5)` — black-faced microscopy /
    fluorescence grid with no spines or ticks; ready for `ax.imshow(...)`.
  - `archetype.clinical_triptych(n_cols=3)` — three semantically parallel
    rows (longitudinal → forest → summary); returns
    `{"top": [Axes…], "mid": [Axes…], "bot": [Axes…]}`.
  - `archetype.asymmetric_hero()` — 3 × 4 layout with one panel (`'e'`) that
    spans all rows; returns `{"a"…"f": Axes}`.

  Every archetype calls `use_journal()`, draws lowercase bold panel labels
  (Nature house style), and inherits the active preset's editable-text and
  600 dpi defaults.
- **Anti-redundancy panel checker** — `huitu.check_redundancy(panels)` and
  `huitu.print_redundancy_report(panels)` audit a multi-panel plan against
  the *Overview → Deviation → Relationship* hierarchy and surface common
  traps: same scientific question, same data slice in two visual forms,
  pie + stacked bar, two ranked-bar panels, missing information level.
  Returns a list of `PanelIssue(severity, panels, message)`.
- **Reviewer-risk checklist** — `huitu.reviewer_checklist(...)` accepts up
  to four metadata dicts (`figure`, `quantitative`, `image`,
  `machine_learning`) and produces a structured pass/fail report that flags
  every missing required field with a one-line hint. Targets the Nature /
  Springer pre-submission checklist (n, replicates, center, spread, test,
  correction, p-value display, source data, scale bar, image-integrity log,
  ML split / seeds / metric / baseline). Pretty-prints by default, returns a
  structured dict for CI gating.

### Changed

- `huitu/__init__.py` exports the five new public names: `role`,
  `SEMANTIC_PALETTE`, `archetype`, `check_redundancy`,
  `print_redundancy_report`, `reviewer_checklist`, `PanelIssue`.
- `pyproject.toml` URLs now point at the published GitHub repo
  (`yinliang420/Scientific_Illustration`).

### Tests

- 29 new pytest cases in `tests/test_nature_features.py` (parameterised over
  all 8 presets for editable text, plus end-to-end SVG-write check). Total
  suite: **82 tests**, all passing.

## [0.4.0] — 2026-04-25

Major release — Pro features merged, journal-grade DPI by default,
strict label-clearance guarantees.

### Added
- **14 advanced plot types** — formerly `huitu.pro.*`, now available
  directly from `huitu` and always enabled (no license / activation):
  - Statistical / comparison: `plot_ridgeline`, `plot_dumbbell`,
    `plot_slope`, `plot_bump`, `plot_parallel`, `plot_waffle`,
    `plot_streamgraph`, `plot_connected_scatter`
  - Operando / *in-situ* characterization: `plot_operando_waterfall`,
    `plot_operando_xrd_echem`, `plot_operando_3d_surface`,
    `plot_operando_diffmap`, `plot_operando_peak_evolution`,
    `plot_operando_contour`
- **39 premium palettes** — ggsci (NPG/AAAS/JCO/Lancet/JAMA/NEJM/Frontiers/
  BMJ/Futurama/Simpsons/StarTrek/Tron/uchicago/D3/Observable10), Met-Brewer
  (Hiroshige, Hokusai 1/3, Isfahan1, Van Gogh3, Cassatt2, Okeeffe2, Tam,
  Archambault, Renoir, Manet, Derain, Juarez, Redon, Johnson, Egypt, Klimt,
  Kandinsky, Monet), and Financial Times (categorical / diverging /
  sequential / night). Discoverable through standard `use_palette()` /
  `get_cmap()` APIs.
- Shared layout helpers: `marker_clearance_pts()` and
  `expand_xlim_for_annos()` in `huitu._common`.

### Changed
- **DPI defaults raised to journal-grade 600 dpi** across all
  presets (`default`, `nature`, `science`, `acs`, `rsc`, `wiley`,
  `elsevier`, `ieee`). `finalize()` now reads `savefig.dpi` from the
  active preset. Replace the previous 200 dpi raster output.
- **Strict label-clearance for `plot_bump` / `plot_slope` /
  `plot_connected_scatter`** — endpoint annotations are now offset by
  `marker_radius + pad`, never overlap the marker, and `xlim` is
  auto-expanded post-draw so end-of-line text never clips against the
  axes spine or the saved figure's bbox.

### Removed
- The Pro / VIP license gate. `huitu.pro.activate()` /
  `is_active()` / `require_pro()` are kept as no-ops for
  backwards-compatibility, and the legacy `huitu.pro.<func>` import
  paths still work as aliases.

### Fixed
- Bump / slope / connected-scatter end labels overlapping markers
  and clipping at figure edges.
- `crameri-vik` palette name corrected to the registered
  `crameri-roma` in the gallery test.

## [0.3.0]

- Added Rietveld, COHP, Pourbaix, phase diagram, radar, crystal renders
  + `share_axes` layout helper. (27 plot types total.)

## [0.2.0]

- Added FTIR, UV-Vis, PL, TGA-DSC, Bode, Tafel, band, DOS, heatmap,
  box-violin. (20 plot types total.)

## [0.1.0]

- Initial release: 10 MVP plots — XRD, XPS, Raman, CV, GCD, cycle, EIS,
  bar, scatter, line — and 8 journal presets.
