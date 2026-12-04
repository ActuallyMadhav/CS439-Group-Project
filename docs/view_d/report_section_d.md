# View D: Outsourced emissions (Tanisha Phadke)

## Purpose

View D is the trade view of the tool and the most direct answer to the project's central
question: did rich countries really cut their emissions, or did they move part of them abroad?
It is the primary view for **Question 2**: *which countries are net importers of emissions, and
how has that changed since 1990?*

Official statistics count the CO₂ emitted inside a country's borders (territorial). The
consumption-based measure instead counts the CO₂ caused by what the country consumes, wherever it
was emitted. View D plots one against the other, so the gap between the two measures becomes a
position on the screen.

## Data and derived fields

The view reads the shared table from the data pipeline (`data.py`): territorial and
consumption-based CO₂ per person, GDP per person, population and continent for every country and
year, 1990–2022. Only countries with both measures are drawn (120 in 2022). The side note says so,
rather than silently dropping the rest.

The derived quantity is **net imported CO₂ = consumption-based − territorial**. In total it is
measured in tonnes, per person in tonnes per person, and relative to territorial CO₂ in percent.
The tooltip shows it as, for example, `Net imported: +2.8 t/person (+61%, net importer)`.

## Visual design

![View D, 2022, nothing selected](d_default.png)

*Figure D1. View D in 2022 with nothing selected. Grey labels mark the five largest emitters.*

- **Idiom: scatterplot with a y = x reference line.** x = territorial CO₂ per person,
  y = consumption-based CO₂ per person. The dashed diagonal is where the two are equal. A country
  **above** it is a net importer: part of the CO₂ its consumption causes is emitted abroad. A
  country **below** it is a net exporter: part of its emissions serve other countries'
  consumption. The distance from the diagonal is the quantity the project is about, so the main
  question can be read at a glance.
- **Both axes log scale with identical limits** (0.02–100 t per person) and a square plot, so the
  diagonal is at exactly 45°. A log scale fits countries from Malawi (under 0.1 t) to Qatar (over
  35 t) on one chart. On a log scale, vertical distance from the diagonal is a *ratio*, so "+61%
  above" looks the same for a small and a large emitter.
- **Region shading and labels.** The importer side has a faint blue tint and is labelled "Net
  importers of emissions / consume more CO₂ than they emit". The exporter corner has its own
  label. A first-time reader can interpret the chart without reading a caption.
- **Colour = continent** (Okabe-Ito, colour-blind safe), the same colours as views A–C and E.
  Every point has the same size: size would compete with position, and view B already shows
  population.
- **Labels.** With nothing selected, the five largest emitters that year get small grey labels, so
  the chart is readable before the user does anything. With a selection, the selected countries
  get bold labels and the rest turn grey. The labels are placed by the shared `place_labels` (see
  below), so they never overlap each other or the region labels, even in the dense upper-right
  cluster of rich countries.
- **Year watermark and side note.** A large faint year sits behind the points. A note beside the
  plot counts net importers and exporters for the year (92 and 28 in 2022).
