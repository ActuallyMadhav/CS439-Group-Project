# Use scenarios

Our proposal timeline promised "three use scenarios tested by the team" (milestone M4), and the
professor's feedback asked what they are. These are the three. Each one follows a real user
with a real question through several linked views, so together they exercise every view, every
interaction and all five project questions:

| Scenario | User | Project questions | Views used |
|---|---|---|---|
| 1. Did the UK really halve its emissions? | Journalist checking a government claim | Q1, Q2, Q4 | A, C, D, E |
| 2. Where did the emissions go? | Student researching trade and climate | Q2, Q5 | A, B, D |
| 3. Does getting richer mean emitting more? | Economics student | Q3, Q1 | B, C, D |

All numbers below come from the shared data table (OWID CO₂ and energy data, 1990–2022), so a
tester can check each "you should see" step against the screen. Start the tool with all five views:

```bash
python main.py -i data/raw/owid-co2-data.csv -m data/raw/ne_50m_admin_0_countries.geojson
```

Press **Reset** before each scenario.

---

## Scenario 1: Did the UK really halve its emissions?

**User.** A journalist has read the official claim that the UK has almost halved its CO₂ since
1990 while its economy grew. They want to know whether the claim holds once imports are counted,
and how the cut was achieved.

**Answers.** Q1 (grew richer while cutting, on both bases?), Q2 (net importer?), Q4 (which fuel
fell, and what replaced it?).

| # | Action | View | You should see |
|---|---|---|---|
| 1 | Click the UK on the map. | A → all | The UK gets a black outline on the map, a bold label in B and D, a panel in C, and E switches to the UK. |
| 2 | Drag the year slider to 2022 and read the UK panel. | C | Box reads `1990→2022 GDP +74% CO₂ -48% (decoupled)`. The black GDP line is above 100 and the bold territorial line is far below it. Green shading covers most years. **The official claim holds on the territorial basis.** |
| 3 | Switch **Basis** to *Consumption-based CO₂*. | C | The blue consumption line becomes bold and the box changes to `CO₂ -25%`. The cut is about half as large once imports count. |
| 4 | Move the slider to 2008. | C | Box reads `1990→2008 GDP +50% CO₂ +10% (not decoupled)`. On a consumption basis the UK was *above* its 1990 level in 2008. Steady shading only starts in 2011. |
| 5 | Hover over the UK point (year 2022). | D | The UK sits above the diagonal. Tooltip: territorial 4.6 t, consumption 7.3 t per person, `Net imported: +2.8 t/person (+61%, net importer)`. |
| 6 | Press **Play** and watch the UK point in D. | D | The UK moves down and left over time but stays above the diagonal throughout. The gap grows from +11% in 1990 to +61% in 2022. |
| 7 | Switch the map metric to *Net imported CO₂*. | A | The UK is red (net importer), on a diverging scale centred on zero. |
| 8 | Read the stacked area, then hover over 1990 and 2022. | E | Coal (blue band) collapses from 253 Mt to 20 Mt (−92%). Gas grows until 2004 and then falls. The low-carbon electricity line rises from 22% to 56%. |

**Insight.** The UK's cut is real but smaller than the headline. Territorial CO₂ fell 48%, but
the CO₂ caused by UK consumption fell only 25%, and the UK imports more embedded CO₂ every
decade. The real reduction came mostly from replacing coal power with gas and then low-carbon
electricity.

**Pass criteria for testing**

- [ ] One click on the map updates all five views.
- [ ] The basis toggle changes C (bold line, box, shading), the colours in A and the y axis in B.
- [ ] The tooltips in D and E show the numbers above.
- [ ] E's dropdown is hidden when one country is selected.

---

## Scenario 2: Where did the emissions go?

**User.** A student writing about trade and climate wants to see which countries make goods for
other countries' consumption, and whether this has changed since 1990.

**Answers.** Q2 (net importers and exporters, change since 1990), Q5 (where emissions are
concentrated today).

