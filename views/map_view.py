"""View A: world map choropleth (owner: Shloka Kandukuri).

Follows the BaseView contract from selection.py: draw(df) once, update_view(state)
on every change. The year slider only changes the SelectionModel; this view recolors
its single PatchCollection with set_array, so it stays responsive.

Features
  * metric menu (local to this view): total, per person, per GDP, net imported CO2,
    cumulative since 1990. Territorial/consumption basis comes from the shared model.
  * sequential log scale for the first, last and per-person/GDP metrics; diverging
    symlog scale centred on zero for net imported CO2 (red = net importer).
  * one fixed colour scale per metric across all years and both bases.
  * no-data countries: light grey with hatching (still readable on a projector).
  * click a country to toggle it in the shared selection; click the ocean to clear it
    (same rule as view B). country_at() and in_table are used by main.py / tests.
  * hover shows the shared tooltip (tooltip.py): country, year, both emission measures,
    GDP per person, population and the value of the metric on the map.
"""
import matplotlib
import numpy as np
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.colors import LogNorm, SymLogNorm
from matplotlib.patches import PathPatch
from matplotlib.figure import Figure
from PyQt5 import QtWidgets
from shapely.geometry import Point

from map_geometry import build_collection, load_countries, report_unmatched
from selection import YEAR_MAX, YEAR_MIN, BaseView
from tooltip import HoverTooltip, country_text

NO_DATA_FACE = '#e8e8e8'
NO_DATA_HATCH = '#9a9a9a'
EDGE = '#555555'
SHORT = {'total': 'Total CO₂', 'per_person': 'CO₂/person', 'per_gdp': 'CO₂/GDP',
         'net_imports': 'Net imports', 'cumulative': 'Cumulative'}
FADE = 0.25  # alpha of countries outside the continent filter

BASIS_LABEL = {'territorial': 'Territorial', 'consumption': 'Consumption-based'}
# key -> (menu text, colorbar/title text, kind, value formatter)
METRICS = {
    'total': ('Total CO₂', 'CO₂ (million tonnes)', 'seq', lambda v: f'{v:,.1f} Mt'),
    'per_person': ('CO₂ per person', 'CO₂ per person (tonnes)', 'seq', lambda v: f'{v:,.2f} t/person'),
    'per_gdp': ('CO₂ per GDP', 'CO₂ per $ of GDP (kg)', 'seq', lambda v: f'{v:,.3f} kg/$'),
    'net_imports': ('Net imported CO₂', 'Net imported CO₂ (Mt, consumption − territorial)',
                    'div', lambda v: f'{v:+,.1f} Mt'),
    'cumulative': ('Cumulative CO₂ since 1990', 'Cumulative CO₂ since 1990 (million tonnes)',
                   'seq', lambda v: f'{v:,.0f} Mt'),
}
BASIS_COLS = {'territorial': ('co2', 'co2_pc'), 'consumption': ('cons_co2', 'cons_co2_pc')}