- **Off-scale values** (Kuwait's 1991 oil fires) are pinned to the edge and explained in the side
  note, not dropped.

![View D, 2008, seven countries selected](d_selected_2008.png)

*Figure D2. View D in 2008 with seven countries selected. The UK, France, Germany, Sweden and the
US sit above the diagonal; China and India sit below it. China's point is about 20% below the
diagonal, the high point of its net exports.*

## Interaction and linking

- **Brushing into the shared selection.** Dragging a rectangle selects the countries inside it,
  shift+drag adds them, clicking a point toggles one country and clicking empty space clears the
  selection. These are the same gestures as view B. The selection is the shared `SelectionModel`,
  so a brush in D immediately highlights the same countries on the map (A), the bubble chart (B),
  the decoupling panels (C) and the fuel-mix view (E).
- **Follows the year slider and play.** Points move with the year. During play only the parts
  that change are redrawn: the points, labels, year and counts. The diagonal, shading and help
  text stay in a cached background. In our tests a frame of view D takes about 50 ms during
  five-view play.
- **Continent filter.** Countries outside the chosen continent fade out and can no longer be
  hovered or brushed.
- **Basis toggle: deliberately ignored.** View D always shows *both* bases, because the
  comparison between them is the point of the view.
- **Details on demand.** Hovering a point shows the shared tooltip: name, year, continent, GDP per
  person, both CO₂ measures, population and the net imported CO₂ with its sign spelled out.

![Tooltip on the UK, 2022](d_tooltip.png)

*Figure D3. Hovering the United Kingdom in 2022: 4.6 t territorial, 7.3 t consumption-based, so
+2.8 t per person (+61%) is emitted abroad on its behalf.*

## Shared component: tooltip and highlight style

I also own `tooltip.py`, which gives all five views one look for details on demand and
highlighting:

- **`HoverTooltip`**: one tooltip class used by every view. The box and hover ring are drawn with
  blitting over a cached image, so hovering never triggers a full redraw. The box flips towards
  the centre so it is never clipped. Hit testing works in pixels, so log axes work. Views either
  give it points (B, D) or their own hit test: country shapes on the map (A) and snapping to the
  nearest year in C and E. `disconnect()` lets views that rebuild their axes (C, E) unhook old
  tooltips.
- **`country_text`**: the standard box (name, year, continent, GDP per person, both emission
  measures, population, plus view-specific lines), aligned in columns.
- **Highlight style**: continent colours, the grey for unselected countries and the outline
  widths, shared by every view.
- **`place_labels`**: label placement without overlaps (views B and D). Each label takes the first
  free spot around its point. In a crowd it moves further out and draws a thin leader line. Labels
  are re-placed when the window is resized.

## Findings: Question 2

The full findings, with tables, are in [`findings.md`](findings.md), generated by
`scripts/findings_d.py` from the shared table.

![Q2 figures](q2_transfers.png)

*Figure D4. (a) CO₂ emitted in one country for consumption in another, and China's part of it.
(b) The largest net importers and exporters in 1990 (hollow) and 2022 (filled).*

**Who imports.** In 2022, **92 of 120** countries are net importers. Almost every rich country is
one: 28 of the 34 countries above $32k GDP per person. The largest in absolute terms are the
United States (+505 Mt), the United Kingdom (+189 Mt), Japan, Germany, Singapore and France.
Relative to their own emissions, Switzerland (+279%) and trade hubs such as Hong Kong and
Singapore import most. The six rich exceptions (Australia, Canada, Saudi Arabia, Qatar, Bahrain
and Poland) export fuel, minerals or heavy industry.

**Who exports.** The 28 exporters are few but large. China alone (−1,284 Mt) exports more than
India, Russia, Iran, South Africa and Vietnam combined.

**How it changed since 1990.**

- CO₂ moved through trade grew **2.3×**, from about 1,260 Mt to a record 2,870 Mt. It was flat in
  the 1990s, rose steeply after 2000, dipped in the 2009 crisis and reached its highest level in
  2022.
- China drove the rise. Its net exports grew from 123 Mt in 1990 to a peak of 1,614 Mt in 2008,
  and have since eased to 1,284 Mt as more of its output serves its own consumption.
- The share of rich countries' consumption-based CO₂ emitted abroad roughly **doubled, from 7% to
  15%**.
- 23 countries switched from net exporter to net importer, most notably the **United States**:
  a small net exporter in 1990 (−2%), the largest net importer by 2022. Five switched the other
  way, including Brazil, Canada and Vietnam.

**How much of rich countries' cuts came back as imports.** Rich countries that cut territorial
CO₂ between 1990 and 2022 increased their net imports by an amount equal to **31% of their cut**,
not counting the United States. With the United States the figure is 73%, because its territorial
CO₂ barely fell (−64 Mt) while its net imports grew by 585 Mt. The UK and France lost almost half
of their cuts to imports. Germany's cut is almost entirely real. Japan and Sweden cut more on a
consumption basis than on the official basis.

**Answer to Q2.** Most of the world, and almost all of the rich world, consumes more CO₂ than it
emits. Since 1990 the gap has widened. Rich countries now have about one seventh of their
footprint emitted abroad, mainly in China. Part of their reported progress is real, and part is
CO₂ that moved to the factories that make their imports.

## Response to the proposal feedback

The professor suggested *"a visualization specifically dedicated to [imported emissions] ... for
instance, a map view of the flow of production and transport emissions."*

- **View D is that dedicated view.** Every point's distance from the diagonal is that country's
  imported or exported CO₂, and brushing carries those countries into every other view.
- **The map shows it geographically.** View A's *Net imported CO₂* metric uses a diverging scale
  centred on zero: red for net importers, blue for net exporters.
- **Why not a flow map.** Our data gives each country's *net* transfer only, not who traded with
  whom. Drawing arrows between countries would mean inventing the flows. A true flow map needs
  bilateral trade-emission data (for example the OECD's TECO2 or the Eora input–output tables),
  which we note as future work.

## Limitations

- **Consumption-based CO₂ is modelled**, from trade statistics and input–output tables. It is
  available for about 120 countries and is less certain than territorial CO₂.
- **Net, not bilateral.** As above, the data cannot say *where* a country's imported CO₂ came from.
- **Noisy early 1990s and small economies.** The years after the Soviet collapse and very
  trade-heavy economies (Hong Kong, Singapore, Luxembourg, Malta) show large swings that should not
  be over-interpreted. Belgium's 1990 values are equal on both bases, which looks like a missing
  estimate, so it is counted as balanced.
- **Per person, not total, on the axes.** The scatter compares countries fairly, but hides how
  large each country's total transfer is (the tooltip and findings give totals).
