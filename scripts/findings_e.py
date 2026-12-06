"""Findings for questions 4 and 5 (view E and the map, owner: Saanvi Khemka).

    python scripts/findings_e.py -i data/raw/owid-co2-data.csv \
        -m data/raw/ne_50m_admin_0_countries.geojson -e data/raw/owid-energy-data.csv \
        -o docs/view_e

Q4  When a country did cut emissions, which fuel declined, and did low-carbon
    electricity replace it?   (the countries decoupled on both bases, metrics.py)
Q5  Where are total, per-person and cumulative emissions concentrated today?

Outputs: findings.md, q4_fuel_change.csv, q5_concentration_2022.csv
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pandas as pd

import metrics
from data import WORLD, load_table

FIRST, LAST = 1990, 2022
FUELS = [('coal_co2', 'Coal'), ('oil_co2', 'Oil'), ('gas_co2', 'Gas'), ('cement_co2', 'Cement')]
MIN_POP = 1e6          # per-person ranking: leave out micro-states


def md_table(df, digits=0):
    cols = list(df.columns)
    out = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)]
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if pd.isna(v) else
                                     (f'{v:,.{digits}f}' if isinstance(v, float) else str(v))
                                     for v in r) + ' |')
    return '\n'.join(out)


def q4(df):
    s = metrics.decoupling_summary(metrics.add_metrics(df), LAST)
    both = s[s.category == metrics.BOTH].set_index('iso3')
    a = df[(df.year == FIRST) & df.iso3.isin(both.index)].set_index('iso3')
    b = df[(df.year == LAST) & df.iso3.isin(both.index)].set_index('iso3')
    rows = pd.DataFrame({'country': both.country})
    for key, label in FUELS:
        rows[f'{label} 1990 Mt'] = a[key]
        rows[f'{label} 2022 Mt'] = b[key]
    rows['Low-carbon elec 1990 %'] = a.low_carbon_share_elec
    rows['Low-carbon elec 2022 %'] = b.low_carbon_share_elec
    change = pd.DataFrame({label: b[key] - a[key] for key, label in FUELS})
    rows['Largest fall'] = change.idxmin(axis=1)
    rows['Largest fall Mt'] = change.min(axis=1)
    totals = {label: (a[key].sum(), b[key].sum()) for key, label in FUELS}
    return rows.sort_values('Largest fall Mt'), totals


def q5(df, raw):
    last = df[(df.year == LAST) & (df.iso3 != WORLD)].set_index('iso3')
    since90 = df[df.iso3 != WORLD].groupby('iso3').co2.sum()       # the map's "cumulative"
    r = raw[(raw.year == LAST) & raw.iso_code.notna()].set_index('iso_code')   # drop regions
    out = pd.DataFrame({
        'country': last.country, 'continent': last.continent,
        'total_Mt': last.co2, 'share_%': 100 * last.co2 / last.co2.sum(),
        'per_person_t': last.co2_pc, 'population_M': last.population / 1e6,
        'cumulative_since_1990_Mt': since90.reindex(last.index),
        'cumulative_since_1750_Mt': r.cumulative_co2.reindex(last.index),
    })
    out['cum_1990_share_%'] = 100 * out.cumulative_since_1990_Mt / out.cumulative_since_1990_Mt.sum()
    out['cum_1750_share_%'] = 100 * out.cumulative_since_1750_Mt / out.cumulative_since_1750_Mt.sum()
    return out.sort_values('total_Mt', ascending=False)


def countries_for(shares, level):
    """How many of the largest emitters it takes to reach `level` % of the total."""
    c = shares.sort_values(ascending=False).cumsum()
    return int((c < level).sum() + 1)


def main():
    p = argparse.ArgumentParser(description='Findings for questions 4 and 5 (view E, map)')
    p.add_argument('-i', '--input', required=True)
    p.add_argument('-m', '--map', dest='map_file', required=True)
    p.add_argument('-e', '--energy', required=True)
    p.add_argument('-o', '--out', default='docs/view_e')
    args = p.parse_args()
    os.makedirs(args.out, exist_ok=True)

    df = load_table(args.input, args.map_file, args.energy)
    countries = df[df.iso3 != WORLD]
    raw = pd.read_csv(args.input, usecols=['iso_code', 'year', 'cumulative_co2'])

    fuel, totals = q4(countries)
    fuel.round(1).to_csv(os.path.join(args.out, 'q4_fuel_change.csv'))
    conc = q5(countries, raw)
    conc.round(2).to_csv(os.path.join(args.out, f'q5_concentration_{LAST}.csv'))

    # ---- Q4 numbers
    pct = {k: 100 * (v[1] / v[0] - 1) for k, v in totals.items()}
    fall_counts = fuel['Largest fall'].value_counts()
    lc = fuel[['Low-carbon elec 1990 %', 'Low-carbon elec 2022 %']].dropna()
    lc_up = (lc['Low-carbon elec 2022 %'] > lc['Low-carbon elec 1990 %'] + 5).sum()
    already = lc[lc['Low-carbon elec 1990 %'] >= 80]
    q4_table = fuel[['country', 'Largest fall', 'Largest fall Mt',
                     'Low-carbon elec 1990 %', 'Low-carbon elec 2022 %']].reset_index(drop=True)

    # ---- Q5 numbers
    top5 = conc.head(5)
    pp = conc[conc.population_M >= MIN_POP / 1e6].sort_values('per_person_t', ascending=False).head(5)
    cum = conc.sort_values('cum_1750_share_%', ascending=False).head(5)
    world_pp = conc.total_Mt.sum() * 1e6 / (conc.population_M.sum() * 1e6)
    cont = conc.groupby('continent').total_Mt.sum().sort_values(ascending=False)
    cont_share = (100 * cont / cont.sum()).round(0)
    cont_share = cont_share[cont_share > 0]          # e.g. Antarctica's research stations

    text = f"""# View E and map findings: questions 4 and 5

