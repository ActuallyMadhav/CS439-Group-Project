# Testing session: three use scenarios

Milestone M4 asked for three use scenarios to be tested on the finished tool. Each scenario is a question a user brings to the tool. It is driven the way a user would drive it (clicking the map, brushing the bubble chart, toggling the basis, pressing play) on the full five-view window (`main.py`). The scenarios are automated in `tests/test_scenarios.py`, so they can be re-run after every change:

```bash
QT_QPA_PLATFORM=offscreen python tests/test_scenarios.py \
    data/raw/owid-co2-data.csv data/raw/ne_50m_admin_0_countries.geojson data/raw/owid-energy-data.csv
```

## Scenario 1: "Is the UK's cut real?"

**Steps**
1. Click the UK on the map (A).
2. Read View C on the territorial basis.
3. Switch the basis to consumption.
4. Check D, B and E.

**Expected**
- Every view shows the UK as selected.
- C shows the UK decoupled on the territorial basis, with fewer decoupled years on the consumption basis.
- In D, the UK sits above the diagonal (it is a net importer of emissions).

**Result: pass.** The UK is decoupled in 27 of 33 years on the territorial basis but only 14 on the consumption basis. It is above the diagonal and labelled in D, B highlights it, and E shows its fuel mix.

## Scenario 2: "Who imports emissions?"

**Steps**
1. Brush the rich, high-emission corner of the bubble chart (B): GDP $30k–$150k per person, 5–40 t CO₂ per person.
2. Read D.
3. Switch the map metric to *Net imported CO₂*.

**Expected**
- Most brushed countries sit above D's diagonal.
- The map's net-import colour has the same sign as D for every brushed country.

**Result: pass.** The brush picked 29 countries. Of the 28 with both measures, 21 are net importers, and the map agrees with D for every one of them.

## Scenario 3: "How was a cut achieved?"

**Steps**
1. Select the UK.
2. Press play: 1990 → 2022, stepping all five views together.

**Expected**
- Every view follows the year.
- In E, coal collapses and low-carbon electricity climbs.
- Animation stays within the 250 ms frame budget.

**Result: pass.** UK coal CO₂ fell from 253 to 20 Mt, and low-carbon electricity rose from 22% to 56%. A year step with all five views averaged about 85 ms.

## Bugs the session found (both fixed)

| Bug | Cause | Fix |
|---|---|---|
| In the five-view window, clicking England on the map selected the **Netherlands**. | The map is only about 750 px wide there. Matplotlib's hit test adds a few pixels of tolerance, so the Netherlands also counted as "hit", and it is drawn on top. | `views/map_view.py`: countries whose shape really contains the click are preferred; the tolerance only helps for tiny islands and coastlines. |
| Changing the map metric printed `NotImplementedError: cannot remove artist`. | Each metric change made a new colour bar, but the old one still listened to the map's colours and tried to redraw into its cleared axes. | `views/map_view.py`: the old colour bar is unhooked before the colours change. |

The views' own tests (`tests/test_part_a.py` … `test_part_e.py`), the speed test (`tests/test_speed.py`) and the data pipeline tests (`tests/test_data_e.py`) all pass as well.
