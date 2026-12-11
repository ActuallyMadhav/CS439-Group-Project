# Did Rich Countries Really Cut Their Emissions?

CS 43900 Fall 2026 · Final Project Report

Madhav Anantharam · Shloka Kandukuri · Shivam Rastogi · Tanisha Phadke · Saanvi Khemka

Code: https://github.com/ActuallyMadhav/CS439-Group-Project · Demo video: https://drive.google.com/file/d/1v53W74fE6i6ztLhxW1InWsq_Rd5aJbF2/view?usp=sharing

![The finished tool: the shared control bar, then View A (world map), View B (wealth vs emissions), View C (decoupling), View D (outsourced emissions) and View E (fuel and electricity mix). China, the United States, the United Kingdom and Sweden are selected.](figures/all_views.png)

## 1. Presentation of the data

### 1.1 The topic and why it matters

Our project is about climate and economic development, and in particular about one claim that is repeated in news coverage, in government reports and in climate negotiations: that wealthy countries have managed to grow their economies while cutting their carbon emissions. This is called *decoupling*, and it is often presented as the main evidence that climate policy works. The United Kingdom is the textbook example. Between 1990 and 2022 its GDP grew by 74%, while the CO₂ emitted inside its borders fell by 48%.

The catch is in the words "inside its borders". Official statistics, including the numbers countries report under the UN climate framework, count only *territorial* emissions: the CO₂ released by power stations, factories, cars and homes within a country. They do not count the CO₂ released abroad to make the goods that the country imports. Researchers therefore also estimate *consumption-based* emissions, which follow the goods instead of the chimneys:

> consumption-based CO₂ = territorial CO₂ − CO₂ embedded in exports + CO₂ embedded in imports

A laptop made in China and sold in the UK is the simplest example. Its manufacturing emissions count toward China's territorial total, but toward the UK's consumption total. If a rich country closes its heavy industry and imports the same products from elsewhere, its territorial emissions fall even though the emissions caused by its consumption may not have fallen at all.

This matters for two reasons. First, if part of a rich country's reported cut was simply moved to factories in other countries, the planet gained less than the headline suggests. Second, the exporting countries, which are often poorer, carry emissions that serve someone else's consumption, which matters when the world argues about who should cut how much. Our central question was therefore: **did rich countries really cut their emissions, or did they partly move them abroad by importing goods made elsewhere?**

### 1.2 Where the data comes from

We used three open datasets, all of which are free to download and well documented.

| File | Source | Contents | Size |
|---|---|---|---|
| `owid-co2-data.csv` (primary) | Our World in Data, github.com/owid/co2-data | One row per country per year, 1750–2024: territorial and consumption-based CO₂, CO₂ by fuel (coal, oil, gas, cement, flaring), per-person and per-GDP rates, GDP and population | 14 MB, 50,411 rows × 79 columns |
| `owid-energy-data.csv` | Our World in Data, github.com/owid/energy-data | Electricity generation by source (coal, gas, nuclear, hydro, solar, wind), 1900–2025 | 9 MB, 23,377 rows × 130 columns |
| `ne_50m_admin_0_countries.geojson` | Natural Earth, via github.com/nvkelso/natural-earth-vector | Country borders and continent labels | 3 MB, 242 shapes |

Our World in Data (OWID) compiles its CO₂ file mainly from the Global Carbon Project, and its consumption-based estimates come from the Global Carbon Budget, which models them from international trade data. OWID's energy file is built from the Energy Institute's Statistical Review of World Energy and Ember. Natural Earth is a public-domain map dataset widely used in cartography. We found the OWID files while looking for a dataset that had both emission measures side by side for many countries, and chose Natural Earth because we had already used its country shapes in Homework 3. A script in the repository (`scripts/download_data.py`) downloads all three files, so anyone can reproduce our work.

### 1.3 What we found interesting about the dataset

The first thing that caught our attention was that OWID publishes both measures in the same table, which almost no other public source does. Most charts in the press show only territorial emissions, so the consumption column immediately suggested a question that the usual charts cannot answer.

The second was how much the dataset connects. Alongside the two CO₂ measures it has GDP and population, which let us relate emissions to wealth, and CO₂ broken down by fuel, which lets us ask *how* a cut was achieved. The separate energy file adds the electricity mix, so we could check whether falling coal emissions were replaced by low-carbon power or by gas. In other words, the data supports a full story: who cut, whether the cut was real, how it was done, and who carries the emissions instead.

The third was the shape of the data, which turned out to set many of our design decisions. National emissions span five orders of magnitude, from a few thousand tonnes for small island states to more than 11 billion tonnes for China, so linear scales are useless. Consumption-based estimates start only in 1990 and exist for only about 120 countries, so missing data had to be treated as part of the story rather than hidden. And the file mixes real countries with aggregates such as "Asia", "High-income countries" and "International shipping", which had to be separated carefully.

### 1.4 Questions for the visualization

From this, we wrote down five questions, each tied to one view that answers it best:

