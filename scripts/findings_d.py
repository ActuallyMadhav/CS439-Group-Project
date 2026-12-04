"""Findings for question 2 (owner: Tanisha Phadke).

    python scripts/findings_d.py -i data/raw/owid-co2-data.csv \
        -m data/raw/ne_50m_admin_0_countries.geojson -o docs/view_d

Q2  Which countries are net importers of emissions, and how has that changed
    since 1990?
        q2_net_imports.csv          one row per country: net imported CO2 in 1990 and 2022
        q2_transfers_by_year.csv    world totals per year (fixed panel of countries)
        q2_transfers.png            the two figures used in the report
        findings.md                 the written findings, with every number filled in

Net imported CO2 = consumption-based CO2 - territorial CO2 (the same quantity as the
distance from the diagonal in view D). Positive: a net importer, part of the CO2
caused by its consumption is emitted abroad. Negative: a net exporter, part of its
emissions serve other countries' consumption.

Everything is computed from the shared table (data.py), so the numbers can be
regenerated whenever the data pipeline changes.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from data import load_table
from selection import CONTINENTS, YEAR_MAX, YEAR_MIN

START, END = YEAR_MIN, YEAR_MAX          # 1990, 2022
RICH_GDP_PC = 32_000                     # same "rich" cut-off as view C's findings
TOP_N = 8                                # countries per side in the dumbbell chart
MIN_POP = 1e6                            # relative rankings skip micro-states
IMPORTER_COLOR = '#0072B2'               # view D's importer tint (Okabe-Ito blue)
EXPORTER_COLOR = '#8a4a00'               # view D's exporter label colour


def countries(df):
    """Country rows only (drops World and codes without a continent)."""
    return df[df['continent'].isin(CONTINENTS)].copy()


def with_net(df):
    d = df.dropna(subset=['co2', 'cons_co2']).copy()
    d['net_mt'] = d['cons_co2'] - d['co2']
    d['net_pc'] = d['cons_co2_pc'] - d['co2_pc']
    d['net_pct'] = 100 * d['net_mt'] / d['co2']
    return d


BALANCED_PCT = 1.0       # |net| below 1% of territorial CO2: counted as balanced


def status(net, terr):
    """importer / exporter, or balanced when the gap is within +-1% of territorial
    CO2 (Belgium 1990 has consumption exactly equal to territorial: no estimate)."""
    pct = 100 * net / terr
    return np.where(pct >= BALANCED_PCT, 'importer',
                    np.where(pct <= -BALANCED_PCT, 'exporter', 'balanced'))


# ------------------------------------------------------------------ per country
def per_country(d):
    a = d[d['year'] == START].set_index('iso3')
    b = d[d['year'] == END].set_index('iso3')
    both = a.index.intersection(b.index)
    out = pd.DataFrame({
        'country': b.loc[both, 'country'], 'continent': b.loc[both, 'continent'],
        'population_m_2022': (b.loc[both, 'population'] / 1e6).round(1),
        'gdp_pc_2022': b.loc[both, 'gdp_pc'].round(0),
        'net_mt_1990': a.loc[both, 'net_mt'].round(1), 'net_mt_2022': b.loc[both, 'net_mt'].round(1),
        'net_pc_1990': a.loc[both, 'net_pc'].round(2), 'net_pc_2022': b.loc[both, 'net_pc'].round(2),
        'net_pct_1990': a.loc[both, 'net_pct'].round(0), 'net_pct_2022': b.loc[both, 'net_pct'].round(0),
        'status_1990': status(a.loc[both, 'net_mt'], a.loc[both, 'co2']),
        'status_2022': status(b.loc[both, 'net_mt'], b.loc[both, 'co2']),
        'terr_change_mt': (b.loc[both, 'co2'] - a.loc[both, 'co2']).round(1),
    })
    out['net_change_mt'] = (out['net_mt_2022'] - out['net_mt_1990']).round(1)
    return out.reset_index().sort_values('net_mt_2022', ascending=False)


# ------------------------------------------------------------------ over time
def balanced_panel(d):
    """Countries with both measures in every year, so totals compare like with like."""
    years = d.groupby('iso3')['year'].nunique()
    return d[d['iso3'].isin(years[years == END - START + 1].index)]


def by_year(panel, rich):
    rows = []
    for year, g in panel.groupby('year'):
        r = g[g['iso3'].isin(rich)]
        rows.append(dict(
            year=year, countries=len(g), importers=int((g['net_mt'] > 0).sum()),
            imported_mt=g.loc[g['net_mt'] > 0, 'net_mt'].sum(),
            exported_mt=-g.loc[g['net_mt'] < 0, 'net_mt'].sum(),
            rich_net_mt=r['net_mt'].sum(),
            rich_share_abroad_pct=100 * r['net_mt'].sum() / r['cons_co2'].sum(),
            chn_net_mt=g.loc[g['iso3'] == 'CHN', 'net_mt'].sum()))
    return pd.DataFrame(rows).round(1)


# ------------------------------------------------------------------ figure
def plot(year_tab, pc, path):
    fig = Figure(figsize=(12, 5.2))
    a, b = fig.subplots(1, 2, gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.55))

    # (a) CO2 moved through trade each year (net exports of the net exporters; the
    # net importers' total mirrors it within a few percent), and China's part of it
    a.fill_between(year_tab['year'], 0, -year_tab['chn_net_mt'], color=EXPORTER_COLOR, alpha=0.25,
                   linewidth=0, label="of which China's net exports")
    a.plot(year_tab['year'], year_tab['exported_mt'], color=EXPORTER_COLOR, linewidth=2.4,
           label='Net exported by all net exporters')
    a.set_ylim(0, None)
    a.set_xlim(START, END)
    a.set_ylabel('CO₂ embedded in trade (million tonnes)')
    a.set_title('(a) CO₂ emitted in one country for consumption in another',
                loc='left', fontsize=10.5, weight='bold')
    a.grid(True, color='#e6e6e6')
    a.set_axisbelow(True)
    a.legend(loc='upper left', frameon=False, fontsize=9)
    n = int(year_tab['countries'].iloc[0])
    a.text(0.99, 0.02, f'{n} countries with both measures every year',
           transform=a.transAxes, ha='right', va='bottom', fontsize=8, color='#666666')

    # (b) dumbbells: largest net importers and exporters, 1990 -> 2022
    top = pd.concat([pc.nlargest(TOP_N, 'net_mt_2022'),
                     pc.nsmallest(TOP_N, 'net_mt_2022').iloc[::-1]])
    y = np.arange(len(top))[::-1]
    colors = [IMPORTER_COLOR if v > 0 else EXPORTER_COLOR for v in top['net_mt_2022']]
    b.hlines(y, top['net_mt_1990'], top['net_mt_2022'], color='#bbbbbb', linewidth=2, zorder=1)
    b.scatter(top['net_mt_1990'], y, s=36, facecolor='white', edgecolor=colors, linewidth=1.5,
              zorder=2, label=str(START))
    b.scatter(top['net_mt_2022'], y, s=46, color=colors, zorder=3, label=str(END))
    b.axvline(0, color='#444444', linewidth=1, linestyle='--')
    b.set_yticks(y, top['country'])
    b.set_xlabel('Net imported CO₂ (million tonnes, consumption − territorial)')
    b.set_title(f'(b) Largest net importers and exporters, {START} → {END}',
                loc='left', fontsize=10.5, weight='bold')
    b.grid(True, axis='x', color='#e6e6e6')
    b.set_axisbelow(True)
    leg = b.legend(loc='lower right', frameon=False, fontsize=9)
    for h in leg.legend_handles:
        h.set_edgecolor('#444444')
        h.set_facecolor('white' if h.get_label() == str(START) else '#444444')
    fig.subplots_adjust(left=0.07, right=0.98, top=0.9, bottom=0.12)
    fig.savefig(path, dpi=130)


# ------------------------------------------------------------------ findings.md
def md_table(df, formats):
    """Markdown table; formats maps column -> (header, format string)."""
    cols = list(df.columns)
    lines = ['| ' + ' | '.join(formats.get(c, (c, ''))[0] for c in cols) + ' |',
             '|' + '---|' * len(cols)]
    for r in df.itertuples(index=False):
        cells = [formats[c][1].format(v) if c in formats and formats[c][1] else str(v)
                 for c, v in zip(cols, r)]
        lines.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(lines)


TABLE_FORMATS = {
    'country': ('Country', ''), 'continent': ('Continent', ''),
    'net_mt_1990': (f'Net imported {START} (Mt)', '{:+,.0f}'),
    'net_mt_2022': (f'Net imported {END} (Mt)', '{:+,.0f}'),
    'net_pct_2022': (f'% of territorial, {END}', '{:+.0f}%'),
    'net_pc_2022': (f't per person, {END}', '{:+.1f}'),
    'terr_change_mt': (f'Territorial change {START}→{END} (Mt)', '{:+,.0f}'),
    'net_change_mt': ('Net imports change (Mt)', '{:+,.0f}'),
    'cons_change_mt': ('Consumption-based change (Mt)', '{:+,.0f}'),
}


def write_findings(out, pc, year_tab, d):
    t = year_tab.set_index('year')
    s, e = t.loc[START], t.loc[END]
    chn_peak_year = int(t['chn_net_mt'].idxmin())
    all22 = d[d['year'] == END]
    all90 = d[d['year'] == START]
    imp = pc[pc['net_mt_2022'] > 0].sort_values('net_mt_2022', ascending=False)
    exp_ = pc[pc['net_mt_2022'] < 0].sort_values('net_mt_2022')
    big = pc[pc['population_m_2022'] >= MIN_POP / 1e6]
    to_imp = pc[(pc['status_1990'] == 'exporter') & (pc['status_2022'] == 'importer')]
    to_exp = pc[(pc['status_1990'] == 'importer') & (pc['status_2022'] == 'exporter')]

    # rich countries: how much of their territorial cut reappears as net imports
    rich = pc[pc['gdp_pc_2022'] > RICH_GDP_PC]
    rich_exp = rich[rich['net_mt_2022'] < 0]
    cutters = rich[rich['terr_change_mt'] < 0].copy()
    cutters['cons_change_mt'] = cutters['terr_change_mt'] + cutters['net_change_mt']
    cut, back = -cutters['terr_change_mt'].sum(), cutters['net_change_mt'].sum()
    no_us = cutters[cutters['iso3'] != 'USA']
    cut_x, back_x = -no_us['terr_change_mt'].sum(), no_us['net_change_mt'].sum()
    us = pc[pc['iso3'] == 'USA'].iloc[0]
    examples = cutters[cutters['iso3'].isin(['USA', 'GBR', 'DEU', 'FRA', 'JPN', 'ITA', 'SWE', 'CHE', 'BEL'])]
    examples = examples.sort_values('terr_change_mt')

    def names(rows, col, fmt, n=6):
        return ', '.join(f'{r.country} ({fmt.format(getattr(r, col))})' for r in rows.head(n).itertuples())

    text = f"""# View D findings: question 2

