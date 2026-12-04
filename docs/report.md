# Did Rich Countries Really Cut Their Emissions?

CS 43900 Fall 2026 · Final Project Report

Madhav Anantharam · Shloka Kandukuri · Shivam Rastogi · Tanisha Phadke · Saanvi Khemka

---

## 1. Introduction

Official statistics count only the CO₂ emitted inside a country's borders (**territorial
emissions**). They miss the emissions caused abroad by making the goods a country imports.
Researchers also estimate **consumption-based emissions**: territorial emissions, minus those
embedded in exports, plus those embedded in imports. A laptop made in China and sold in the UK
counts toward China's territorial total but toward the UK's consumption total.

"Decoupling", economic growth without rising emissions, is widely used as evidence that climate
policy is working. If part of a rich country's reported cut was simply moved to factories in other
countries, the planet gained less than the headline suggests.

**Central question:** did rich countries really cut their emissions, or did they partly move them
abroad by importing goods made elsewhere?

We built an interactive tool with five linked views that puts both measures side by side for every
country from 1990 to 2022, linked to wealth, population and energy sources, so a user can judge
which countries truly decoupled growth from emissions.

### Questions

1. Which countries grew richer while cutting emissions, and does that still hold on a consumption basis?
2. Which countries are net importers of emissions, and how has that changed since 1990?
3. As countries get richer, do emissions per person keep rising, level off or fall?
4. When a country did cut emissions, which fuel declined, and did low-carbon electricity replace it?
5. Where are total, per-person and cumulative emissions concentrated today?

## 2. Data

