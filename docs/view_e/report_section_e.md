# View E: Fuel and electricity mix (Saanvi Khemka)

## Purpose

View E complements the territorial and consumption-based comparisons by showing how the composition of domestic CO₂ emissions and electricity generation evolved between 1990 and 2022. It helps investigate whether reductions in emissions coincide with declining fossil-fuel emissions and a transition towards low-carbon electricity.

## Data and derived metrics

The shared data pipeline combines Our World in Data CO₂ and energy datasets with Natural Earth geographic information. Records are restricted to 1990–2022, joined by country code and year, and checked for duplicate country-year pairs. World is retained as a separate OWID aggregate rather than calculated from the country rows. The pipeline also computes GDP per capita, territorial and consumption-based emissions per capita, and net imported CO₂ for use by the other views.

View E uses coal, oil, gas, cement and flaring CO₂ emissions (million tonnes) and the percentage of electricity generated from low-carbon sources. The latter includes renewables and nuclear power. These variables represent different quantities and should not be interpreted as components of the same total.

## Visual design

- **Stacked area chart:** Year is encoded on the horizontal axis and fuel-specific emissions on the left vertical axis. Coloured areas show the contribution of each source and the combined magnitude of the displayed sources.
- **Overlaid line:** A black line represents the low-carbon electricity share on a separate right vertical axis fixed at 0–100%. This allows the electricity transition and emissions trajectory to be examined together.
- **Year marker:** A dotted vertical line identifies the year selected in the shared control bar.
- **Legend:** A combined legend distinguishes the five emissions categories and the electricity line.

## Interaction and linking

View E follows the shared SelectionModel. With no country selected, it displays World. When countries are selected, it displays one country at a time; a dropdown permits switching among multiple selected countries without altering the shared selection. The year marker follows the common slider, and the axes are rebuilt only when the displayed country changes. The territorial/consumption toggle and continent filter do not directly change the fuel-specific series, which represent domestic emissions.

## Findings

Insert the verified answers to Questions 4 and 5 here after checking the original question wording and the generated evidence in `evidence.md` and `endpoint_changes.csv`.

## Limitations

The displayed fuel categories may not sum exactly to published total CO₂. Missing fuel values are rendered as zero by the current visualization, which may understate emissions where observations are absent; missing electricity observations remain gaps. Low-carbon electricity share is not the low-carbon share of all energy consumption. The two vertical axes have different units, so intersections between the line and stacked areas have no quantitative meaning. Observed co-movement does not establish a causal effect of electricity generation on total emissions.

## Validation

The repository includes synthetic and real-data pipeline tests and View E tests covering the default World view, linked country selection, local dropdown selection, year marker updates and animation performance. Record actual final test results after running the tests locally.

## Final validation

The final shared data table contains 7,392 rows, representing
223 country codes and the World aggregate over 33 years
(1990-2022). No duplicate country-year entries were found.

All four data pipeline unit tests passed. All automated View E
tests also passed. The measured animation rendering time was
54 milliseconds per frame, below the 250-millisecond
performance budget.

The integrated five-view application launched successfully.

## Final research findings

- [Question 4: Fuel and electricity transition](findings_q4.md)
- [Question 5: Global emissions concentration](findings_q5.md)

## Reproducibility

The numerical evidence can be regenerated using:

    python scripts/build_data.py
    python scripts/findings_e.py
    python scripts/findings_q5.py

The analysis scripts, numerical tables and supporting figures
are included in the repository.