class MapPanel(QtWidgets.QWidget, BaseView):
    def __init__(self, model, map_file, parent=None):
        super().__init__(parent)
        BaseView.__init__(self, model)
        self.world = load_countries(map_file)
        self.collection = None
        self.metric = 'total'
        self._raw_values = None
        self.tooltip = None
        self.in_table = np.zeros(len(self.world), bool)

        self.metric_combo = QtWidgets.QComboBox()
        for key, (text, *_rest) in METRICS.items():
            self.metric_combo.addItem(text, key)
        self.metric_combo.currentIndexChanged.connect(
            lambda i: self.set_metric(self.metric_combo.itemData(i)))
        top = QtWidgets.QHBoxLayout()
        top.addWidget(QtWidgets.QLabel('Map metric'))
        top.addWidget(self.metric_combo)
        top.addStretch(1)

        self.figure = Figure(figsize=(11, 5.8))
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.ax = self.figure.add_axes([0.01, 0.14, 0.98, 0.80])
        self.cax = self.figure.add_axes([0.30, 0.06, 0.40, 0.025])

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(top)
        layout.addWidget(self.canvas, stretch=1)

        self.canvas.mpl_connect('button_press_event', self._on_click)

    # ---- data prep -----------------------------------------------------------
    def draw(self, df):
        countries = self.world['iso3'].tolist()
        self.codes_with_data = set(df['iso3'].unique())
        report_unmatched(self.codes_with_data, self.world)
        self.in_table = self.world['iso3'].isin(df['iso3']).to_numpy()

        years = list(range(YEAR_MIN, YEAR_MAX + 1))

        def grid(col):
            g = df.pivot(index='iso3', columns='year', values=col)
            return g.reindex(index=countries, columns=years).to_numpy(float)

        gdp = grid('gdp')
        self.pop = grid('population')
        with np.errstate(divide='ignore', invalid='ignore'):
            self.gdp_pc = np.where(self.pop > 0, gdp / self.pop, np.nan)
        net = grid('cons_co2') - grid('co2')
        self.grids = {}
        for basis, (tot_col, pc_col) in BASIS_COLS.items():
            tot = grid(tot_col)
            seen = np.cumsum(np.isfinite(tot), axis=1) > 0
            self.grids[('total', basis)] = tot
            self.grids[('per_person', basis)] = grid(pc_col)
            self.grids[('per_gdp', basis)] = np.where(gdp > 0, tot * 1e9 / gdp, np.nan)
            self.grids[('cumulative', basis)] = np.where(seen, np.nancumsum(tot, axis=1), np.nan)
            self.grids[('net_imports', basis)] = net  # basis does not apply to net imports

        self.scales = {key: self._make_scale(key) for key in METRICS}

        # base choropleth + hatched overlay for no-data countries
        self.collection = build_collection(self.world, edgecolor=EDGE, linewidth=0.3)
        self.ax.add_collection(self.collection)
        # No-data countries: the choropleth leaves them transparent (set_bad) and a
        # grey hatched layer underneath shows through. That layer holds only the
        # no-data countries, is rebuilt only when that set changes (a few times per
        # play-through), and is part of the cached background while the year plays
        # (BaseView.static_artists). Hatching all countries on every frame cost
        # ~200 ms per animation frame.
        self._shapes = [PathPatch(p) for p in self.collection.get_paths()]
        self._nodata_key = None
        self.nodata_layer = build_collection(self.world.iloc[:0], hatch='/////',
                                             linewidth=0.2, zorder=0.5)
        self.ax.add_collection(self.nodata_layer)
        self.static_artists = (self.nodata_layer,)
        self.ax.set_xlim(-180, 180)
        self.ax.set_ylim(-58, 85)
        self.ax.set_aspect('equal')
        self.ax.axis('off')
        self._apply_scale()
        self.tooltip = HoverTooltip(self.figure, self.ax, self._tip_text, hit_fn=self._tip_hit)
        self.update_view(self.model.state)

    def _make_scale(self, key):
        """(cmap, norm, floor) fixed for a metric across all years and both bases."""
        kind = METRICS[key][2]
        vals = np.concatenate([self.grids[(key, b)][np.isfinite(self.grids[(key, b)])].ravel()
                               for b in BASIS_COLS])
        if kind == 'div':
            lim = np.percentile(np.abs(vals), 98)
            cmap = matplotlib.colormaps['RdBu_r'].copy()
            norm = SymLogNorm(linthresh=1.0, vmin=-lim, vmax=lim, clip=True)
            floor = None
        else:
            pos = vals[vals > 0]
            vmin, vmax = np.percentile(pos, 10), np.percentile(pos, 98)
            cmap = matplotlib.colormaps['inferno_r'].copy()
            norm = LogNorm(vmin=vmin, vmax=vmax, clip=True)
            floor = vmin
        cmap.set_bad((0, 0, 0, 0))   # no data: the hatched layer below shows through
        return cmap, norm, floor

    def _apply_scale(self):
        cmap, norm, _ = self.scales[self.metric]
        # the previous colorbar still listens to the collection; unhook it before the
        # cmap/norm change, or it tries to redraw into its cleared axes and raises
        cid = getattr(self.collection, 'colorbar_cid', None)
        if cid is not None:
            self.collection.callbacks.disconnect(cid)
            self.collection.colorbar_cid = None
        self.collection.set_cmap(cmap)
        self.collection.set_norm(norm)
        self.cax.cla()
        cb = self.figure.colorbar(self.collection, cax=self.cax, orientation='horizontal')
        cb.set_label(METRICS[self.metric][1])
        self.colorbar = cb

    # ---- public --------------------------------------------------------------
    def set_metric(self, key):
        if key not in METRICS:
            raise ValueError(f'unknown metric {key!r}')
        self.metric = key
        idx = self.metric_combo.findData(key)
        if self.metric_combo.currentIndex() != idx:
            self.metric_combo.blockSignals(True)
            self.metric_combo.setCurrentIndex(idx)
            self.metric_combo.blockSignals(False)
        if self.collection is not None:
            self._apply_scale()
            self.update_view(self.model.state)
            self.canvas.draw_idle()  # colorbar changed too

    # ---- BaseView ------------------------------------------------------------
    def update_view(self, state):
        if self.collection is None:  # model changed before draw()
            return
        _, _, floor = self.scales[self.metric]
        values = self.grids[(self.metric, state.basis)][:, state.year - YEAR_MIN]
        self._raw_values = values
        if floor is not None:  # log scale: zero or tiny values take the lowest colour
            values = np.where(np.isfinite(values), np.maximum(values, floor), np.nan)
        self.collection.set_array(np.ma.masked_invalid(values))

        n = len(self.world)
        in_continent = (np.ones(n, bool) if state.continent is None
                        else (self.world['continent'] == state.continent).to_numpy())
        alpha = np.where(in_continent, 1.0, FADE)
        # alpha and outlines only change with the continent / selection, not the year:
        # skip re-setting them while the year plays (each set converts 240 colours)
        if state.continent != getattr(self, '_alpha_key', ()):
            self._alpha_key = state.continent
            self.collection.set_alpha(alpha)

        # no-data hatching (only the no-data countries, see draw())
        no_data = ~np.isfinite(values)
        key = (no_data.tobytes(), state.continent)
        if key != self._nodata_key:
            self._nodata_key = key
            idx = np.flatnonzero(no_data)
            self.nodata_layer.set_paths([self._shapes[i] for i in idx])
            face = np.zeros((len(idx), 4))
            face[:, :3] = matplotlib.colors.to_rgb(NO_DATA_FACE)
            face[:, 3] = alpha[idx]
            hatch = face.copy()
            hatch[:, :3] = matplotlib.colors.to_rgb(NO_DATA_HATCH)
            self.nodata_layer.set_facecolor(face)
            self.nodata_layer.set_edgecolor(hatch)
            self._background = None   # the layer is in the cached background

        # selection outline
        if tuple(state.selected) != getattr(self, '_outline_key', None):
            self._outline_key = tuple(state.selected)
            selected = self.world['iso3'].isin(state.selected).to_numpy()
            self.collection.set_edgecolor(np.where(selected, 'black', EDGE))
            self.collection.set_linewidth(np.where(selected, 1.5, 0.3))

        basis = ('Consumption minus territorial' if self.metric == 'net_imports'
                 else BASIS_LABEL[state.basis])
        self.ax.set_title(f'{METRICS[self.metric][0]} · {basis} · {state.year}', fontsize=12)
        if self.tooltip is not None:
            self.tooltip.hide()  # the data under the mouse may have changed
        self.redraw(state)

    # ---- interaction -----------------------------------------------------------
    def _hits(self, event):
        """Rows of self.world under the mouse, topmost first (HW3 picking)."""
        if self.collection is None or event.inaxes is not self.ax:
            return []
        hit, info = self.collection.contains(event)
        if not hit:
            return []
        rows = [int(i) for i in info['ind'][::-1]]
        # contains() allows a few pixels of tolerance, so on a small map a click on
        # England also "hits" the Netherlands. Countries whose shape really holds the
        # point come first; the tolerance still helps with tiny islands and coastlines.
        paths = self.collection.get_paths()
        point = (event.xdata, event.ydata)
        inside = [i for i in rows if paths[i].contains_point(point)]
        return inside + [i for i in rows if i not in inside]

    def country_at(self, event):
        """Row in self.world of the selectable country under the mouse, or None."""
        state = self.model.state
        for i in self._hits(event):
            in_continent = state.continent is None or self.world['continent'].iat[i] == state.continent
            if self.in_table[i] and in_continent:
                return i
        return None

    def _on_click(self, event):
        if event.button != 1 or event.inaxes is not self.ax:
            return
        i = self.country_at(event)
        if i is None:
            self.model.clear_selection()
        else:
            self.model.toggle(self.world['iso3'].iat[i])

    # ---- shared tooltip (tooltip.py) ----------------------------------------------
    def _tip_hit(self, event):
        """HoverTooltip custom mode: (key, anchor, ring_area) for the country under the mouse."""
        hits = self._hits(event)   # any country, including ones with no data
        if not hits:
            return None
        return hits[0], (event.xdata, event.ydata), None

    def _tip_text(self, i):
        state = self.model.state
        y = state.year - YEAR_MIN
        value = self._raw_values[i]
        shown = METRICS[self.metric][3](value) if np.isfinite(value) else 'no data'
        return country_text(
            self.world['name'].iat[i], state.year, self.world['continent'].iat[i],
            terr_pc=self.grids[('per_person', 'territorial')][i, y],
            cons_pc=self.grids[('per_person', 'consumption')][i, y],
            gdp_pc=self.gdp_pc[i, y], population=self.pop[i, y],
            extra=[(SHORT[self.metric], shown)])