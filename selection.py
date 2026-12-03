from dataclasses import dataclass, replace, field

from PyQt5.QtCore import QObject, pyqtSignal

YEAR_MIN = 1990
YEAR_MAX = 2022
BASES = ("territorial", "consumption")
CONTINENTS = ("Africa", "Asia", "Europe", "North America", "South America", "Oceania")


@dataclass(frozen=True)
class SelectionState:
    year: int = YEAR_MAX
    basis: str = "territorial"
    continent: str = None
    selected: frozenset = field(default_factory=frozenset)


class SelectionModel(QObject):
    """Holds the shared state and emits `changed(state)` only when it really changes."""

    changed = pyqtSignal(object)

    def __init__(self, state=None):
        super().__init__()
        self._state = state or SelectionState()

    @property
    def state(self):
        return self._state

    # ---- setters -------------------------------------------------------------
    def set_year(self, year):
        year = max(YEAR_MIN, min(YEAR_MAX, int(year)))
        self._apply(year=year)

    def set_basis(self, basis):
        if basis not in BASES:
            raise ValueError(f"basis must be one of {BASES}, got {basis!r}")
        self._apply(basis=basis)

    def set_continent(self, continent):
        if continent is not None and continent not in CONTINENTS:
            raise ValueError(f"unknown continent {continent!r}")
        self._apply(continent=continent)

    def set_selected(self, iso3_codes):
        self._apply(selected=frozenset(iso3_codes))

    def add_selected(self, iso3_codes):
        self._apply(selected=self._state.selected | frozenset(iso3_codes))

    def toggle(self, iso3):
        sel = set(self._state.selected)
        sel.symmetric_difference_update({iso3})
        self._apply(selected=frozenset(sel))

    def clear_selection(self):
        self._apply(selected=frozenset())

    def reset(self):
        self._apply(year=YEAR_MAX, basis="territorial", continent=None, selected=frozenset())

    # ---- internals -----------------------------------------------------------
    def _apply(self, **changes):
        new = replace(self._state, **changes)
        if new != self._state:
            self._state = new
            self.changed.emit(new)


class BaseView:
    """Interface every view implements. Views only read state and call model setters.

    Views end update_view(state) with self.redraw(state) instead of
    self.canvas.draw_idle(). When only the year changed (the play button), redraw()
    repaints just the parts that move on top of a cached image of the parts that
    don't (axes, ticks, grid, outside legends): Matplotlib "blitting", as in the HW3
    tooltip. Any other change (selection, basis, continent, resize, a rebuilt figure)
    falls back to a normal full redraw. A full redraw of all five views took about
    325 ms, over the 250 ms per animation frame.
    """

    def __init__(self, model=None, **_qt_kwargs):
        # A view that is also a QWidget (class MyView(QtWidgets.QWidget, BaseView))
        # gets this called once by PyQt with no model; call it yourself with the model.
        if model is None:
            return
        self.model = model
        model.changed.connect(self.update_view)

    def draw(self, df):
        raise NotImplementedError

    def update_view(self, state):
        raise NotImplementedError

    # ---- fast redraw while the year animates ------------------------------------
    def redraw(self, state):
        """Show the view for `state`: blit if only the year changed, else full redraw."""
        prev = getattr(self, '_last_state', None)
        self._last_state = state
        year_only = (prev is not None and prev.year != state.year
                     and replace(prev, year=state.year) == state)
        if year_only and self._blit_frame():
            self._settle_later()
            return
        self._background = None
        self.canvas.draw_idle()

    SETTLE_MS = 400   # once the year stops moving, one exact full redraw

    def _settle_later(self):
        """Fast frames can stack faint layers slightly differently (e.g. a watermark
        over the grid instead of under it). Invisible during play, so once the year
        has stayed put for SETTLE_MS, redraw the resting picture exactly."""
        from PyQt5.QtCore import QTimer
        if getattr(self, '_settle_timer', None) is None:
            self._settle_timer = QTimer()
            self._settle_timer.setSingleShot(True)
            self._settle_timer.setInterval(self.SETTLE_MS)
            self._settle_timer.timeout.connect(self.canvas.draw_idle)
        self._settle_timer.start()   # restarts on every frame while playing

    @staticmethod
    def _moving_artists(ax):
        """Everything in the axes that may change with the year, in drawing order."""
        from matplotlib.axis import Axis
        from matplotlib.legend import Legend
        from matplotlib.spines import Spine
        moving = []
        for a in ax.get_children():
            if a is ax.patch or isinstance(a, (Axis, Spine)) or not a.get_visible() or a.get_animated():
                continue   # static, hidden, or drawn by its own blitting (tooltips)
            if isinstance(a, Legend) and not a.get_window_extent().overlaps(ax.bbox):
                continue   # legend outside the plot area: static
            moving.append(a)
        return sorted(moving, key=lambda a: a.get_zorder())

    # Artists a view lists here are drawn into the cached background instead of on
    # every frame. The view must set self._background = None whenever they change.
    static_artists = ()

    def _moving(self):
        fig = self.figure
        static = {id(a) for a in self.static_artists}
        per_axes = [(ax, [a for a in self._moving_artists(ax) if id(a) not in static])
                    for ax in fig.axes if ax.get_visible()]
        fig_texts = [t for t in fig.texts if t.get_visible() and id(t) not in static]
        return per_axes, fig_texts

    def _capture_background(self):
        """Render the figure once without its moving parts and keep that image."""
        fig, canvas = self.figure, self.canvas
        per_axes, fig_texts = self._moving()
        hidden = [a for _, artists in per_axes for a in artists] + fig_texts
        # a full draw re-places axes titles (and the layout) around what is visible;
        # remember where everything was so the hidden parts come back in place
        from matplotlib.text import Text
        positions = [(a, a.get_position()) for a in hidden if isinstance(a, Text)]
        engine = fig.get_layout_engine()
        for a in hidden:
            a.set_visible(False)
        if engine is not None:
            fig.set_layout_engine('none')   # keep the layout exactly as last drawn
        try:
            canvas.draw()
        finally:
            for a in hidden:
                a.set_visible(True)
            for a, pos in positions:
                a.set_position(pos)
            if engine is not None:
                fig.set_layout_engine(engine)
        self._background = canvas.copy_from_bbox(fig.bbox)

    def _blit_frame(self):
        from matplotlib.backend_bases import DrawEvent
        fig, canvas = self.figure, self.canvas
        try:
            # a cached image is only valid for the same canvas size and the same axes
            key = (canvas.get_width_height(physical=True), tuple(id(ax) for ax in fig.axes))
            if getattr(self, '_background', None) is None or self._background_key != key:
                self._capture_background()
                self._background_key = key
            canvas.restore_region(self._background)
            per_axes, fig_texts = self._moving()
            for ax, artists in per_axes:
                for a in artists:
                    ax.draw_artist(a)
            for t in fig_texts:
                fig.draw_artist(t)
            canvas.blit(fig.bbox)
            # tell blit-based tooltips (tooltip.HoverTooltip) the picture changed
            canvas.callbacks.process('draw_event', DrawEvent('draw_event', canvas, canvas.get_renderer()))
            return True
        except Exception:
            self._background = None
            return False   # anything unexpected: fall back to a full redraw