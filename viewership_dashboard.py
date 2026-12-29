#!/usr/bin/env python3
"""Run an interactive Dash dashboard for the checked-in GitHub traffic snapshot."""

import json
from datetime import date
from pathlib import Path

from dash import Dash, Input, Output, dcc, html
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "viewership_traffic.json"
COLORS = {"ink": "#14243b", "blue": "#3478f6", "mint": "#31c7a2", "muted": "#66758b"}


def load_traffic():
    with DATA_FILE.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    daily = payload["daily"]
    start = date.fromisoformat(payload["window_start"])
    end = date.fromisoformat(payload["window_end"])
    expected_dates = (end - start).days + 1
    expected = [(start.fromordinal(start.toordinal() + i)).isoformat() for i in range(expected_dates)]
    if len(daily) != expected_dates or expected_dates != payload["window_days"] or [row["date"] for row in daily] != expected:
        raise ValueError("Traffic snapshot does not match its declared 14-day window.")
    if any(row[key] != 0 for row in daily for key in ("views", "unique_views", "clones", "unique_cloners")):
        raise ValueError("Dashboard data must match the verified zero-activity traffic snapshot.")
    return payload


TRAFFIC = load_traffic()
DATES = [row["date"] for row in TRAFFIC["daily"]]
app = Dash(__name__, title="Repository viewership")
app.layout = html.Main(
    [
        html.Div(
            [
                html.Div("THE-MAITREYAS  /  REPOSITORY PULSE", className="eyebrow"),
                html.H1("A clear view of the signal."),
                html.P(
                    "GitHub repository traffic · 16–29 December 2026 · 14-day reporting window",
                    className="subtitle",
                ),
                html.A("Presentation ↗", href="viewership_details.pptx", className="deck-link"),
            ],
            className="hero",
        ),
        html.Section(
            [
                html.Div(
                    [
                        html.Label("Traffic measure", htmlFor="traffic-kind"),
                        dcc.Dropdown(
                            id="traffic-kind",
                            options=[
                                {"label": "Repository views", "value": "views"},
                                {"label": "Repository clones", "value": "clones"},
                            ],
                            value="views",
                            clearable=False,
                        ),
                    ],
                    className="control",
                ),
                html.Div(
                    [
                        html.Label("Reporting dates", htmlFor="date-window"),
                        dcc.RangeSlider(
                            id="date-window",
                            min=0,
                            max=len(DATES) - 1,
                            value=[0, len(DATES) - 1],
                            step=1,
                            marks={i: d[5:] for i, d in enumerate(DATES) if i % 2 == 0 or i == len(DATES) - 1},
                            allowCross=False,
                            tooltip={"placement": "bottom", "always_visible": False},
                        ),
                    ],
                    className="control slider-control",
                ),
                html.Div(
                    [
                        dcc.Checklist(
                            id="include-unique",
                            options=[{"label": " Show unique counts", "value": "yes"}],
                            value=["yes"],
                        )
                    ],
                    className="toggle",
                ),
            ],
            className="controls",
        ),
        html.Div(
            [
                html.Div([html.Span("TOTAL VIEWS"), html.Strong("0"), html.Small("in this 14-day window")], className="metric"),
                html.Div([html.Span("UNIQUE VIEWS"), html.Strong("0"), html.Small("in this 14-day window")], className="metric"),
                html.Div([html.Span("CLONES"), html.Strong("0"), html.Small("in this 14-day window")], className="metric"),
                html.Div([html.Span("UNIQUE CLONERS"), html.Strong("0"), html.Small("in this 14-day window")], className="metric"),
            ],
            className="metrics",
        ),
        html.Section(
            [
                html.Div(
                    [
                        html.Div(
                            [
                                html.H2("Daily activity"),
                                html.P("Counts by day. Hover, zoom, pan, or select a date range.", className="chart-caption"),
                            ]
                        ),
                        dcc.Graph(id="traffic-chart", config={"displaylogo": False, "responsive": True}),
                    ],
                    className="chart-card",
                ),
            ],
            className="charts",
        ),
        html.Footer(
            [
                html.P("SOURCE  GitHub repository traffic API · Views and clones"),
                html.P(TRAFFIC["scope_note"]),
                html.P("A zero is reported as zero activity; it is not an estimate of audience outside GitHub."),
                html.P("Dedicated with love to Mr. Prakash Chandra Maitra and Mrs. Atashi Maitra.", className="dedication"),
            ]
        ),
    ],
    className="page",
)

