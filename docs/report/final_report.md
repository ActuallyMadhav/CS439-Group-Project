# Did Rich Countries Really Cut Their Emissions?

CS 43900 Fall 2026 · Final project report

Madhav Anantharam · Shloka Kandukuri · Shivam Rastogi · Tanisha Phadke · Saanvi Khemka

---

## 1. Introduction

**Context.** "Decoupling", meaning economic growth without rising emissions, is widely cited as evidence that climate policy works. The United Kingdom is the textbook case: between 1990 and 2022 its GDP grew by 74% while the CO₂ emitted inside its borders fell by 48%.

**Motivation.** Official statistics count only *territorial* emissions: CO₂ emitted inside a country's borders. Researchers also estimate *consumption-based* emissions:

> consumption-based CO₂ = territorial CO₂ − CO₂ embedded in exports + CO₂ embedded in imports

For example, a laptop made in China and sold in the UK counts toward China's territorial total but toward the UK's consumption total. If part of a rich country's reported cut was simply shifted to factories abroad, the planet gained less than the headline suggests. The exporting countries also carry emissions that serve someone else's consumption.

**Central question.** Did rich countries really cut their emissions, or did they partly move them abroad by importing goods made elsewhere?

We built a desktop tool with five linked views that puts both measures side by side for every country from 1990 to 2022, tied to wealth, trade and energy sources.

## 2. Data and preprocessing (owner: Saanvi)

| File | Contents | Size |
|---|---|---|
| `owid-co2-data.csv` (Our World in Data) | Territorial and consumption CO₂, CO₂ by fuel, GDP, population, 1750–2024 | 50,411 rows × 79 columns |
| `owid-energy-data.csv` (Our World in Data) | Electricity generation mix by source | 23,377 rows × 130 columns |
| `ne_50m_admin_0_countries.geojson` (Natural Earth) | Country borders and continents | 242 shapes |

The shared pipeline (`data.py`) turns the three files into one tidy country-year table that every view reads:

1. **Keep real countries.** Rows with a three-letter ISO code are kept, which drops 36 aggregates such as "Asia" and "High-income countries". "World" is kept separately as a reference (`OWID_WRL`).
2. **Restrict the window to 1990–2022.** Consumption-based CO₂ starts in 1990 and GDP ends in 2022.
3. **Join to the map.** Rows are matched on ISO-3 against Natural Earth's `ADM0_A3`, with a small hand-made code table for the differences. Seven territories that Natural Earth draws as part of another country (Réunion, Guadeloupe, …) get their continent by hand.
4. **Derive fields.**
   - GDP per person, CO₂ per person on both bases;
   - net imported CO₂ (consumption − territorial);
   - the electricity mix, merged by country and year.
5. **Validate.** The pipeline rejects duplicate country-year rows, and `tests/test_data_e.py` checks the row counts.

The result covers **223 countries plus World over 33 years**. About 120 countries have consumption-based estimates; the rest are shown grey or listed in a note, never silently dropped.

**Derived metrics (owner: Shivam).** `metrics.py` adds, for every country:

- each series indexed to 1990 = 100;
- compound annual growth since 1990;
- **decoupling flags**. A country is *absolutely decoupled* in a year if its GDP is at least 10% above 1990 and its CO₂ is below its 1990 level, checked separately for each basis.

## 3. Tasks

| # | Question | Primary view |
|---|---|---|
| 1 | Which countries grew richer while cutting emissions, and does that still hold on a consumption basis? | C · Decoupling |
| 2 | Which countries are net importers of emissions, and how has that changed since 1990? | D · Outsourced emissions |
| 3 | As countries get richer, do emissions per person keep rising, level off or fall? | B · Wealth vs emissions (and C) |
| 4 | When a country did cut emissions, which fuel declined, and did low-carbon electricity replace it? | E · Fuel and electricity mix |
| 5 | Where are total, per-person and cumulative emissions concentrated today? | A · World map |