Generated by `scripts/findings_e.py` from the shared table (`data.py`) and `metrics.py`.

## Q4: When a country did cut emissions, which fuel declined, and did low-carbon electricity replace it?

The {len(fuel)} countries that decoupled on **both** bases, 1990→{LAST} (Q1's defensible list):

| Fuel | {FIRST} Mt | {LAST} Mt | Change |
|---|---|---|---|
""" + '\n'.join(f'| {k} | {v[0]:,.0f} | {v[1]:,.0f} | {pct[k]:+.0f}% |' for k, v in totals.items()) + f"""

* **Coal fell most** in {int(fall_counts.get('Coal', 0))} of the {len(fuel)} countries,
  oil in {int(fall_counts.get('Oil', 0))}{', gas in ' + str(int(fall_counts.get('Gas', 0))) if fall_counts.get('Gas', 0) else ''}.
* **Gas rose** overall ({pct['Gas']:+.0f}%): part of the cut is switching coal to gas.
* **Low-carbon electricity:** median share {lc['Low-carbon elec 1990 %'].median():.0f}% → {lc['Low-carbon elec 2022 %'].median():.0f}%.
  It grew by more than 5 points in {lc_up} of {len(lc)} countries.
  {len(already)} were already above 80% low-carbon in {FIRST} ({', '.join(fuel.loc[already.index, 'country'])}):
  their cuts came from heating, transport and industry, not from the power grid.
* Caveat: Russia's large oil fall (and part of the cuts in Estonia, Latvia, Lithuania and
  Bulgaria) reflects the economic collapse of the early 1990s, not only climate policy.

{md_table(q4_table)}

Full table: `q4_fuel_change.csv`.

## Q5: Where are total, per-person and cumulative emissions concentrated today?

* **Total, {LAST}:** five countries emit **{top5['share_%'].sum():.0f}%** of the world's CO₂
  ({', '.join(f"{r.country} {r['share_%']:.0f}%" for _, r in top5.iterrows())}).
  {countries_for(conc['share_%'], 50)} countries make half of all emissions,
  {countries_for(conc['share_%'], 90)} make 90%.
* **By continent:** """ + ', '.join(f'{k} {v:.0f}%' for k, v in cont_share.items()) + f""".
* **Per person** (countries over 1 million people): oil and gas producers lead,
  {', '.join(f"{r.country} {r.per_person_t:.0f} t" for _, r in pp.iterrows())},
  against a world average of **{world_pp:.1f} t**.
* **Cumulative since 1750** (historical responsibility):
  {', '.join(f"{r.country} {r['cum_1750_share_%']:.0f}%" for _, r in cum.iterrows())}.
  The US, not China, carries the largest historical share.
* The map's *Cumulative* metric counts from 1990 (the project window). On that basis the
  top three are """ + ', '.join(f"{r.country} {r['cum_1990_share_%']:.0f}%" for _, r in
                               conc.sort_values('cum_1990_share_%', ascending=False).head(3).iterrows()) + f""".

Full table: `q5_concentration_{LAST}.csv`.
"""
    with open(os.path.join(args.out, 'findings.md'), 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'wrote findings to {args.out}/')


if __name__ == '__main__':
    main()