| # | Question | Primary view |
|---|---|---|
| Q1 | Which countries grew richer while cutting emissions, and does that still hold on a consumption basis? | C · Decoupling |
| Q2 | Which countries are net importers of emissions, and how has that changed since 1990? | D · Outsourced emissions |
| Q3 | As countries get richer, do emissions per person keep rising, level off or fall? | B · Wealth vs emissions |
| Q4 | When a country did cut emissions, which fuel declined, and did low-carbon electricity replace it? | E · Fuel and electricity mix |
| Q5 | Where are total, per-person and cumulative emissions concentrated today? | A · World map |

The questions are deliberately connected. A user who finds a decoupled country in Q1 should be able to carry the same country into Q2 to see whether its cut was partly outsourced, and into Q4 to see what actually fell. This is why we built one tool with linked views rather than five separate charts.

## 2. Goals and objectives

### 2.1 Overall objective

Our proposal stated the objective as: *give users a tool to judge whether falling emissions reflect real reductions or emissions moved abroad through trade.* The expected insight was a defensible list of countries that truly decoupled growth from emissions, the size of each country's outsourced emissions, and an explanation, through the fuel mix, of how genuine reductions were achieved.

Every concrete goal below serves that objective. The five views each answer one question; the shared selection lets the user carry the same countries through all five questions, which is what turns a comparison of two numbers into a convincing argument; and the findings turn the tool's answers into specific, checkable numbers.

### 2.2 Specific goals and action items

The proposal set five milestones and gave every team member action items for each two-week block. The table below lists the goals from the proposal and what we delivered.

| Goal from the proposal | Delivered |
|---|---|
| **M1. Shared foundation:** a tidy shared table, a selection model and a main window | `data.py` builds one country-year table from all three files; `selection.py` holds the shared `SelectionModel`; `main.py` opens the five-view window. |
| **M2. All five views on real data;** the year slider drives A and B; selecting in A highlights in B | Done, and extended: the year drives all five views, and selecting in any of A, B or D highlights in every view. |
| **M3. Fully linked:** selection and basis toggle reach all five views; tooltips everywhere | Done. One shared tooltip module is used by all five views. |
| **M4. Feature complete:** smooth animation, final legends and labels, three use scenarios tested | Done. Animation went from about 325 ms to about 85 ms per frame; the three scenarios are automated in `tests/test_scenarios.py`. |
| **M5. Final:** bugs fixed, findings for all five questions, report and demo | Done: findings scripts for Q1–Q5, this report, a presentation and a recorded demo video. |
| **A · World map:** choropleth with five metrics, diverging scale for net imports, click to select, no-data styling | All delivered as planned. |
| **B · Wealth vs emissions:** animated bubble chart, size legend, continent colours, play, trails, brushing | All delivered as planned. |
| **C · Decoupling:** small multiples indexed to 1990, shading where GDP rises while CO₂ falls, basis toggle | Delivered, with the shading made precise as a written rule (§2.3). |
| **D · Outsourced emissions:** scatter with the diagonal, brushing, labels for the largest emitters | All delivered as planned. |
| **E · Fuel and electricity mix:** stacked area, low-carbon electricity line, World when nothing is selected | Delivered, with a local menu to choose between several selected countries. |
| **Shared components:** derived metrics, map geometry, tooltip style, data pipeline, tests on row counts | All delivered; `metrics.py`, `map_geometry.py`, `tooltip.py`, `data.py`, `tests/test_data_e.py`. |

### 2.3 How our goals changed, and why

Our goals stayed close to the proposal, but four things changed once we were working with the real data and the real code.

**The decoupling rule became precise.** The proposal said that View C would be "shaded where GDP rises while CO₂ falls". When Shivam implemented it, this turned out to be too loose: a country whose GDP grew by 0.5% and whose CO₂ fell by 0.1% in one year would count, and the result jumped around from year to year. We replaced it with a written rule used everywhere: a country is *absolutely decoupled* in a year if its GDP is at least 10% above its 1990 level **and** its CO₂ is below its 1990 level. The same function in `metrics.py` draws the green shading in View C and produces the counts for Q1, so the chart and the findings can never disagree. This change was needed to meet the goal of a *defensible* list of decoupled countries.

**Testing became automated.** The proposal planned a manual testing session with three use scenarios. We ran those scenarios, but we also turned them into a test script that drives the real five-view window the way a user would: clicking the map, brushing the bubble chart, toggling the basis and pressing play. This let us re-run them after every change, and it found two real bugs (§5.4).

**Performance became its own work item.** The proposal assumed that Matplotlib would be fast enough to animate all five views. It was not, and making it fast enough took a dedicated piece of work (§4.7).

**The country count and map matching changed.** The proposal said 218 countries, 214 of which matched the map directly and four by hand. The current OWID release has 223 countries, and seven of them (Guadeloupe, Martinique, French Guiana, Réunion, Mayotte, Bonaire and Christmas Island) are drawn by Natural Earth as part of France, the Netherlands or Australia. We gave them a continent by hand so that they appear in every view, but they have no shape of their own on the map.

## 3. Team structure

### 3.1 How the work was split

We split the work by view, so that every team member owned one visualization end to end (design, implementation, legends, tooltips, findings and the report material for it), plus one shared component that the rest of the team depended on. This gave every person a visible piece of the final tool and a clear area of responsibility.

