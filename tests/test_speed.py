
"""Play speed of the full five-view window, and correctness of the fast redraw.

Run headless:
    QT_QPA_PLATFORM=offscreen python tests/test_speed.py <owid-co2-data.csv> <ne_50m.geojson>

1. Times one play-through (1990-2022) with all five views, for a few selections.
2. Checks every view's fast (blitted) frames during play show the same content as a
   full redraw. Faint layers may stack in a slightly different order, so a small
   share of pixels may differ.
3. Once play stops, each view redraws itself exactly (BaseView.SETTLE_MS): the
   resting picture must match a full redraw pixel for pixel.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
from PyQt5 import QtWidgets

from data import load_table
from main import MainWindow
from selection import SelectionModel, YEAR_MAX, YEAR_MIN

BUDGET_MS = 250        # main_b.FRAME_MS: 4 years per second
MAX_FAST_DIFF = 0.10   # during play: layer order of faint artists may differ
SETTLE_WAIT_S = 0.8    # longer than BaseView.SETTLE_MS
SETTLE_MAX_S = 5.0     # give up waiting for settle timers after this

CASES = [dict(selected=[], basis='territorial', continent=None),
         dict(selected=['GBR', 'SWE', 'USA', 'CHN', 'IND'], basis='consumption', continent=None),
         dict(selected=['DEU', 'FRA'], basis='territorial', continent='Europe')]


def pixels(canvas):
    return np.asarray(canvas.buffer_rgba()).copy()


def play(app, model, panels):
    model.set_year(YEAR_MIN)
    app.processEvents()
    t0 = time.perf_counter()
    for year in range(YEAR_MIN + 1, YEAR_MAX + 1):
        model.set_year(year)
        app.processEvents()        # runs any full redraws that were scheduled
    return (time.perf_counter() - t0) / (YEAR_MAX - YEAR_MIN) * 1000


def main(co2_file, map_file):
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    model = SelectionModel()
    window = MainWindow(load_table(co2_file, map_file, None), model, map_file)
    window.show()
    app.processEvents()
    panels = window.panels
    ok = True

    for case in CASES:
        model.set_selected(case['selected'])
        model.set_basis(case['basis'])
        model.set_continent(case['continent'])
        app.processEvents()
        ms = play(app, model, panels)
        print(f"play, {len(case['selected'])} selected, {case['basis']}, "
              f"{case['continent'] or 'all'}: {ms:.0f} ms per frame (budget {BUDGET_MS})")
        ok &= ms < BUDGET_MS

        # a frame during play (blitted) vs a full redraw of the same state
        model.set_year(2008)
        app.processEvents()
        fast = {key: pixels(p.canvas) for key, p in panels.items()}
        # wait for the settle redraw, then the picture on screen must be exact
        # (the five settle redraws run one after another, so on a slow machine the
        # last one can land after SETTLE_WAIT_S: also wait until every timer fired)
        t0 = time.perf_counter()
        while (time.perf_counter() - t0 < SETTLE_WAIT_S
               or (time.perf_counter() - t0 < SETTLE_MAX_S and any(
                   getattr(p, '_settle_timer', None) is not None and p._settle_timer.isActive()
                   for p in panels.values()))):
            app.processEvents()
            time.sleep(0.01)
        for _ in range(3):
            app.processEvents()   # the draw_idle each timer queued
        for key, panel in panels.items():
            settled = pixels(panel.canvas)
            panel.canvas.draw()
            full = pixels(panel.canvas)
            fast_diff = np.any(fast[key] != full, axis=2).mean()
            settled_diff = np.any(settled != full, axis=2).mean()
            good = fast_diff <= MAX_FAST_DIFF and settled_diff == 0
            print(f'  view {key}: during play {100 * fast_diff:.1f}% of pixels differ, '
                  f'after stopping {100 * settled_diff:.3f}% ({"ok" if good else "MISMATCH"})')
            ok &= good

    print('ALL SPEED TESTS PASSED' if ok else 'SPEED TEST FAILED')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2]) else 1)
