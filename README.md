# H₃(CO)₅N₂Mn₃ — 3D Molecule Viewer

A dependency-free, single-file 3D molecule viewer for the hypothetical cluster **H₃(CO)₅N₂Mn₃**, built with vanilla JavaScript and HTML5 Canvas. Open it in any browser — no install, no build step, no external libraries.

![Viewer preview](molecule_model_viewer.html)

## Features

- **Two conformations** — `Planar` and `Non-planar` structures from the same formula
- **Original vs mirror image** — toggle `x → −x` to compare enantiomeric arrangements
- **Interactive 3D** — drag to rotate, scroll or pinch to zoom
- **Atom inspection** — tap an atom to read its x/y/z coordinates
- **Labels** — element symbols on/off
- **Spin** — auto-rotate toggle
- **Preset views** — Front view and Side view buttons
- **Colour key** — Mn (dark violet), N (blue), C (grey), O (red), H (white)

## Controls

| Action | How |
|--------|-----|
| Rotate | Drag on the canvas |
| Zoom | Scroll wheel, or pinch on a touch device |
| Pick an atom | Tap or click an atom — its coordinates appear below the canvas |
| Conformation | `Planar` / `Non-planar` dropdown |
| Mirror image | `Original` / `Mirror image (x → −x)` dropdown |
| Element labels | Labels checkbox |
| Auto-rotation | Spin checkbox |
| Camera preset | `Front view` / `Side view` buttons |

## About the model

**This is a hypothetical model**, not a measured or optimised structure. Coordinates were built from the formula with typical bond lengths, so treat it as a visualisation aid, not as experimental data.

Composition: **Mn₃ H₃ N₂ C₅ O₅** (18 atoms). Dashed lines show the Mn₃ triangle and the Mn–H bridging bonds.

## Files

| File | Purpose |
|------|---------|
| `molecule_model_viewer.html` | The viewer — HTML, CSS and canvas-rendering JS in one file |
| `generate_molecule_model_viewer.py` | Script that generates the viewer HTML from the model data |
| `README.md` | This file |

## Running locally

```bash
open molecule_model_viewer.html
```

Or just double-click `molecule_model_viewer.html` — it runs entirely in the browser.

## License

No license file exists yet in this repository. If you plan to publish or reuse this code, add a `LICENSE` file (e.g. MIT) and reference it here.
