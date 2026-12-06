"""Week-4 testing session: three use scenarios run on the full five-view window.

Each scenario is a question a user brings to the tool. It is driven the way a user
would (click on the map, brush the bubble chart, toggle the basis, press play) and
checks that every linked view answers consistently. Results are written up in
docs/testing/use_scenarios.md.

Run headless:
    QT_QPA_PLATFORM=offscreen python tests/test_scenarios.py \
        <owid-co2-data.csv> <ne_50m.geojson> <owid-energy-data.csv>
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
from matplotlib.backend_bases import MouseEvent
from PyQt5.QtWidgets import QApplication

from data import load_table
from main import MainWindow
from selection import SelectionModel, YEAR_MAX, YEAR_MIN


def _press(view, x, y, name='button_press_event', key=None):
    px, py = view.ax.transData.transform((x, y))
    event = MouseEvent(name, view.canvas, px, py, button=1)
    event.key = key
    return event


def _row(view, code):
    return int(np.flatnonzero(view.iso == code)[0])


def scenario_1(w, m):
    """Is the UK's cut real?  Click the UK on the map, then toggle the basis."""
    A, B, C, D, E = (w.panels[k] for k in 'ABCDE')
    m.reset()
    A.canvas.draw()                    # equal-aspect map: transforms settle on a draw
    A._on_click(_press(A, -1.5, 52.5))                        # England
    assert m.state.selected == {'GBR'}, m.state.selected

    # C: one UK panel; decoupled on the territorial basis in 2022 ...
    assert [C.names[p['row']] for p in C.panels] == ['United Kingdom']
    i = C.panels[0]['row']
    terr_years = int(C.flags['territorial'][i].sum())
    assert '(decoupled)' in C.panels[0]['change'].get_text()
    # ... and toggling the basis shrinks the decoupled years (the shading)
    m.set_basis('consumption')
    cons_years = int(C.flags['consumption'][i].sum())
    assert cons_years < terr_years
    # D: the UK sits above the diagonal (net importer) and is labelled
    k = _row(D, 'GBR')
    assert D._cur['y'][k] > D._cur['x'][k]
    assert [t.get_text() for t in D.labels] == ['United Kingdom']
    # B and E follow the same selection
    assert B._cur['state'].selected == {'GBR'}
    assert E.shown == 'GBR'
    m.set_basis('territorial')
    return (f'UK decoupled {terr_years} of 33 years on the territorial basis, '
            f'{cons_years} on the consumption basis; above the diagonal in D')


def scenario_2(w, m):
    """Who imports emissions?  Brush the rich corner of the bubble chart."""
    A, B, D = w.panels['A'], w.panels['B'], w.panels['D']
    m.reset()
    B.canvas.draw()
    B._on_select(_press(B, 30_000, 5), _press(B, 150_000, 40, 'button_release_event'))
    picked = set(m.state.selected)
    assert len(picked) >= 10, picked

    # D: the brushed rich countries with both measures are mostly net importers
    rows = [_row(D, c) for c in picked if c in set(D.iso)]
    valid = [i for i in rows if D._cur['valid'][i]]
    importers = [i for i in valid if D._cur['y'][i] > D._cur['x'][i]]
    assert len(importers) / len(valid) >= 0.6, (len(importers), len(valid))
    # A: the net-imports metric agrees with D, country by country
    A.set_metric('net_imports')
    iso_a = A.world['iso3'].tolist()
    for i in valid:
        code = D.iso[i]
        if code in iso_a:
            v = A._raw_values[iso_a.index(code)]
            assert np.sign(v) == np.sign(D._cur['y'][i] - D._cur['x'][i]), code
    A.set_metric('total')
    return (f'brush picked {len(picked)} rich countries; {len(importers)} of {len(valid)} '
            f'with both measures are net importers, and the map agrees for each')


def scenario_3(w, m):
    """How was a cut achieved?  Keep the UK selected and play 1990-2022."""
    E, C = w.panels['E'], w.panels['C']
    m.reset()
    m.set_selected(['GBR'])
    t0 = time.perf_counter()
    for year in range(YEAR_MIN, YEAR_MAX + 1):              # what the play button does
        m.set_year(year)
        QApplication.processEvents()
    per_frame = (time.perf_counter() - t0) / (YEAR_MAX - YEAR_MIN + 1) * 1000
    assert list(E.year_line.get_xdata()) == [YEAR_MAX, YEAR_MAX]
    assert C.panels[0]['year_line'].get_xdata()[0] == YEAR_MAX

    uk = w.df[w.df.iso3 == 'GBR'].set_index('year')
    coal = uk.coal_co2[YEAR_MIN], uk.coal_co2[YEAR_MAX]
    lowc = uk.low_carbon_share_elec[YEAR_MIN], uk.low_carbon_share_elec[YEAR_MAX]
    assert coal[1] < 0.2 * coal[0]          # coal collapsed
    assert lowc[1] > lowc[0] + 20           # low-carbon power climbed
    return (f'UK coal {coal[0]:.0f} -> {coal[1]:.0f} Mt, low-carbon electricity '
            f'{lowc[0]:.0f}% -> {lowc[1]:.0f}%; {per_frame:.0f} ms per year step (all five views)')


if __name__ == '__main__':
    app = QApplication(sys.argv)
    co2, geo, energy = sys.argv[1:4]
    df = load_table(co2, geo, energy)
    model = SelectionModel()
    window = MainWindow(df, model, geo)
    window.df = df
    window.resize(1600, 1000)
    window.show()
    QApplication.processEvents()
    for n, scenario in enumerate((scenario_1, scenario_2, scenario_3), start=1):
        print(f'scenario {n}: {scenario.__doc__.splitlines()[0]}')
        print(f'  ok: {scenario(window, model)}')
    print('ALL SCENARIOS PASSED')