Generated by `scripts/findings_d.py` from the shared table. Net imported CO₂ =
consumption-based − territorial CO₂, the distance from the diagonal in view D.
Positive: a **net importer** (part of the CO₂ caused by its consumption is emitted
abroad). Negative: a **net exporter** (part of its emissions serve other countries).

## Q2: Which countries are net importers of emissions, and how has that changed since 1990?

### Who imports and who exports, {END}

* **{int((all22['net_mt'] > 0).sum())} of {len(all22)}** countries with both measures are net importers;
  only {int((all22['net_mt'] < 0).sum())} are net exporters. The exporters are few but large.
* **Largest net importers (Mt):** {names(imp, 'net_mt_2022', '{:+,.0f}')}.
* **Largest net exporters (Mt):** {names(exp_, 'net_mt_2022', '{:+,.0f}')}.
  China alone exports more than the next five combined.
* **Relative to their own emissions** (countries over 1 million people), the biggest importers are
  {names(big.sort_values('net_pct_2022', ascending=False), 'net_pct_2022', '{:+.0f}%', 5)}.
  For these, consumption causes about three to five times what they emit at home: trade hubs and
  service economies, but also low emitters that import most manufactured goods.
* **Rich countries import.** Of the {len(rich)} countries above ${RICH_GDP_PC // 1000}k GDP per
  person, {len(rich) - len(rich_exp)} are net importers. The exceptions
  ({', '.join(rich_exp['country'])}) export fuel, minerals or heavy industry.

### How it changed since {START}

The trends use the {int(s['countries'])} countries with both measures in every year, so countries
entering the data do not distort them (figure (a) in `q2_transfers.png`).

| | {START} | 2000 | 2008 | 2009 | {END} |
|---|---|---|---|---|---|
| CO₂ net exported by net exporters (Mt) | {s['exported_mt']:,.0f} | {t.loc[2000, 'exported_mt']:,.0f} | {t.loc[2008, 'exported_mt']:,.0f} | {t.loc[2009, 'exported_mt']:,.0f} | {e['exported_mt']:,.0f} |
| China's net exports (Mt) | {-s['chn_net_mt']:,.0f} | {-t.loc[2000, 'chn_net_mt']:,.0f} | {-t.loc[2008, 'chn_net_mt']:,.0f} | {-t.loc[2009, 'chn_net_mt']:,.0f} | {-e['chn_net_mt']:,.0f} |
| Net importers (countries) | {int(s['importers'])} | {int(t.loc[2000, 'importers'])} | {int(t.loc[2008, 'importers'])} | {int(t.loc[2009, 'importers'])} | {int(e['importers'])} |
| Share of rich countries' consumption CO₂ emitted abroad | {s['rich_share_abroad_pct']:.0f}% | {t.loc[2000, 'rich_share_abroad_pct']:.0f}% | {t.loc[2008, 'rich_share_abroad_pct']:.0f}% | {t.loc[2009, 'rich_share_abroad_pct']:.0f}% | {e['rich_share_abroad_pct']:.0f}% |

* **CO₂ embedded in trade grew {e['exported_mt'] / s['exported_mt']:.1f}×** from {START} to {END}.
  It was roughly flat in the 1990s, rose steeply after 2000, fell in the 2009 financial crisis,
  levelled off in the 2010s and reached a record {e['exported_mt']:,.0f} Mt in {END}.
* **China drove the rise.** Its net exports grew from {-s['chn_net_mt']:,.0f} Mt in {START} to a peak of
  {-t.loc[chn_peak_year, 'chn_net_mt']:,.0f} Mt in {chn_peak_year}, after it joined the WTO in 2001.
  They have since fallen to {-e['chn_net_mt']:,.0f} Mt as more of China's output serves its own consumption.
* **Rich countries moved more of their footprint abroad.** The share of their consumption-based CO₂
  emitted in other countries roughly doubled, from {s['rich_share_abroad_pct']:.0f}% to {e['rich_share_abroad_pct']:.0f}%.
* **More countries became net importers**: {int(s['importers'])} → {int(e['importers'])}.
  {len(to_imp)} clearly switched from exporter to importer, including
  {', '.join(to_imp.sort_values('net_mt_2022', ascending=False)['country'].head(6))}.
  The United States was a small net exporter in {START} ({us.net_pct_1990:+.0f}%) and is now the largest
  net importer ({us.net_mt_2022:+,.0f} Mt).
* **{len(to_exp)} switched the other way**: {', '.join(to_exp['country'])}. These are fast-growing
  manufacturing or commodity economies. (A gap within ±{BALANCED_PCT:g}% of territorial CO₂ counts
  as balanced, not as a switch.)

### How much of rich countries' cuts came back as imports

Rich countries whose territorial CO₂ fell between {START} and {END} cut {cut:,.0f} Mt. Over the same
period their net imports grew by {back:,.0f} Mt, which is **{100 * back / cut:.0f}%** of the reported cut.
That figure is dominated by the United States, whose territorial CO₂ barely fell
({us.terr_change_mt:+,.0f} Mt) while its net imports grew by {us.net_change_mt:+,.0f} Mt. **Without the
United States, {100 * back_x / cut_x:.0f}%** of the cut was offset by more CO₂ emitted abroad.

{md_table(examples[['country', 'terr_change_mt', 'net_change_mt', 'cons_change_mt']], TABLE_FORMATS)}

The UK and France lost almost half of their cut to imports. Germany's cut is almost entirely real.
Japan's and Sweden's net imports fell, so their cuts are larger on a consumption basis. In the
United States, Belgium and Switzerland, consumption-based CO₂ rose despite a territorial cut.

## Data notes

* Consumption-based estimates exist for {len(all90)} countries in {START} and {len(all22)} in {END}
  (the Global Carbon Budget's trade-adjusted series in the OWID data). Other countries are left out.
* The data gives each country's **net** transfer only, not who traded with whom, so it cannot show
  bilateral flows (for example how much of the UK's imported CO₂ came from China).
* The early 1990s are noisy (the collapse of the Soviet Union), and small trade-heavy economies
  (Hong Kong, Singapore, Luxembourg, Malta) have large relative values that should not be
  over-interpreted.

## Tables

### Largest net importers and exporters, {END}
{md_table(pd.concat([imp.head(10), exp_.head(10)])[['country', 'continent', 'net_mt_1990', 'net_mt_2022', 'net_pct_2022', 'net_pc_2022']], TABLE_FORMATS)}

Full table: [`q2_net_imports.csv`](q2_net_imports.csv). Totals per year:
[`q2_transfers_by_year.csv`](q2_transfers_by_year.csv).

![Q2 figures](q2_transfers.png)
"""
    with open(os.path.join(out, 'findings.md'), 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('-i', '--input', required=True, help='owid-co2-data.csv')
    p.add_argument('-m', '--map', dest='map_file', required=True, help='world map (GeoJSON)')
    p.add_argument('-o', '--out', default='docs/view_d', help='output folder')
    args = p.parse_args()
    os.makedirs(args.out, exist_ok=True)

    d = with_net(countries(load_table(args.input, args.map_file)))
    pc = per_country(d)
    rich = pc.loc[pc['gdp_pc_2022'] > RICH_GDP_PC, 'iso3']
    year_tab = by_year(balanced_panel(d), rich)

    pc.to_csv(os.path.join(args.out, 'q2_net_imports.csv'), index=False)
    year_tab.to_csv(os.path.join(args.out, 'q2_transfers_by_year.csv'), index=False)
    plot(year_tab, pc, os.path.join(args.out, 'q2_transfers.png'))
    write_findings(args.out, pc, year_tab, d)
    print(f'wrote q2_net_imports.csv, q2_transfers_by_year.csv, q2_transfers.png, '
          f'findings.md to {args.out}')


if __name__ == '__main__':
    main()