## 4. Design overview: five linked views (linking design, owner: Madhav)

![All five views](figures/all_views.png)

*Figure 1. The full window: control bar, then A (map), B (bubble chart), C (decoupling), D (outsourcing scatter) and E (fuel mix). China, the US, the UK and Sweden are selected.*

The tool is one PyQt window holding five Matplotlib views, a shared control bar and one shared country selection.

- **One model, no view-to-view calls.** `selection.py` holds a single `SelectionModel` with four fields:
  - the year (1990–2022);
  - the basis (territorial or consumption);
  - an optional continent filter;
  - the set of selected countries (ISO-3 codes).

  Views change the state only through the model's setters. The model emits `changed` once per real change, and every view redraws from the new state. No view ever calls another, so the five views could be built independently and none could block the others.
- **One contract.** Every view implements `draw(df)` (called once with the shared table) and `update_view(state)` (called on every change).
- **Selecting.** Clicking countries on the map (A), or clicking and brushing in the bubble chart (B) or the outsourcing scatter (D), sets the selection. Every view then puts the selected countries in front and greys out the rest.
- **Shared control bar.** Play and the year slider, the basis switch, the continent filter and a reset button.
- **Shared components:**
  - the data table (`data.py`);
  - derived metrics (`metrics.py`);
  - one tooltip and highlight style (`tooltip.py`): Okabe-Ito continent colours, grey for excluded countries, a red hover ring, and the same country fields in every tooltip.

## 5. The views

### A · World map (owner: Shloka)

![View A](figures/a_map.png)

- **Idiom.** A choropleth of the chosen metric. A local menu offers total CO₂, CO₂ per person, CO₂ per GDP, net imported CO₂ and cumulative CO₂ since 1990. The basis comes from the shared control bar.
- **Colour.**
  - Amounts use the sequential `inferno` scale (light = little, dark = a lot) on a **log** scale, because national totals span five orders of magnitude.
  - Net imports use a **diverging** red–blue scale centred on zero (red = net importer, blue = net exporter), because the sign is the message.
  - Each metric keeps one fixed scale across all years and both bases, so colours can be compared from frame to frame.
  - Countries with no data are light grey with hatching, so "missing" never looks like "low".
- **Interaction.**
  - Click a country to toggle it in the selection; click the ocean to clear.
  - Hover shows the shared tooltip.
  - The continent filter fades the other continents.
  - Country shapes are drawn once as a single `PatchCollection` and only recoloured with `set_array`, which keeps the year slider responsive.

### B · Wealth vs emissions (owner: Madhav)

![View B](figures/b_bubble.png)