| Student | View owned | Shared component | Findings |
|---|---|---|---|
| Madhav Anantharam | B · Wealth vs emissions | Selection model and control bar; the view contract; performance (blitting) | Linking design |
| Shloka Kandukuri | A · World map | Map geometry and country-code matching | Q5 is read from the map |
| Shivam Rastogi | C · Decoupling | Derived metrics: 1990 indexes, growth rates, decoupling flags | Q1, Q3 |
| Tanisha Phadke | D · Outsourced emissions | Shared tooltip and highlight style; the combined five-view window | Q2 |
| Saanvi Khemka | E · Fuel and electricity mix | Data pipeline: loading, cleaning, merging | Q4, Q5 |

In the final weeks, work was also shared across these lines. Tanisha connected the views into the first combined five-view window and added map click-to-select. Shivam took on integration tasks in the final week: rectangle brushing and largest-emitter labels in D, the shared tooltip in E, the findings scripts for Q2, Q4 and Q5, the automated use-scenario tests, the two map fixes they found, and the demo video. Everyone took part in the presentation.

### 3.2 How we collaborated

The most important collaboration decision was technical: **no view is allowed to call another view.** Every view implements the same two methods: `draw(df)`, called once with the shared table, and `update_view(state)`, called whenever the shared state changes. All of them listen to one `SelectionModel` and change the state only through its setters. Because of this contract, the five views could be built at the same time, in separate files, by different people, and none of them could break or block another. The proposal identified the two components that everyone depended on (the shared data table and the selection model) and scheduled them first; once they existed, the views were independent.

We worked in one GitHub repository. Each person worked on their own branch (for example `madhav-view-bubble`, `saanvi-data-view-e`, `shivam-view-decoupling`), and finished work was merged into `main` through pull requests. Before views were merged, each person also wrote a standalone window for their view (`main_a.py` to `main_e.py`) and their own test file, so they could develop and test without waiting for the others. Shared decisions, such as the colour rules and the definition of decoupling, were agreed in group discussions and then written into the shared modules so they would be applied the same way everywhere.

## 4. Design and implementation

### 4.1 Overall design

The tool is a single desktop window, built with PyQt5, that holds five Matplotlib views, a shared control bar and one shared country selection (Figure 1). The layout follows the sketch in our proposal: the map and the bubble chart on the first row, the decoupling chart and the outsourcing scatter on the second, and the fuel mix across the full width at the bottom.

The control bar holds a year slider with a play button, a switch between the territorial and the consumption basis, a continent filter and a reset button. All five views follow these controls. Clicking countries on the map, or clicking and brushing in the bubble chart or the outsourcing scatter, sets one shared list of selected countries; every view then draws the selected countries in colour and in front, and greys out the rest. Hovering any mark in any view shows the same style of tooltip with the country's name, the year, both emission measures, GDP per person and population.

We chose this design because our questions are connected. A user who is curious about the UK should be able to click it once and then read its decoupling (C), its outsourcing (D), its place on the wealth ladder (B), its fuel mix (E) and its colour on the map (A), without selecting it five times. Linked views are what make the territorial-versus-consumption comparison convincing rather than anecdotal: the same countries can be followed through every question.

### 4.2 Data processing

The shared pipeline (`data.py`, by Saanvi) turns the three source files into one tidy country-year table that every view reads. It performs five steps.

First, it **keeps only real countries.** The OWID file mixes 223 countries with 36 aggregate rows such as "World", "Asia", "High-income countries" and "International shipping". The pipeline keeps rows with a valid three-letter ISO code that does not start with `OWID`, and keeps "World" separately as a reference for View E. Second, it **restricts the time window to 1990–2022**, because consumption-based CO₂ starts in 1990 and GDP ends in 2022, and every view uses at least one of the two.

Third, it **joins the data to the map.** Countries are matched on their ISO-3 code against Natural Earth's `ADM0_A3` field (by Shloka, in `map_geometry.py`), with a small table for the codes that differ between the two sources. The seven territories without their own shape get their continent by hand. Fourth, it **derives new fields**: GDP per person, CO₂ per person on both bases, net imported CO₂ (consumption minus territorial), and the low-carbon share of electricity, merged from the energy file by country and year. Fifth, it **validates the result**: it refuses duplicate country-year rows, and `tests/test_data_e.py` checks the row counts. The final table covers 223 countries plus the World over 33 years.

Missing data needed particular care. Only about 120 countries have consumption-based estimates, so nearly half of the countries are missing exactly the measure our project is about. We decided early that missing data would never be silently dropped: on the map these countries are drawn in light grey with hatching, in the scatter they are left out with a note giving the count, and in the decoupling chart the consumption line is simply absent.

### 4.3 Derived metrics

The derived metrics (`metrics.py`, by Shivam) are shared by View C and by the findings scripts. For every country they add each series indexed to 1990 = 100, the compound annual growth rate since 1990, the year-on-year growth rate, and the decoupling flags. Indexing to 1990 puts an economy and its emissions on one unitless scale, so that "GDP rose by 74% while CO₂ fell by 48%" becomes two lines that can be compared directly.