| # | Action | View | You should see |
|---|---|---|---|
| 1 | Set the year to 2022 with nothing selected. | D | Grey labels on the five largest emitters: China, United States, India, Russia, Japan. The side note reads 120 countries: 92 net importers, 28 net exporters. |
| 2 | Switch the map metric to *Net imported CO₂*. | A | Europe, North America and Japan are red (net importers). China, India, Russia, South Africa and Vietnam are blue (net exporters). Countries with no consumption estimate are hatched grey. |
| 3 | Drag a rectangle around the points below the diagonal in D. | D → all | All net exporters in the rectangle become the selection. Bold labels appear in B and D, C shows the four most populous with a "+N more" note, and E offers them in its dropdown. |
| 4 | Hover over China. | D | Tooltip shows China as a net exporter: consumption 7.3 t per person, territorial 8.2 t (−11%). In total that is about 1,280 Mt of CO₂ emitted for other countries' consumption, the largest in the world. |
| 5 | Press **Reset**, click the United States in B, then set the year to 1990 and press **Play**. | B, D | In 1990 the US sits just *below* the diagonal (net exporter, −2%). It hovers around the diagonal in the 1990s, stays above it from 1998 (+5% in 2008) and ends 2022 at +10%, the largest net importer in absolute terms (+505 Mt). |
| 6 | Switch the map metric to *Total CO₂*, then *CO₂ per person*, then *Cumulative CO₂ since 1990*. | A | Total CO₂: China is darkest. Per person: the Gulf states (Qatar, Bahrain, Kuwait, UAE, Saudi Arabia) and Brunei are darkest. Cumulative: China (about 221,000 Mt since 1990) and the US (about 183,000 Mt) are far ahead of Russia, India and Japan. Where emissions are concentrated depends on the measure. |

**Insight.** Trade in embedded CO₂ has more than doubled. Net exporters sent about 1,260 Mt of
CO₂ abroad in 1990 and about 2,870 Mt in 2022. The number of net importers rose from 73 of 118
countries to 92 of 120. The big exporters are China, India and Russia, and India switched from
importer to exporter over the period. Most rich countries are on the importing side, and the
United States switched from exporter to importer.

**Pass criteria for testing**

- [ ] Brushing in D selects exactly the points inside the rectangle. Shift+drag adds to the selection, a click toggles one country, and a click on empty space clears.
- [ ] Emitter labels appear only when nothing is selected, and no labels overlap.
- [ ] The map's diverging scale for net imports is centred on zero, and no-data countries are hatched.
- [ ] Play runs smoothly through 1990–2022 with all five views open.

---

## Scenario 3: Does getting richer mean emitting more?

**User.** An economics student has heard of the idea that emissions per person rise with
income, then level off and fall. They want to test it and see which rich countries truly
decoupled.

**Answers.** Q3 (do emissions per person keep rising with wealth?), Q1 (decoupling on both bases).

| # | Action | View | You should see |
|---|---|---|---|
| 1 | Set the year to 1990 and press **Play**. | B | Bubbles move right as countries grow richer. China's large bubble climbs steeply from about 2 t to 8 t per person. The richest countries (top right) drift *down* over time. |
| 2 | Stop at 2022 and drag a rectangle around the countries above $40k GDP per person. | B → all | About two dozen rich countries are selected. C shows the four most populous, E shows the first one in its list, and D shows where each sits against the diagonal. |
| 3 | Switch **Basis** between territorial and consumption-based, then look at D. | B, D | In 2022 the median country above $40k per person emits 8.0 t territorial but 13.6 t on a consumption basis, so in B the rich group moves up on the consumption basis. D always shows both bases: 18 of the 23 rich countries are above the diagonal. The exceptions (Australia, Canada, Norway, Qatar, Saudi Arabia) are fuel and resource exporters. |
| 4 | Press **Reset**, set the basis back to territorial, then click Switzerland, Belgium, Sweden and the United States on the map. | A → C | All four get a panel in C, and all four show decoupled shading by 2022. |
| 5 | Switch to the consumption basis. | C | Switzerland (CO₂ −25% → +44%), Belgium (−26% → +71%) and the US (−1% → +10%) lose their decoupling. Sweden keeps it (−40% on a consumption basis, a larger cut than its territorial −35%). |
| 6 | Hover over Switzerland in D. | D | Net imported +10.5 t per person (+279%). Most of Switzerland's footprint is emitted abroad. |

**Insight.** Across countries, emissions per person still rise with wealth, and on a
consumption basis rich countries emit much more than their official figures show. Within rich
countries, emissions per person have peaked and fallen. But 11 of the 37 countries that
decoupled on the territorial basis lose that status once imports are counted, including the
United States, Switzerland and Belgium. Sweden shows that genuine decoupling is possible.

**Pass criteria for testing**

- [ ] Play animates B (with trails for selected countries) and moves the year marker in C and E.
- [ ] Brushing in B and clicking bubbles set the same shared selection as the map and D.
- [ ] C shows at most four panels, with a note naming how many more are selected.
- [ ] The basis toggle changes B's y axis and C's bold line and shading together. D does not change, because it always shows both bases.

---

## Running the Week 4 testing session

1. Each teammate runs one scenario they did not build, from a fresh start, following only the table.
2. For every step, note: did the view show what the table says? Was it obvious what to do? How long did it take?
3. Log anything that fails or confuses in the team issue list with the scenario and step number (for example "S2.3: brush also selected a hidden country").
4. Re-run the failed steps after fixes, before the final demo. The demo itself can follow Scenario 1, which tells the project's central story in about two minutes.
