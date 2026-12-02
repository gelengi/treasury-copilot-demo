"""Grafik paleti — dataviz referans paleti (açık tema), Gelengi kurumsal lacivert başlıklar."""

NAVY = "#1F3864"
BLUE_CORP = "#2E5FA3"

# Kategorik seriler (sabit sıra — asla döngüyle atanmaz)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]

# Sequential (tek renk, mavi)
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

# Durum renkleri (yalnızca durum için; ikon + etiketle birlikte)
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}

SURFACE = "#ffffff"
PAGE = "#f9f9f9"
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"

PLOTLY_LAYOUT = dict(
    font=dict(family='system-ui, -apple-system, "Segoe UI", sans-serif', color=INK, size=13),
    paper_bgcolor=SURFACE,
    plot_bgcolor=SURFACE,
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(gridcolor=GRID, linecolor=AXIS, zerolinecolor=AXIS, tickfont=dict(color=INK2)),
    yaxis=dict(gridcolor=GRID, linecolor=AXIS, zerolinecolor=AXIS, tickfont=dict(color=INK2)),
    legend=dict(font=dict(color=INK2)),
    hoverlabel=dict(bgcolor="white", font=dict(color=INK)),
)