- **Idiom.** An animated bubble chart in the style of Hans Rosling. x = GDP per person and y = CO₂ per person, both on log scales; bubble area = population; colour = continent.
- **Why.** Log–log axes show the whole wealth ladder at once, from $500 to $100k per person. Continent colours come from the colour-blind-safe Okabe-Ito palette.
- **Interaction.**
  - Play animates 1990–2022.
  - Drag a rectangle to select, shift+drag to add, click a bubble to toggle, click empty space to clear.
  - Selected countries keep their colour and draw a **trail** of their path since 1990; the rest turn grey.
  - Off-scale values (Kuwait's 1991 oil fires) are pinned to the top edge with a note instead of being dropped.

### C · Decoupling (owner: Shivam)

![View C](figures/c_decoupling.png)

- **Idiom.** Small multiples of indexed line charts, one panel for each of up to four selected countries, ordered by population. Each panel shows GDP, territorial CO₂ and consumption-based CO₂, indexed to 1990 = 100.
- **Why.**
  - **Indexing** puts an economy and its emissions on one unitless scale.
  - The **logarithmic** y-axis, shared by all panels, makes equal ratios look equal: +100% and −50% sit the same distance from the 100 line.
  - The **active basis** is drawn bold. The other basis stays visible as a faded dashed line, because the gap between the two CO₂ lines is the point of the view.
  - **Green bands** mark the years in which the country is decoupled on the active basis. They draw the decoupling flag from `metrics.py` directly, so the chart and the findings use the same rule.
- **Colour.** Black = GDP, vermilion = territorial, blue = consumption, green = decoupled. These meanings are fixed throughout the project.
- **Interaction.**
  - The view follows the selection, the year slider (a marker line and dots) and the basis toggle.
  - With more than four countries selected, it shows the four most populous and notes "+N more". With nothing selected, it shows example countries.
  - Hovering snaps the shared tooltip to the nearest year.

### D · Outsourced emissions (owner: Tanisha)

![View D](figures/d_outsourcing.png)

- **Idiom.** A scatterplot of territorial (x) against consumption-based (y) CO₂ per person, on log scales with identical limits, plus the diagonal y = x.
- **Why.** This is the heart of the project: the diagonal turns the central question into something visible at a glance.
  - A country above the line consumes more CO₂ than it emits. It is a **net importer** of emissions, and part of its footprint is emitted abroad.
  - A country below the line emits CO₂ that serves other countries' consumption.
  - The two halves are tinted and labelled.
- **Interaction.**
  - Rectangle brush into the shared selection, with the same gestures as B.
  - Hover tooltip with the net import in tonnes per person and as a percentage.
  - Selected countries keep their colour and get a name label.
  - With nothing selected, the five largest emitters of the year get small grey labels, so the plot can be read on its own.

### E · Fuel and electricity mix (owner: Saanvi)

![View E](figures/e_fuel_gbr.png)

- **Idiom.** A stacked area chart of CO₂ by fuel (coal, oil, gas, cement, flaring), plus a black line on a second axis for the low-carbon share of electricity (renewables and nuclear).
- **Why.** C and D show *whether* emissions fell; E shows *how*. It shows which fuel a cut came from, and whether clean power replaced it.
- **Interaction.**
  - The view follows the selection and shows the World when nothing is selected.
  - With several countries selected, a local menu picks which one to show without changing the shared selection.
  - A dotted line follows the year slider.
  - Hovering shows the shared tooltip for the nearest year: CO₂ by fuel, the total, and the low-carbon share.

## 6. Colour

One rule held across the project: **one colour means one thing everywhere.**

| Use | Scale | Where |
|---|---|---|
| Continents | Okabe-Ito categorical, colour-blind safe | B, D |
| Not selected or filtered out | Grey | A, B, D |
| No data | Light grey with hatching | A |
| Amounts | Sequential inferno, log | A |
| Net imports | Diverging red–blue centred on 0 | A |
| Measures | Black = GDP, vermilion = territorial, blue = consumption, green = decoupled | C (and the deck) |

Every pair of colours that must be told apart also differs in lightness, not only in hue.

## 7. Implementation and performance

The tool uses Python, pandas and geopandas for data, Matplotlib for every chart, and PyQt5 for the window. Code from the homework assignments was reused:

- the bubble chart, size legend and linked brushing (HW2);
- the GeoJSON map and blitted hover tooltips (HW3);
- argparse-based loading (HW1).

**Speed.** A full redraw of all five views took about 325 ms, over the 250 ms per-frame budget for smooth play. `BaseView.redraw()` now handles year-only changes differently:

- it keeps an image of everything that does not move (axes, grid, legends);
- each frame, it repaints only the artists that change ("blitting");
- once play stops, it does one exact full redraw.

A year step across all five views now takes about 85 ms.

## 8. Evaluation: use scenarios

Three use scenarios were run on the full five-view window. They are automated in `tests/test_scenarios.py`; details are in [`docs/testing/use_scenarios.md`](../testing/use_scenarios.md).

1. **"Is the UK's cut real?"**
   - *Steps:* click the UK on the map, then toggle the basis.
   - *Result:* the UK is decoupled in 27 of 33 years on the territorial basis but only 14 on the consumption basis, and it sits above D's diagonal.
2. **"Who imports emissions?"**
   - *Steps:* brush the rich corner of B.
   - *Result:* 21 of the 28 brushed countries with both measures are net importers in D. The map's net-import metric agrees for every one.
3. **"How was a cut achieved?"**
   - *Steps:* select the UK and press play.
   - *Result:* in E, UK coal CO₂ falls from 253 to 20 Mt while low-carbon electricity rises from 22% to 56%, at about 85 ms per frame.

The session found two bugs in the map, both now fixed:

- In the five-view layout, a click on England selected the Netherlands. The hit-test tolerance at small map sizes caught the neighbouring country.
- Changing the map metric raised an error from a stale colour bar.

Every view also has its own automated tests (`tests/test_part_a.py` … `test_part_e.py`), alongside the metrics, speed and data-pipeline tests.

## 9. Findings

All numbers are regenerated from the shared table by `scripts/findings_c.py`, `findings_d.py` and `findings_e.py`. The full tables are in `docs/view_c/`, `docs/view_d/` and `docs/view_e/`.

### Q1 · Who grew richer while cutting emissions? (View C)

- Of the 117 countries with both measures, **37 decoupled** between 1990 and 2022 on the official territorial basis. Only **26 still qualify** on a consumption basis.
- For **11 countries the cut disappears** once imports count. These include the **United States** (territorial −1%, consumption +10%), **Switzerland** (−25% against +44%) and **Belgium** (−26% against +71%).
- The 26 countries that decouple on both bases are almost all European, plus Japan and Jamaica. Even for them the consumption-based cut is usually smaller: the UK cut territorial CO₂ by 48% but consumption-based CO₂ by only 25%.

### Q2 · Who imports emissions? (View D)

- **92 of 120** countries with both measures were net importers of emissions in 2022, up from **73 of 118** in 1990. 28 of the 35 rich countries (GDP above $32k per person) are net importers.
- **23 countries switched from net exporter to net importer**, the **United States** among them: from −80 Mt in 1990 to **+505 Mt** in 2022, the largest net importer. Only 8 went the other way, among them India, Brazil, Canada and Vietnam.
- The UK imports CO₂ equal to **61%** of what it emits at home (189 Mt). Belgium imports more than it emits (132%).
- The mirror image: China is a **net exporter of 1,284 Mt**, followed by India (480 Mt) and Russia (395 Mt).

### Q3 · Do emissions keep rising with wealth? (Views B and C)

- **Across countries,** emissions per person still rise with wealth. In 2022 the median country at $32k–$64k per person emitted 7.4 t territorial and 10.4 t consumption-based, against about 1 t at $4k–$8k.
- **Within rich countries,** emissions per person have peaked and fallen. Of the 36 countries above $32k per person, 34 are more than 10% below their territorial peak; on a consumption basis, 31 of 35.
- **Trade delays and shrinks the fall.** The median peak came in 1998 on a territorial basis but 2005 on a consumption basis. In the $32k–$64k band, consumption per person is now about 40% above territorial; in 1990 the two were almost equal.
- The pattern is "rise, level off, then fall", with the fall arriving later and smaller once imports are counted.

### Q4 · What fell, and what replaced it? (View E)

For the 26 countries decoupled on both bases:

- **Coal CO₂ fell 49%** and oil 37%, but **gas rose 11%**. Part of the cut is switching from coal to gas rather than leaving fossil fuels.
- Coal was the largest single fall in 14 of the 26 countries, oil in 10.
- The median **low-carbon share of electricity rose from 32% to 62%**, by more than 5 points in 21 of 24 countries. Examples: the UK from 22% to 56%, Denmark from 3% to 81%.
- France and Sweden were already above 80% low-carbon in 1990, so their cuts came from heating, transport and industry instead.

### Q5 · Where are emissions concentrated? (View A)

- **Total:** five countries emit **61%** of the world's CO₂ (China 32%, US 14%, India 8%, Russia 5%, Japan 3%). Three countries make up half of all emissions, and 34 make up 90%. By continent: Asia 61%, North America 17%, Europe 14%.
- **Per person:** oil and gas producers lead (Qatar 36 t, Bahrain 25 t, Kuwait 23 t), against a world average of 4.5 t.
- **Cumulative since 1750:** the **US carries 25%** of all historical CO₂ and China 15%. History flips the ranking. On the map's cumulative metric, which starts in 1990, China leads with 23% against the US's 19%.

### The surprise

The country most often cited for flat emissions only looks that way because its production moved. **US territorial CO₂ fell 1% between 1990 and 2022, but its consumption-based CO₂ rose 10%.** In the same period it went from a small net exporter of emissions to the largest net importer.

## 10. Failures and changes from the plan

| Planned | What happened |
|---|---|
| A full redraw per animation frame | Too slow with five canvases (~325 ms). Replaced by blitting only the moving parts (§7). |
| Map: "214 of 218 match directly, four by hand" | The current OWID release has 223 countries. Seven territories have no Natural Earth shape of their own; they get a continent by hand and appear in every view except the map. |
| Each view loads its own data at first | Replaced by one shared pipeline (`data.py`) once it was ready. |
| One tooltip style for all views | Built after the first views existed, then adopted by all five, including the two that rebuild their axes (C and E), which needed a helper to unhook old tooltips. |
| "Shaded where GDP rises while CO₂ falls" | Made precise as a written rule (GDP ≥ +10% and CO₂ below 1990) shared by the chart and the findings. |
| Testing session | Automated as `tests/test_scenarios.py`. It found two map bugs, both fixed (§8). |

## 11. Challenges, limitations and extensions

**Challenges**

- *Five views, one frame budget.* Animating five Matplotlib canvases together needed blitting.
- *Joining three datasets.* Countries are mixed with aggregates in the OWID file, and map codes differ between sources.
- *Missing data.* Consumption estimates exist for only about 120 countries, so every view had to show what is missing rather than hide it.
- *Defining "decoupled".* Every threshold is a judgement call.

**Limitations**

- The 1990 baseline flatters post-Soviet economies: for Estonia, Latvia, Lithuania and Russia, part of the measured cut is the industrial collapse of the early 1990s.
- The 10% GDP threshold moves borderline countries such as Kyrgyzstan (+26%) and Japan (+29%) in or out of the list.
- Consumption-based estimates are modelled from trade data. Small economies swing implausibly (Malta +391%) and should not be over-interpreted.
- Fuel CO₂ in View E is territorial only.

**Extensions**

- Bilateral trade flows, to show *where* a country's imported CO₂ was emitted.
- Let users move the GDP threshold and the baseline year.
- Add methane and the other greenhouse gases.
- A web version, so anyone can explore the tool without installing Python.

## 12. Contributions

| Student | View | Shared component | Findings |
|---|---|---|---|
| Madhav Anantharam | B · Wealth vs emissions | Selection model, control bar, linking design, performance (blitting) | Linking design |
| Shloka Kandukuri | A · World map | Map geometry, country-code matching | Q5 is read from her map |
| Shivam Rastogi | C · Decoupling | Derived metrics (`metrics.py`) | Q1, Q3 |
| Tanisha Phadke | D · Outsourced emissions | Shared tooltip and highlight style | Q2 |
| Saanvi Khemka | E · Fuel and electricity mix | Data pipeline (`data.py`) | Q4, Q5 |

[Team: add who did what in the Week 1 data cleaning and the presentation.]

## 13. How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py                    # data/raw/
python main.py -i data/raw/owid-co2-data.csv -m data/raw/ne_50m_admin_0_countries.geojson
```

The full list of test and findings commands is in the project `README.md`.