The decoupling flag implements the rule from §2.3: GDP at least 10% above 1990 and CO₂ below its 1990 level, computed separately for each basis. We used totals rather than per-person values because the climate only responds to total emissions: a country whose population grows fast can lower its emissions per person while its total keeps rising. Two small but real bugs had to be fixed along the way. The growth rate came out as 0 for 1990 instead of "undefined", because Python evaluates `1 ** NaN` as 1, so it is now masked for the base year. And the threshold `100 × 1.1` evaluates to 110.00000000000001 in floating point, which made countries at exactly +10% fail the rule, so the comparison now has a small tolerance. The metrics are covered by their own test file (`tests/test_metrics.py`).

### 4.4 The five views and the reasons for their encodings

**View A, the world map (Shloka).** A choropleth of the metric chosen in a local menu: total CO₂, CO₂ per person, CO₂ per unit of GDP, net imported CO₂, or cumulative CO₂ since 1990. A map is the natural idiom for "where" questions (Q5), and it gives every user an immediate entry point: most people can find their own country. Amounts use a sequential colour map on a logarithmic scale, because national totals span five orders of magnitude and a linear scale would show only China and the US. Net imports change sign, so that metric uses a diverging scale centred on zero, with red for net importers and blue for net exporters. Each metric keeps one fixed colour scale across all years and both bases, so that colours can be compared from frame to frame while the animation plays. Countries are drawn once as one Matplotlib `PatchCollection` and only recoloured with `set_array` when the year changes, which keeps the slider fast.

**View B, wealth vs emissions (Madhav).** An animated bubble chart in the style of Hans Rosling's Gapminder: x is GDP per person, y is CO₂ per person, both on logarithmic axes, bubble area is population and colour is the continent. Log–log axes show the whole wealth ladder at once, from about $500 to more than $100,000 per person, and make the relationship between wealth and emissions roughly linear, which is what Q3 asks about. Area encodes population because it is a magnitude that should be perceived as "how big", and a size legend shows the scale. When countries are selected, each draws a trail of its path since 1990, so the user can see whether a country moved up (more emissions) or right and down (richer with fewer emissions). Off-scale values, such as Kuwait's 1991 oil fires, are pinned to the top edge with a note instead of being dropped.

**View C, decoupling (Shivam).** Small multiples of indexed line charts, one panel for each of up to four selected countries, ordered by population. Each panel shows GDP (black), territorial CO₂ (vermilion) and consumption-based CO₂ (blue), all indexed to 1990 = 100. Small multiples with a shared axis let the user compare countries without lines from different countries crossing each other. The y-axis is logarithmic so that equal ratios look equal: +100% and −50% sit the same distance from the 100 line, which a linear axis would distort. The basis currently chosen is drawn bold and the other stays visible as a faded dashed line, because the gap between the two CO₂ lines *is* the point of the view. Green bands mark the years in which the country is decoupled on the active basis. Switching the basis moves the bands, which shows Q1's answer in a single click.

**View D, outsourced emissions (Tanisha).** A scatterplot of territorial CO₂ per person (x) against consumption-based CO₂ per person (y), on log scales with identical limits, plus the diagonal y = x. This is the heart of the project, because the diagonal turns the central question into something visible at a glance. A country above the line consumes more CO₂ than it emits at home: it is a net importer of emissions, and part of its footprint is emitted abroad. A country below the line emits CO₂ that serves other countries' consumption. The two halves are tinted and labelled so that the user does not need to remember which side is which. With nothing selected, the five largest emitters of the year are labelled in grey, so the plot can be read on its own.

**View E, fuel and electricity mix (Saanvi).** A stacked area chart of CO₂ by fuel (coal, oil, gas, cement and flaring), with a black line on a second axis for the low-carbon share of electricity (renewables and nuclear). C and D show *whether* emissions fell; E shows *how*. A stacked area shows both the total and each fuel's part of it, which is what Q4 needs: a falling total could hide a rising fuel. The low-carbon line answers the second half of Q4, whether clean power replaced the fuel that fell. With nothing selected, E shows the whole World; with several countries selected, a local menu picks which one to show without changing the shared selection.

### 4.5 Colour

We followed one rule across the project: **one colour means one thing everywhere.**

| Use | Colours | Where |
|---|---|---|
| Continents | Okabe-Ito categorical palette (colour-blind safe) | B, D |
| Not selected, filtered out | Grey | A, B, D |
| No data | Light grey with hatching | A |
| Amounts | Sequential `inferno`, logarithmic | A |
| Net imports | Diverging red–blue, centred on zero | A |
| Measures | Black = GDP, vermilion = territorial, blue = consumption, green = decoupled | C, and the presentation |

Continents use the Okabe-Ito palette because it was designed to stay distinguishable for the most common forms of colour blindness, and the same continent has the same colour in every view. Amounts use `inferno`, a perceptually uniform sequential map that runs from light to dark, so "darker means more" reads correctly and still works in greyscale. Net imports use a diverging map because the sign is the message: white means balanced, and the two hues are clearly different. For the measures, we chose vermilion and blue for territorial and consumption because they differ in both hue and lightness and are a colour-blind-safe pair, and kept black for GDP so that it stands apart from both. Grey always means "not selected" or "no data", never a value. Every pair of colours that has to be told apart also differs in lightness, not only in hue.

### 4.6 Interaction

Interaction was implemented on top of what we built in the homework assignments: the bubble chart, size legend and linked brushing from Homework 2, the GeoJSON map and hover tooltips from Homework 3, and argparse-based loading from Homework 1.

