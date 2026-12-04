"""Generate descriptive evidence for View E from the shared country-year table."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'view_e'
FUELS = ['coal_co2','oil_co2','gas_co2','cement_co2','flaring_co2']
FIELDS = ['co2','cons_co2', *FUELS, 'low_carbon_share_elec']

def main():
    df = pd.read_csv(ROOT / 'data/processed/shared_table.csv', low_memory=False)
    OUT.mkdir(parents=True, exist_ok=True)
    a = df[df.year == 1990].set_index('iso3')
    b = df[df.year == 2022].set_index('iso3')
    result = pd.DataFrame({'country': b.country})
    for col in FIELDS:
        result[col+'_1990'] = a[col]
        result[col+'_2022'] = b[col]
        result[col+'_change'] = b[col]-a[col]
        if col != 'low_carbon_share_elec':
            result[col+'_pct_change'] = 100*(b[col]-a[col])/a[col].where(a[col]>0)
    result.to_csv(OUT/'endpoint_changes.csv', float_format='%.4f')
    examples = result.reindex(['OWID_WRL','GBR','SWE','USA','CHN'])
    lines = ['# View E: descriptive evidence (1990–2022)', '', 'CO₂ values are in million tonnes; electricity shares are percentages and changes are percentage points. Missing values are not replaced with zero.', '', '| Country | CO₂ 1990 | CO₂ 2022 | Coal change | Oil change | Gas change | Low-carbon 1990 | Low-carbon 2022 | Change (pp) |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    cols = ['co2_1990','co2_2022','coal_co2_change','oil_co2_change','gas_co2_change','low_carbon_share_elec_1990','low_carbon_share_elec_2022','low_carbon_share_elec_change']
    for _, r in examples.iterrows():
        lines.append('| '+str(r.country)+' | '+' | '.join('NA' if pd.isna(r[c]) else f'{r[c]:.2f}' for c in cols)+' |')
    paired = result.drop(index='OWID_WRL', errors='ignore').dropna(subset=['co2_pct_change','low_carbon_share_elec_change'])
    lines += ['', f'Countries with comparable endpoint data: {len(paired)}.', f'Pearson correlation between percentage change in territorial CO₂ and percentage-point change in low-carbon electricity share: {paired.co2_pct_change.corr(paired.low_carbon_share_elec_change):.3f}.', '', 'This is descriptive, not causal. Electricity share is not the share of total energy; fuel emissions include non-electricity uses. See endpoint_changes.csv for all countries and fuel categories.']
    (OUT/'evidence.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))
if __name__ == '__main__':
    main()
