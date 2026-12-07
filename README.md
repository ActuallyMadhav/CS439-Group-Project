w# Did Rich Countries Really Cut Their Emissions?

CS 43900 (Fall 2026) final project by Madhav Anantharam, Shloka Kandukuri, Shivam Rastogi,
Tanisha Phadke and Saanvi Khemka.

Many rich countries report falling CO₂ emissions. This counts **territorial** CO₂: what is
emitted inside the country's borders. A country can also cut its territorial CO₂ by
importing goods that are made elsewhere. **Consumption-based** CO₂ adds the emissions in
imports and subtracts the emissions in exports. This app puts the two measures side by side
for every country from 1990 to 2022, in five linked views.

[![The full application: control bar, world map, bubble chart, decoupling chart, outsourcing scatter and fuel-mix chart. Click to watch the demo video.](docs/report/figures/all_views.png)](https://drive.google.com/file/d/1v53W74fE6i6ztLhxW1InWsq_Rd5aJbF2/view?usp=sharing)

## Demo video

▶ **[Watch the demo video on Google Drive](https://drive.google.com/file/d/1v53W74fE6i6ztLhxW1InWsq_Rd5aJbF2/view?usp=sharing)**

It walks through the three use scenarios in the real app:

1. Is the UK's cut real? Select the UK and switch between the territorial and consumption measures.
2. Who imports emissions? Brush the rich countries in the bubble chart and see them in the outsourcing view and on the map.
3. How was a cut achieved? Press Play and watch coal fall in the UK's fuel mix.

## Questions and answers

| # | Question | Answer (details in [the final report](docs/report/final_report.md)) |
|---|---|---|
| Q1 | Which countries grew their economy while cutting CO₂ (decoupling)? | 37 countries on the territorial measure, but only 26 on the consumption measure. |
| Q2 | Who imports emissions, and since when? | Net importers rose from 73 countries to 92 (of about 120). The US went from net exporter (−80 Mt) to the largest net importer (+505 Mt). |
| Q3 | When did emissions peak? | The median peak year is 1998 on the territorial measure, but 2005 on the consumption measure. |
| Q4 | What fell, and what replaced it? | In the 26 countries that decouple on both measures, coal CO₂ fell 49% and oil 37%, while gas rose 11%. The median low-carbon share of electricity went from 32% to 62%. |
| Q5 | Where are emissions concentrated? | Five countries emitted 61% of 2022 CO₂. Counted from 1750, the US emitted 25% of all CO₂ and China 15%. |

## The five views

| View | What it shows | Owner | Code |
|---|---|---|---|
| A. World map | CO₂ by country: total, per person, per GDP, net imported, or cumulative since 1990 | Shloka | `views/map_view.py` |
| B. Wealth vs emissions | Bubble chart of GDP per person against CO₂ per person; size = population, colour = continent | Madhav | `views/bubble_view.py` |
| C. Decoupling | GDP and CO₂ indexed to 1990 = 100 for up to four countries, with the decoupled years shaded | Shivam | `views/decoupling_view.py` |
| D. Outsourced emissions | Territorial vs consumption CO₂, with a y = x line separating net importers from net exporters | Tanisha | `views/outsourcing_view.py` |
| E. Fuel and electricity mix | CO₂ from coal, oil and gas, plus the low-carbon share of electricity | Saanvi | `views/fuel_mix_view.py` |

All five views share one selection:

- **Click** a country on the map, or a point in B or D, to select it. Hold **Shift** to add more.
- **Drag a box** in B or D to select every country inside it. Click empty space to clear.
- The **control bar** sets the year (with a **Play** button that animates it), the CO₂
  measure (territorial or consumption), a continent filter, and **Reset**.
- **Hover** any mark for a tooltip with that country's numbers.

## Quick start

Needs Python 3 and the packages in `requirements.txt` (pandas, geopandas, matplotlib, PyQt5, scipy).

```bash
git clone https://github.com/ActuallyMadhav/CS439-Group-Project.git
cd CS439-Group-Project
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/download_data.py      # downloads the OWID CO2 + energy data and the Natural Earth map into data/raw/
```

Run the app:

```bash
D=data/raw
python main.py -i $D/owid-co2-data.csv -m $D/ne_50m_admin_0_countries.geojson
```

Optional flags:

| Flag | Effect |
|---|---|
| `--year 2008` | Start in this year (default: 2022) |
| `--basis consumption` | Start on the consumption measure (default: territorial) |
| `--continent Europe` | Show one continent only |
| `--select GBR,SWE,USA,CHN` | Start with these countries selected (ISO-3 codes) |
| `-e <file>` | Path to `owid-energy-data.csv` (default: the folder of the CO₂ file) |
| `--screenshot out.png` | Save the whole window as a picture and exit |

Each view also runs on its own with the same flags: `main_a.py` to `main_e.py`.
`main_e.py` needs `-e`.

## Project layout

```
main.py                 the full app: control bar + five linked views
main_a.py … main_e.py   one view per window
selection.py            SelectionModel: the shared year, measure, continent and selected countries
data.py                 loads and cleans the OWID data into one table
metrics.py              derived columns: 1990 = 100 indexes, growth rates, decoupling flags
map_geometry.py         Natural Earth shapes matched to OWID country codes
tooltip.py              the shared hover tooltip and highlight style
views/                  the five views
scripts/                data download/build, and the scripts that compute each finding
tests/                  tests for each view, the shared parts, speed, and three use scenarios
docs/report/            final report and its figures
docs/view_c|d|e/        findings for Q1–Q5, with the tables and figures behind them
docs/testing/           the use-scenario testing session
docs/presentation/      the presentation script: who says what on each slide
```

**How the views are linked.** Every view has two methods:

- `draw(df)`, called once at start-up;
- `update_view(state)`, called on every change.

The views never talk to each other. Each one listens to the same `SelectionModel` and
redraws when it changes. That is what let five people build five views at the same time.

## Tests

The tests run without opening windows. Set `QT_QPA_PLATFORM=offscreen` first (PowerShell:
`$env:QT_QPA_PLATFORM='offscreen'`). On Windows, also set `PYTHONIOENCODING=utf-8`.

Most test files are scripts that take the data paths, so run them with `python`, not `pytest`:

```bash
D=data/raw
A="$D/owid-co2-data.csv $D/ne_50m_admin_0_countries.geojson"

python -m unittest discover -s tests -p 'test_data_e.py'     # data pipeline and row counts
python tests/test_part_a.py $A                               # map
python tests/test_part_b.py $A                               # bubble chart + selection
python tests/test_metrics.py $A                              # derived metrics
python tests/test_part_c.py $A                               # decoupling view
python tests/test_part_d.py $A                               # outsourcing view, brushing
python tests/test_part_e.py $A                               # fuel-mix view, tooltip
python tests/test_speed.py $A                                # redraw speed while playing
python tests/test_scenarios.py $A $D/owid-energy-data.csv    # three use scenarios on the full window
```

## Reproducing the findings

```bash
python scripts/findings_c.py -i $D/owid-co2-data.csv -m $D/ne_50m_admin_0_countries.geojson -o docs/view_c   # Q1, Q3
python scripts/findings_d.py -i $D/owid-co2-data.csv -m $D/ne_50m_admin_0_countries.geojson -o docs/view_d   # Q2
python scripts/findings_e.py -i $D/owid-co2-data.csv -m $D/ne_50m_admin_0_countries.geojson \
    -e $D/owid-energy-data.csv -o docs/view_e                                                                # Q4, Q5
```

Each script writes a `findings.md` and the tables and figures behind it into the output
folder.

Take report screenshots without `offscreen`, because Qt's offscreen mode does not draw
widget text.

## Data

- **CO₂, GDP and population:** Our World in Data
  ([`owid-co2-data.csv`](https://github.com/owid/co2-data)).
- **Fuel and electricity mix:** Our World in Data
  ([`owid-energy-data.csv`](https://github.com/owid/energy-data)).
- **Country shapes:** Natural Earth 1:50m admin-0 countries.

Notes:

- The app covers 1990–2022 because consumption-based CO₂ starts in 1990 and GDP ends in
  2022. That is 223 countries plus the World total.
- About 120 countries have consumption-based estimates. The others are drawn grey, or
  left out with a note.
- A country counts as **decoupled** when its GDP has grown at least 10% since 1990 and its
  CO₂ is below its 1990 level. This uses totals, not per-person values.
- The map's cumulative metric adds up emissions from 1990. The Q5 shares of all CO₂ ever
  emitted use OWID's cumulative figure, which starts in 1750.
- Natural Earth draws seven small territories as part of France, the Netherlands or
  Australia: Guadeloupe, Martinique, French Guiana, Réunion, Mayotte, Bonaire and
  Christmas Island. They are given a continent by hand in `data.py` but have no map shape.
