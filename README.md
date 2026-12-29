# THE-MAITREYAS

## Viewership presentation

The viewership materials summarize **GitHub repository traffic** for `pralaysmaitra-a11y/THE-MAITREYAS` from **16 through 29 December 2026**. The verified 14-day snapshot reports zero views, zero unique views, zero clones, and zero unique cloners on every day.

This is a rolling 14-day repository traffic window—not an all-time total or a measure of general website audience. The figures are kept in [`viewership_traffic.json`](viewership_traffic.json), the single input used by the dashboard and artifact generator.

### Deliverables

| File | Purpose |
|---|---|
| [`viewership_details.pptx`](viewership_details.pptx) | Six-slide presentation with labeled daily bar/line plots, source and window notes, scope guidance, and dedication |
| [`viewership_dashboard.py`](viewership_dashboard.py) | Interactive Plotly Dash application with a metric selector, date-range slider, unique-count toggle, and hover/zoom charts |
| [`viewership_dashboard.html`](viewership_dashboard.html) | Standalone Plotly charts with hover, zoom, and pan; works offline because Plotly is embedded |
| [`viewership_companion.docx`](viewership_companion.docx) | Companion document with the presentation visuals, links to the PPTX and dashboard, and the repository README and MIT license text |
| [`generate_viewership.py`](generate_viewership.py) | Rebuilds the presentation, companion document, and standalone HTML from the checked-in snapshot |
| [`requirements-viewership.txt`](requirements-viewership.txt) | Minimal Python dependencies for the dashboard and generator |

The PowerPoint links to the standalone HTML dashboard. PowerPoint does not retain Dash's live controls or Plotly's dynamic chart interactions as native slideshow behaviors; use the HTML dashboard for interactive hover, zoom, pan, metric selection, and date filtering. Hyperlinks are clickable in the deck. The DOCX keeps all six slide visuals and links to the separate PPTX; it does not embed the presentation as an Office object.

### Run or regenerate

Python 3.10 or later is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-viewership.txt
python generate_viewership.py
python viewership_dashboard.py
```

The Dash app is served locally at `http://127.0.0.1:8050`. Open `viewership_dashboard.html` directly for the standalone charts. Regeneration checks the snapshot's dates, 14-day duration, and zero counts before writing any deliverables.

## 3D molecule viewer

A dependency-free, single-file 3D molecule viewer for the hypothetical cluster **H₃(CO)₅N₂Mn₃**, built with vanilla JavaScript and HTML5 Canvas. Open it in any browser—no install, build step, or external libraries are needed.

### Features and controls

- Two conformations: `Planar` and `Non-planar`
- Original and mirror-image comparison (`x → −x`)
- Drag to rotate; scroll or pinch to zoom
- Tap an atom to inspect its coordinates
- Toggle element labels and auto-rotation
- Front and side camera presets

### About the model

**This is a hypothetical model**, not a measured or optimised structure. Coordinates were built from the formula with typical bond lengths, so treat it as a visualisation aid, not as experimental data. Composition: **Mn₃ H₃ N₂ C₅ O₅** (18 atoms).

| File | Purpose |
|---|---|
| `molecule_model_viewer.html` | Standalone browser viewer |
| `generate_molecule_model_viewer.py` | Generator for the molecule viewer and its model outputs |

Open `molecule_model_viewer.html` in a browser to use the viewer. See [LICENSE](LICENSE) for license terms.

## Dedication

The viewership presentation and companion are dedicated with love and gratitude to **Mr. Prakash Chandra Maitra and Mrs. Atashi Maitra**.

## License

MIT. See [LICENSE](LICENSE).
