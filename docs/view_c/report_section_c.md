# View C: Decoupling chart (Shivam Rastogi)

## Purpose

View C is the time view of the tool. It answers the question behind the project's central claim: did a country's economy grow while its emissions fell, and does that still hold once emissions embedded in imports are counted? It is the primary view for **Question 1**, and its derived metrics also support **Question 3**.

A single "CO₂ fell" headline hides two things. The first is whether the economy grew at the same time. The second is whether the cut survives a change of accounting basis. View C puts GDP, territorial CO₂ and consumption-based CO₂ on one shared scale, so both can be read at a glance.

## Data and derived metrics

The view reads the shared table produced by the data pipeline (`data.py`). It adds its derived fields through the shared metrics component (`metrics.py`), which any view can use:

- **Indexing to 1990 = 100.** Each series is divided by the country's own 1990 value and multiplied by 100. This puts a country's economy and its emissions on the same unitless scale, so their paths can be compared directly. It also lets countries of very different sizes be compared side by side. 1990 is the first year of consumption-based data. Countries with no 1990 value are not indexed, and the view lists them in a note instead of dropping them silently.
- **Growth rates.** Compound annual growth since 1990, and growth from the previous year.
- **Decoupling flags.** For each country, year and basis, the metrics apply this rule:

  > A country is **absolutely decoupled** in year *Y* if its GDP is at least **10% above 1990** and its CO₂ is **below its 1990 level**.

  The 10% threshold stops an economy that merely stagnated or shrank while its emissions fell from counting as a success. The rule uses total emissions rather than emissions per person, because the climate responds to totals. If emissions rose but more slowly than GDP, the country is classed as *relatively* decoupled.

## Visual design

![View C, territorial basis, 2022](c_territorial.png)

*Figure C1. View C with China, the United States, the United Kingdom and Sweden selected, territorial basis, 2022.*

- **Idiom: small multiples of indexed line charts.** There is one panel per selected country, up to four, ordered by population. A single chart with twelve lines would be unreadable. Separate panels keep each country's three lines together, and a shared axis keeps the panels comparable.
- **Logarithmic y-axis, shared across panels.** On an index, a log scale makes equal ratios look equal: +100% and −50% are the same distance from the 100 line. China's GDP grew to about 8 times its 1990 value while the UK's emissions halved. Both stay readable on one scale, and a linear axis would flatten the UK.
- **Reference line at 100** (dashed grey). Above the line means higher than 1990, below means lower. Decoupling is the black GDP line above it and the CO₂ line below it.
- **Colour and line style.** The colours are Okabe-Ito (colour-blind safe), the same family used by every view: black for GDP, vermilion for territorial CO₂, blue for consumption-based CO₂. The **active basis** (chosen with the control bar's toggle) is drawn bold. The other basis stays visible as a faded dashed line rather than being hidden, because the gap between the two CO₂ lines is what the view exists to show.
- **Shading.** Green bands mark the years in which the country is absolutely decoupled on the active basis. The shading is a direct rendering of the decoupling flag, so the chart and the findings use the same rule.
- **Year annotation.** A dotted vertical line and dots on each series mark the year on the shared slider. A box in each panel states the change since 1990 in plain numbers, for example "1990→2022 GDP +74% CO₂ −48% (decoupled)".

![View C, consumption basis, 2008](c_consumption_2008.png)

*Figure C2. The same countries on a consumption basis in 2008. Apart from two isolated years, the UK is only steadily decoupled from 2011 instead of 1996, and in 2008 its consumption-based CO₂ is 10% above 1990.*

## Interaction and linking

- **Follows the shared selection.** View C has no selection gesture of its own. Countries clicked on the map (A), or clicked or brushed in the bubble chart (B) or the outsourcing scatter (D), get a panel here.
  - If more than four are selected, the four most populous are shown, with a note saying "+N more".
  - With nothing selected, the view shows example countries (UK, US, Germany, China). If a continent filter is set, it shows that continent's four largest economies instead.
- **Basis toggle.** Switching between territorial and consumption basis swaps which CO₂ line is bold and recomputes the shading.
- **Year slider and play.** The year marker, dots and change box follow the slider. During play only these elements are redrawn, using the team's blitting redraw, and the panels are rebuilt only when the countries or the basis change. Only the year line, the dots and the change box are redrawn on each frame; the series lines, shading and titles stay in a cached background. One animation frame of View C takes about 160 ms in `tests/test_part_c.py`, within the 250 ms frame budget.
- **Details on demand.** Hovering over a panel snaps to the nearest year and shows the team's shared tooltip (`tooltip.py`). It shows the standard country fields (name, year, continent, GDP per person, both emission measures per person, population), plus View C's three index values and the decoupling status.

## Findings

**Question 1: Which countries grew richer while cutting emissions, and does that still hold on a consumption basis?**

- Of the 117 countries with both measures, **37 decoupled** between 1990 and 2022 on the official territorial basis. Only **26 still qualify** on a consumption basis.
- For **11 countries the cut disappears** once imports are counted. These include the **United States** (territorial −1%, consumption +10%), **Switzerland** (−25% against +44%) and **Belgium** (−26% against +71%).
- Among countries that decoupled territorially, the consumption-based index is a median **12 points higher** than the territorial one. Part of the reported cut was moved abroad.
- The 26 countries that decouple on both bases are almost all European, plus Japan and Jamaica. Even for them the consumption-based cut is usually smaller. The UK cut territorial CO₂ by 48% but consumption-based CO₂ by only 25%. Sweden is a rare case where the consumption cut (−40%) is larger than the territorial one (−35%).

**Question 3: As countries get richer, do emissions per person keep rising, level off or fall?**

The answer depends on the comparison.

- **Across countries**, emissions per person still rise with wealth. In 2022 the median country with GDP per person between $32k and $64k emitted 7.4 t per person (territorial) and 10.4 t (consumption), against about 1 t in the $4k–$8k band.
- **Within rich countries**, emissions per person have peaked and fallen. Of the 36 countries above $32k per person, 34 are more than 10% below their territorial peak. On a consumption basis, 31 of 35 are.
- **Trade delays and shrinks the fall.** The median peak came in 1998 on a territorial basis but 2005 on a consumption basis. In the $32k–$64k band, the median consumption-based figure (10.4 t per person) is now about 40% above the territorial one (7.4 t). In 1990 the two were almost equal (19.9 t and 20.2 t).

The overall pattern is "rise, level off, then fall", with the fall arriving later and smaller once imported emissions are counted.

## Limitations

- **The 1990 baseline flatters post-Soviet economies.** For Estonia, Latvia, Lithuania and Russia, part of the measured decoupling is the industrial collapse of the early 1990s rather than climate policy. Indexing to 1990 cannot separate the two.
- **The 10% GDP threshold is a judgement call.** A different threshold would move borderline cases such as Kyrgyzstan (+26% GDP) or Japan (+29%) in or out of the list.
- **Consumption-based estimates exist for only about 120 countries.** Some small economies have implausible swings, for example Malta at +391%. They are reported as computed but should not be over-interpreted.
- **Q3 compares different groups of countries.** The cross-country comparison is a snapshot, not one country's path over time. The within-country peak analysis complements it.