**Selection.** Clicking a country on the map toggles it in the shared selection, and clicking the ocean clears it. In B and D, dragging a rectangle selects every country inside it (implemented with Matplotlib's `RectangleSelector`), shift+drag adds to the selection, clicking a point toggles it and clicking empty space clears it. These gestures are the same in both views, so a user only has to learn them once.

**Shared controls.** The year slider and play button step every view through 1990–2022 at four years per second. The basis switch changes which CO₂ measure A, B and C use. The continent filter greys out countries outside one continent, and in the bubble chart they can no longer be picked. Reset returns everything to the start.

**Details on demand.** The shared tooltip module (`tooltip.py`, by Tanisha) gives every view the same tooltip and the same red hover ring. Each view only has to say which mark is under the mouse and what text to show. The tooltip is drawn with blitting, so moving the mouse does not redraw the chart. Views C and E rebuild their axes when the selection changes, so they needed a helper that unhooks the old tooltip first; without it, every rebuild left a stale tooltip listening to the mouse.

### 4.7 Performance

The proposal assumed that redrawing all five views on every animation frame would be fast enough. It was not: a full redraw of all five Matplotlib canvases took about 325 ms, more than the 250 ms frame budget we needed for four years per second. Madhav solved this in the shared base class: when only the year changes, `BaseView.redraw()` keeps a saved image of everything that does not move (axes, gridlines, legends and labels) and repaints only the marks that change, a Matplotlib technique called blitting. When play stops, it does one exact full redraw. A year step across all five views now takes about 85 ms, and `tests/test_speed.py` checks that it stays within budget.

### 4.8 Testing

Each view has its own test script (`tests/test_part_a.py` to `test_part_e.py`), which builds the view on the real data and checks its behaviour: for example, that brushing in D selects the right countries, that hovering shows a tooltip, and that the decoupling shading matches the metrics. There are also tests for the metrics, the data pipeline, the animation speed, and the three use scenarios on the full window. The use-scenario tests are described with the results in §6.

## 5. Challenges

### 5.1 Five views and one frame budget

Our most significant technical difficulty was speed. Matplotlib is designed to draw high-quality static figures, not to animate five canvases at once. Our first full five-view window was visibly sluggish when playing the animation and when dragging the slider. We measured it rather than guessing: about 325 ms per frame. The fix (§4.7) required every view to mark which of its artists move and which do not, which touched every view's code, so we did it through the shared base class rather than five separate fixes. The result is about four times faster.

### 5.2 Joining three datasets

Combining three sources was harder than the proposal's "moderate" estimate suggested. The OWID file mixes countries with aggregates that look like countries; some map codes differ between OWID and Natural Earth; and seven territories exist in the data but not as separate shapes on the map. Each of these needed explicit handling in the pipeline and in the map geometry, and each was checked by a test so that a later change could not quietly break it. Once the shared pipeline was ready, we also had to switch each view from the quick loader it had used during early development to the shared table, which surfaced small differences in column names and missing-value handling that had to be fixed view by view.

### 5.3 Missing data and defining "decoupled"

Only about 120 countries have consumption-based estimates, so the measure our project is about is missing for almost half of the countries. Every view therefore had to show what was missing without letting it look like a low value, which is why we used hatching on the map and explicit notes elsewhere. Defining decoupling was a judgement call. Any threshold changes the list of countries, and a 1990 baseline flatters post-Soviet economies, whose emissions fell after the industrial collapse of the early 1990s rather than because of climate policy. We addressed this by writing the rule down, applying it in one place, and stating its limitations with the findings (§7.1).

### 5.4 Bugs found in testing

The automated use scenarios found two real bugs that individual view tests had missed, because they only appeared in the full five-view window. First, clicking England on the map selected the Netherlands. In the combined window the map is only about 750 pixels wide, Matplotlib's hit test adds a few pixels of tolerance, and the Netherlands, which is drawn on top, counted as a hit. We fixed it by preferring the shape that actually contains the click, using the tolerance only for tiny islands. Second, changing the map's metric raised an error, because the old colour bar was still listening to the map's colours and tried to redraw itself after its axes had been cleared. We fixed it by unhooking the old colour bar first. Both fixes are covered by the scenario tests.

### 5.5 Organization and management of the team

Working as five people on one code base raised its own problems. The first was dependencies: nobody could build a view on real data until the shared table and the selection model existed. The proposal's plan to build these two components first, and the rule that views never call each other, kept this from blocking the team, and each person could develop against their own standalone window in the meantime.

The second was integration. Each person developed on a branch, and merging five branches that all touched shared files (the tooltip module, the base view, the main window) produced merge conflicts that had to be resolved carefully so that nobody's work was lost. Most of the integration work happened in the last two weeks, later than the milestone plan intended, which compressed the time available for polishing.

The third was coordination of the final tasks. In the final week, several of us worked on the remaining items (brushing in D, the remaining findings and the report) at the same time on separate branches, which produced overlapping versions that had to be compared and reconciled before merging. Clearer ownership of each remaining task, written down in a shared checklist, would have avoided this duplicated effort.

## 6. Outcome

### 6.1 Overall result

We built every view and every interaction promised in the proposal, linked through one shared selection, with an animation that runs smoothly across all five views. The tool answers all five questions, and each answer is backed by a findings script that recomputes the numbers from the same shared table that the views draw, so the numbers in this report can be regenerated with one command. The figures in this section are screenshots of the real tool.

### 6.2 Q1: Who grew richer while cutting emissions? (View C)

Of the 117 countries with both measures, **37 decoupled between 1990 and 2022 on the official, territorial basis, but only 26 still qualify on a consumption basis.** For 11 countries the cut disappears once imports are counted.

![View C with four countries selected, on the territorial basis. By 2022 all four count as decoupled: the UK since the mid-1990s, Belgium since 2008, Switzerland since 2011 and the United States from 2020.](figures/c_lose_territorial.png)

![The same four countries after switching to the consumption basis. The green bands almost vanish. US consumption-based CO₂ is 10% above 1990, Switzerland's 44% and Belgium's 71%, even though their territorial emissions fell. The UK remains decoupled, but its cut shrinks from 48% to 25%.](figures/c_lose_consumption.png)

These two screenshots are the clearest single result of the project. On the territorial basis, all four countries look like success stories. One click on the basis switch shows that the United States (territorial −1%, consumption +10%), Switzerland (−25% against +44%) and Belgium (−26% against +71%) did not cut the emissions caused by their consumption at all; the cut moved abroad. The 26 countries that decouple on both bases are almost all European, plus Japan and Jamaica. Even for them the consumption-based cut is usually smaller, as the UK shows.

![View C with its default selection (China, the US, the UK and Sweden). China's GDP and emissions rise together, so it never decouples; Sweden decouples on both bases.](figures/c_decoupling.png)

### 6.3 Q2: Who imports emissions? (View D)

**92 of 120 countries with both measures were net importers of emissions in 2022, up from 73 of 118 in 1990.** 23 countries switched from net exporter to net importer since 1990, and only 8 went the other way.

![View D in 1990 with the US, the UK and China selected. All three sit close to the diagonal: their territorial and consumption-based emissions were nearly equal.](figures/d_usa_1990.png)

![View D in 2022. The US and the UK have moved above the diagonal (net importers), and China has moved below it (net exporter).](figures/d_usa_2022.png)

Playing the animation in View D shows the main story of Q2 as movement: in 1990 the rich countries sat almost on the diagonal, and over the following three decades they drifted above it while China drifted below it. The United States changed most: from a small net exporter (−80 Mt) in 1990 to the largest net importer in the world (+505 Mt) in 2022. China is the mirror image, a net exporter of 1,284 Mt, followed by India (480 Mt) and Russia (395 Mt). The UK imports CO₂ equal to 61% of what it emits at home.

![Net imported CO₂ (consumption minus territorial, in Mt) for six large economies, 1990–2022, from the Q2 findings script. The US rises from below zero to about +500 Mt; China's net exports grow to well over 1,000 Mt and peak in the late 2000s.](figures/q2_net_imports_trend.png)

![The rich group brushed in View B (GDP $35k–$90k and 4–12 t CO₂ per person), shown in View D. 18 of the 19 countries with both measures sit above the diagonal.](figures/d_rich_selected_2022.png)

The brushing result above is the linked-view workflow from our second use scenario: the user selects "rich countries" by dragging a box in the bubble chart, and the outsourcing scatter immediately shows that almost all of them are net importers.

![View A with the net imported CO₂ metric in 2022. Red countries are net importers, blue countries net exporters; hatched countries have no consumption estimate.](figures/a_net_imports_2022.png)

The map shows the same result geographically: Western Europe, North America and Japan are red, while China, India, Russia, South Africa and the major oil and gas producers are blue. The hatching makes it clear how much of Africa and Central Asia has no consumption estimate at all.

### 6.4 Q3: Do emissions keep rising with wealth? (Views B and C)

The answer depends on how one looks. **Across countries, emissions per person still rise with wealth; within rich countries, they have peaked and fallen, but later and less once trade is counted.**

![View B in 1990 with five countries selected. Emissions per person rise with GDP per person across the whole wealth ladder.](figures/b_1990.png)

![View B in 2022 with the brushed rich group selected. The trails show their paths since 1990: most moved right (richer) and down (lower emissions per person).](figures/b_rich_selected_2022.png)

In 2022 the median country with $32k–$64k per person emitted 7.4 t of territorial CO₂ per person (10.4 t on a consumption basis), against about 1 t for countries at $4k–$8k. But following each rich country over time tells a different story: of the 36 countries above $32k per person, 34 are now more than 10% below their territorial peak, and 31 of 35 below their consumption peak. The trails in View B show this as a hook: up and to the right in the 1990s, then down. The selection of 20 countries also shows a limitation of the view: their labels overlap and become hard to read (§7.2).

![Median CO₂ per person by GDP-per-person band, in 1990 and 2022, on both bases, from the Q3 findings script.](figures/q3_wealth_curve.png)

Trade delays and shrinks the fall. The median peak year for rich countries was 1998 on a territorial basis but 2005 on a consumption basis, and in the $32k–$64k band consumption per person is now about 40% above territorial, whereas in 1990 the two were almost equal. The pattern is "rise, level off, then fall", with the fall arriving later and smaller once imports are counted.

### 6.5 Q4: What fell, and what replaced it? (View E)

For the 26 countries that decoupled on both bases, **coal CO₂ fell by 49% and oil by 37%, but gas rose by 11%**, while the median low-carbon share of electricity **rose from 32% to 62%**.

![View E for the United Kingdom: coal (blue) almost disappears after 2012, while the low-carbon share of electricity (black line) rises from 22% to 56%.](figures/e_fuel_gbr.png)

![View E for Denmark: coal CO₂ falls from 24 Mt to 4 Mt, and the low-carbon share of electricity rises from 3% to 81%.](figures/e_denmark.png)

The UK and Denmark show the two halves of the answer. In both, the cut came mainly from coal, and low-carbon power grew to replace it. Coal was the largest single fall in 14 of the 26 decoupled countries, and oil in 10. But the rise in gas shows that part of the cut is a switch from coal to a cleaner fossil fuel rather than a move away from fossil fuels. France and Sweden were already above 80% low-carbon electricity in 1990, so their cuts had to come from heating, transport and industry instead.

![View E with nothing selected shows the World: total emissions keep rising, with coal growing most, while the low-carbon share of electricity stays between about 32% and 39%.](figures/e_world.png)

### 6.6 Q5: Where are emissions concentrated? (View A)

**Five countries emit 61% of the world's CO₂** (China 32%, US 14%, India 8%, Russia 5%, Japan 3%). Three countries make up half of all emissions, and 34 make up 90%.

![View A, total territorial CO₂ in 2022 on a logarithmic sequential scale. China, the US, India and Russia are darkest.](figures/a_map.png)

![View A, CO₂ per person in 2022. The ranking changes: the Gulf states, North America, Australia and Russia lead, and India, which is the third-largest emitter in total, is light.](figures/a_per_person_2022.png)

![View A, cumulative CO₂ since 1990. China leads this metric, followed by the US.](figures/a_cumulative_2022.png)

The three map metrics give three different answers to "who emits the most", which is exactly why the map has a metric menu. In total, Asia emits 61%, North America 17% and Europe 14%. Per person, oil and gas producers lead (Qatar 36 t, Bahrain 25 t, Kuwait 23 t), against a world average of about 4.5 t. Historically the ranking flips: counted from 1750 using OWID's cumulative series, the US carries 25% of all CO₂ ever emitted and China 15%. The map's own cumulative metric starts in 1990, where China leads with 23% against the US's 19%, so the two numbers must not be confused.

### 6.7 The surprise, and the full window

The result that surprised us most was the United States. **US territorial CO₂ fell by 1% between 1990 and 2022, so it counts as decoupled on paper, but its consumption-based CO₂ rose by 10%.** Over the same period it went from a small net exporter of emissions to the largest net importer. The country often cited for stable emissions only looks that way because part of its production moved abroad.

![The full window in 2008 on the consumption basis, with the UK, the US, China and Sweden selected: every view follows the same year, basis and selection. In 2008 the UK is not yet decoupled on the consumption basis, and the overlapping UK and US labels in B and D show the label-placement limitation discussed in §7.2.](figures/all_views_2008_consumption.png)

### 6.8 How the results match our objectives

The proposal promised three insights: a defensible list of countries that truly decoupled, the size of each country's outsourced emissions, and an explanation of how genuine reductions were achieved. We delivered all three. The list of 26 countries that decouple on both bases is defensible because the rule is written down, applied in one function, and reproducible from a script. The size of outsourced emissions is shown per person in View D and in total on the map, and listed for every country by the Q2 script. And View E, together with the Q4 findings, shows that genuine reductions came mainly from coal, partly replaced by low-carbon electricity and partly by gas.

## 7. Discussion

### 7.1 Did we meet our objectives?

We believe we met the main objective. A user can open the tool, click a country, and within a few seconds see whether its reported cut survives once trade is counted, how large its outsourced emissions are, and which fuel its cut came from. The three use scenarios, which were written before the tool was finished, all pass on the final version. Every view and interaction listed in the proposal was delivered, and the findings answer all five questions with specific numbers.

We should also be clear about what the tool does not prove. Consumption-based emissions are estimates modelled from trade data, not measurements; small economies swing implausibly (Malta's consumption-based CO₂ rose by 391%) and should not be over-interpreted. The 10% GDP threshold moves borderline countries such as Kyrgyzstan (+26%) and Japan (+29%) in or out of the list. The 1990 baseline flatters post-Soviet economies such as Estonia, Latvia, Lithuania and Russia, where part of the measured cut is the industrial collapse of the early 1990s. And View E's fuel breakdown is territorial only, because OWID does not publish consumption-based emissions by fuel. We state these limits next to the findings so that a reader can judge them.

### 7.2 Critical assessment

Some parts of the design work better than others. Views C and D are the strongest: each makes one comparison visible at a glance, and the basis switch in C and the diagonal in D carry the central argument almost on their own. The shared selection works well, and the rule that views never call each other paid off both in development and in testing.

The bubble chart is the weakest view when many countries are selected: with 20 selected, the labels overlap and become unreadable (Figure in §6.4). A label-placement algorithm, or labelling only on hover when more than a few countries are selected, would fix this. Five views in one window is also a lot to take in on a laptop screen; on a small display the map and charts become cramped, and a user new to the topic does not know where to start. A guided first step, such as opening with the UK selected and a short note explaining the two measures, would make the tool easier to approach. Finally, the tool is a desktop application, so anyone who wants to use it must install Python and the libraries first.

### 7.3 What we learned

Technically, we learned how far Matplotlib can be pushed as an interactive library. Blitting, `PatchCollection` recolouring and careful management of event callbacks made it responsive enough for five linked animated views, but each of these had to be done deliberately, and the default way of drawing would not have worked. We also learned that small numerical details, like `1 ** NaN == 1` or a threshold that is off by 10⁻¹⁴, can silently change the answer to a research question, which is why every result is tied to a test.

In terms of design, we learned that the hardest decisions were not about which chart to draw but about definitions: what counts as decoupled, which baseline year to use, how to show data that is missing. Writing those decisions down once, and using them in every view and every finding, did more for the credibility of the results than any visual choice. We also learned that a shared colour rule (one colour, one meaning) is easy to state and surprisingly hard to keep across five people's code.

As a team, we learned the value of an explicit interface between people's work. The `draw`/`update_view` contract and the single selection model let five people work in parallel with very little coordination, and the moments where we had problems (merge conflicts in shared files, duplicated work at the end) were exactly the places where that contract did not apply.

### 7.4 What we would do differently

If we started again, we would integrate earlier. Most of the merging happened in the final two weeks, so bugs that only appear in the combined window, like the map click bug, were found late. Building the combined window in week one, even with placeholder views, and running the use-scenario tests from then on would have surfaced these problems sooner. We would also write the decoupling rule and the colour rules into the proposal itself, since both changed during the project and had to be applied retroactively. And we would keep a shared checklist of remaining tasks with one owner each, to avoid the duplicated effort of the final week.

### 7.5 Possible extensions

The most valuable extension would be **bilateral trade flows**. Our tool shows how much CO₂ a country imports, but not where it was emitted. With bilateral data, the map could draw flows from producer to consumer, showing for example how much of the UK's imported CO₂ comes from China. A second extension would let users **change the decoupling definition**: move the GDP threshold and the baseline year, and watch the list of decoupled countries change, which would turn our main limitation into an exploration feature. A third would add **other greenhouse gases**, such as methane and nitrous oxide, which matter especially for agricultural economies. Finally, a **web version** built with a browser library such as D3 or Vega would let anyone explore the tool without installing Python.

## Appendix A. Software and data

**Dependencies.** Python 3 with pandas, geopandas, Matplotlib, PyQt5 and SciPy (listed in `requirements.txt`). The tool runs on macOS, Windows and Linux.

**Data.** The data is not stored in the repository. `scripts/download_data.py` downloads the three files into `data/raw/`:

- `owid-co2-data.csv`, from https://github.com/owid/co2-data
- `owid-energy-data.csv`, from https://github.com/owid/energy-data
- `ne_50m_admin_0_countries.geojson`, Natural Earth 1:50m countries, from https://github.com/nvkelso/natural-earth-vector

**Install and run.**

```
git clone https://github.com/ActuallyMadhav/CS439-Group-Project.git
cd CS439-Group-Project
python -m venv .venv
source .venv/bin/activate          (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
python scripts/download_data.py
python main.py -i data/raw/owid-co2-data.csv -m data/raw/ne_50m_admin_0_countries.geojson
```

Optional flags: `--year 2008`, `--basis consumption`, `--continent Europe`, `--select GBR,SWE,USA,CHN`, and `--screenshot out.png` (save the window and exit). Each view also runs alone with `main_a.py` to `main_e.py`.

**Tests and findings.** The test scripts in `tests/` and the findings scripts in `scripts/` take the same data paths; the exact commands are in the project `README.md`. The findings scripts write their tables and figures into `docs/view_c/`, `docs/view_d/` and `docs/view_e/`.

**Demo video.** https://drive.google.com/file/d/1v53W74fE6i6ztLhxW1InWsq_Rd5aJbF2/view?usp=sharing

## Appendix B. References

1. Ritchie, H., Rosado, P. and Roser, M. *CO₂ and Greenhouse Gas Emissions.* Our World in Data. Dataset: https://github.com/owid/co2-data
2. Our World in Data. *Energy dataset.* https://github.com/owid/energy-data
3. Friedlingstein, P. et al. (2023). Global Carbon Budget 2023. *Earth System Science Data*, 15, 5301–5369.
4. Peters, G. P., Minx, J. C., Weber, C. L. and Edenhofer, O. (2011). Growth in emission transfers via international trade from 1990 to 2008. *Proceedings of the National Academy of Sciences*, 108(21), 8903–8908.
5. Natural Earth. *Admin 0 – Countries, 1:50m.* https://www.naturalearthdata.com
6. Okabe, M. and Ito, K. (2008). *Color Universal Design (CUD): How to make figures and presentations that are friendly to colorblind people.* https://jfly.uni-koeln.de/color/
7. Rosling, H. *Gapminder Tools.* https://www.gapminder.org/tools/
8. Munzner, T. (2014). *Visualization Analysis and Design.* CRC Press.
9. Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95.