| File | Contents | Source |
|---|---|---|
| `owid-co2-data.csv` | One row per country per year: territorial and consumption-based CO₂, CO₂ by fuel, GDP, population | [github.com/owid/co2-data](https://github.com/owid/co2-data) |
| `owid-energy-data.csv` | Electricity generation mix by source | [github.com/owid/energy-data](https://github.com/owid/energy-data) |
| `ne_50m_admin_0_countries.geojson` | Country borders and continents | Natural Earth |

The shared data pipeline (`data.py`, `scripts/build_data.py`) keeps the 223 countries plus World,
restricts the table to 1990–2022 (consumption-based CO₂ starts in 1990 and GDP ends in 2022),
matches countries to the map by ISO code, assigns continents and merges the electricity mix. The
result is one shared table of 7,392 rows used by every view. About 120 countries have
consumption-based estimates. The others are drawn grey or left out with a note.

> **TODO (Saanvi):** expand with the cleaning steps, the hand-mapped territories and the row-count
> tests, if wanted.

## 3. Overall design

The tool is a single desktop window (PyQt5) holding five linked Matplotlib views, a shared control
bar and one shared country selection.

![The five linked views](all_views.png)

*Figure 1. The tool in 2008 on the consumption basis, with China, the United States, the United
Kingdom and Sweden selected. Taken with `python main.py ... --year 2008 --basis consumption
--select GBR,SWE,USA,CHN --screenshot docs/all_views.png`.*

| View | Idiom | Primary question | Owner |
|---|---|---|---|
| A. World map | Choropleth with a metric menu | Q5, Q2 | Shloka |
| B. Wealth vs emissions | Animated bubble chart | Q3 | Madhav |
| C. Decoupling | Indexed small multiples (1990 = 100) | Q1 | Shivam |
| D. Outsourced emissions | Territorial vs consumption scatter with y = x | Q2 | Tanisha |
| E. Fuel and electricity mix | Stacked area with low-carbon share | Q4 | Saanvi |

The **control bar** holds the year slider and play button, the territorial/consumption basis
switch, a continent filter and a reset button. **Clicking or brushing** countries in A, B or D sets
one shared selection, and every view redraws it in front and greys out the rest. **Hovering** any
country in any view shows the same tooltip: name, year, both emission measures, GDP per person
and population.

| Shared component | Owner |
|---|---|
| Selection model and view contract | Madhav |
| Map geometry and country-code matching | Shloka |
| Derived metrics (1990 = 100, growth, decoupling flags) | Shivam |
| Tooltip, highlight style and label placement | Tanisha |
| Data pipeline | Saanvi |

## 4. Linking design

> **TODO (Madhav):** how the views are linked: the `SelectionModel` and the
> `draw(df)` / `update_view(state)` contract, how a change propagates, and the fast redraw during
> play (blitting, the cached background, `static_artists`, the settle redraw). Include the
> performance numbers from `tests/test_speed.py`.

## 5. The views

### 5.A World map

> **TODO (Shloka):** purpose, data, visual design (projection, metric menu, sequential and
> diverging scales, no-data hatching), interaction (click to select, hover), screenshots.

### 5.B Wealth vs emissions

> **TODO (Madhav):** purpose, data, visual design (log axes, size legend, continent colours,
> trails), interaction (play, brush, click), screenshots.

### 5.C Decoupling

See [`view_c/report_section_c.md`](view_c/report_section_c.md) (Shivam), including the findings
for Q1 and Q3.

### 5.D Outsourced emissions

See [`view_d/report_section_d.md`](view_d/report_section_d.md) (Tanisha), including the findings
for Q2, the shared tooltip component and the response to the proposal feedback.

### 5.E Fuel and electricity mix

> **TODO (Saanvi):** purpose, data, visual design (stacked area, low-carbon line, World default),
> interaction (follows the selection, local dropdown, hover), screenshots.

## 6. Findings

| Question | Answer in brief | Details |
|---|---|---|
| Q1. Who grew richer while cutting emissions, on both bases? | 37 countries decoupled on the territorial basis, but only 26 on a consumption basis. 11 countries' cuts, including those of the United States, Switzerland and Belgium, disappear once imports are counted. | [view_c/findings.md](view_c/findings.md) |
| Q2. Who imports emissions, and how has it changed? | 92 of 120 countries are net importers, almost all rich countries among them. CO₂ moved through trade grew 2.3× since 1990, driven by China. The share of rich countries' footprint emitted abroad doubled, from 7% to 15%. | [view_d/findings.md](view_d/findings.md) |
| Q3. Do emissions per person keep rising with wealth? | They still rise across countries. Within rich countries they have peaked and fallen, but later and less on a consumption basis. | [view_c/findings.md](view_c/findings.md) |
| Q4. Which fuel declined, and what replaced it? | **TODO (Saanvi)** | |
| Q5. Where are emissions concentrated today? | **TODO (Saanvi)** | |

> **TODO (team):** a short synthesis that answers the central question using all five findings.

## 7. Testing

Three use scenarios, each following a user through several linked views, cover every view, every
interaction and all five questions: see [`use_scenarios.md`](use_scenarios.md). Each module also
has automated tests (`tests/`), described in the README.

> **TODO (team):** results of the scenario testing session: what failed or confused testers, and
> what was fixed.

## 8. Limitations and future work

> **TODO (team):** collect the limitations from each view's section (modelled consumption-based
> data for about 120 countries, net rather than bilateral transfers, the 1990 baseline, small and
> trade-heavy economies), plus future work such as a bilateral flow map.

## 9. Contributions

| Student | View | Shared component | Findings and report |
|---|---|---|---|
| Madhav Anantharam | B. Wealth vs emissions | Selection model, linking, play performance | Sections on B and the linking design |
| Shloka Kandukuri | A. World map | Map geometry, country-code matching | Section on A |
| Shivam Rastogi | C. Decoupling | Derived metrics | Q1, Q3; section on C |
| Tanisha Phadke | D. Outsourced emissions | Tooltip, highlight style, label placement | Q2; section on D; use scenarios |
| Saanvi Khemka | E. Fuel and electricity mix | Data pipeline | Q4, Q5; section on E |