app.index_string = """<!DOCTYPE html>
<html lang="en"><head>{%metas%}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{%title%}</title>{%favicon%}{%css%}
<style>
:root{font-family:Inter,"Segoe UI",Arial,sans-serif;color:#14243b;background:#f4f7fb}
*{box-sizing:border-box}body{margin:0}.page{max-width:1260px;margin:auto;padding:36px 34px 30px}
.hero{background:linear-gradient(115deg,#14243b,#1d3655);color:white;border-radius:22px;padding:38px 44px;position:relative}
.eyebrow{font-size:12px;letter-spacing:2px;color:#7fe1c5;font-weight:700}.hero h1{font-size:38px;margin:17px 0 7px}
.subtitle{color:#d1dbe8;margin:0}.deck-link{position:absolute;right:36px;top:35px;color:white;text-decoration:none;border:1px solid #72839a;border-radius:8px;padding:10px 14px}
.controls{display:flex;gap:22px;align-items:end;background:white;border-radius:14px;padding:20px;margin-top:20px;box-shadow:0 6px 22px #14243b0c}
.control{flex:1;min-width:190px}.control label{display:block;font-size:12px;color:#66758b;font-weight:700;margin-bottom:8px}.slider-control{flex:1.6;padding:0 5px 14px}
.toggle{padding-bottom:10px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0}
.metric{background:white;border-radius:14px;padding:20px;box-shadow:0 6px 22px #14243b0c}.metric span{display:block;font-size:10px;letter-spacing:1px;color:#66758b;font-weight:700}
.metric strong{display:block;font-size:34px;margin:8px 0;color:#3478f6}.metric small{color:#66758b}
.chart-card{background:white;border-radius:16px;padding:20px 20px 8px;box-shadow:0 6px 22px #14243b0c}.chart-card h2{margin:5px 0}.chart-caption{color:#66758b;font-size:13px;margin:5px 0}
footer{font-size:12px;color:#66758b;padding:15px 3px 0}footer p{margin:6px 0}.dedication{color:#14243b;font-weight:600;margin-top:15px}
@media(max-width:720px){.page{padding:16px}.hero{padding:26px 22px}.hero h1{font-size:30px}.deck-link{position:static;display:inline-block;margin-top:16px}.controls{display:block}.control{margin:14px 0}.metrics{grid-template-columns:repeat(2,1fr)}}
</style></head><body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body></html>"""


@app.callback(
    Output("traffic-chart", "figure"),
    Input("traffic-kind", "value"),
    Input("date-window", "value"),
    Input("include-unique", "value"),
)
def update_chart(kind, window, unique_selection):
    start, end = window
    rows = TRAFFIC["daily"][start : end + 1]
    dates = [row["date"] for row in rows]
    unique_key = "unique_views" if kind == "views" else "unique_cloners"
    title = "Views per day" if kind == "views" else "Clones per day"
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=dates,
            y=[row[kind] for row in rows],
            name="Views" if kind == "views" else "Clones",
            marker_color=COLORS["blue"],
            hovertemplate="%{x}<br>Count: %{y}<extra></extra>",
        )
    )
    if "yes" in unique_selection:
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=[row[unique_key] for row in rows],
                name="Unique views" if kind == "views" else "Unique cloners",
                mode="lines+markers",
                line={"color": COLORS["mint"], "width": 3},
                marker={"size": 7},
                hovertemplate="%{x}<br>Unique: %{y}<extra></extra>",
            )
        )
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": COLORS["ink"]}},
        paper_bgcolor="white",
        plot_bgcolor="white",
        font={"family": "Inter, Segoe UI, sans-serif", "color": COLORS["muted"]},
        margin={"l": 48, "r": 22, "t": 55, "b": 50},
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.22},
        xaxis={"title": "Date", "gridcolor": "#edf1f6"},
        yaxis={"title": "Events", "rangemode": "tozero", "gridcolor": "#edf1f6", "dtick": 1},
        annotations=[
            {
                "text": "No activity reported in this selected range",
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 0.68,
                "showarrow": False,
                "font": {"size": 13, "color": COLORS["muted"]},
            }
        ],
    )
    return fig


if __name__ == "__main__":
    app.run(debug=False)
