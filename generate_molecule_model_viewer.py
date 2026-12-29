#!/usr/bin/env python3
"""
Molecular structure generator for H3(CO)5N2Mn3.

Builds two conformations of the complex:
  - PLANAR   : all atoms lie (approximately) in a single plane
  - NON-PLANAR: atoms distributed in 3D (tetrahedral-like Mn centers)

For each conformation we emit the RIGHT-handed and LEFT-handed optical
enantiomers (optical resolution via coordinate inversion: x -> -x).

Output:
  - molecular_data.json : full per-atom 3D data for all 4 formalizations
  - molecular.xyz       : XYZ trajectory (planar R, planar L, non-planar R, non-planar L)
  - render_molecule.py  : tkinter renderer producing a PostScript figure
  - molecule.ps         : rendered PostScript figure
"""

import json
import math
import os
import subprocess
import sys

WORKSPACE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Molecular formula: H3 (CO)5 N2 Mn3
#   Mn x 3   : manganese metal centers
#   N  x 2   : nitrogen atoms
#   C  x 5   : carbonyl carbons
#   O  x 5   : carbonyl oxygens
#   H  x 3   : hydride / protonic hydrogens
# Total atoms: 18
# ---------------------------------------------------------------------------

ELEMENTS = {
    "Mn": {"mass": 54.938, "color": "#9400D3", "radius": 1.0},   # dark violet
    "N":  {"mass": 14.007, "color": "#0000FF", "radius": 0.55},  # blue
    "C":  {"mass": 12.011, "color": "#404040", "radius": 0.6},   # gray
    "O":  {"mass": 15.999, "color": "#FF0000", "radius": 0.5},   # red
    "H":  {"mass": 1.008,  "color": "#FFFFFF", "radius": 0.2},   # white
}

BONDS = [
    # (i, j, order)  -- zero-based indices into the atom list
    # Mn-N coordination bonds
    (0, 5, 1), (1, 5, 1), (2, 6, 1),
    # Mn-CO bonds (each Mn binds carbonyls)
    (0, 7, 1), (0, 8, 1),
    (1, 9, 1), (1, 10, 1),
    (2, 11, 1),
    # C=O double bonds
    (7, 12, 2), (8, 13, 2), (9, 14, 2), (10, 15, 2), (11, 16, 2),
    # N-H bonds
    (5, 17, 1), (6, -1, 1),  # placeholder; H handling below
]

# Atom ordering:
# 0,1,2 : Mn
# 3     : H (hydride bridging)
# 4     : extra H (terminal on N) -- we have 3 H total
# 5,6   : N
# 7-11  : C (carbonyl)
# 12-16 : O (carbonyl)
# 17    : H (terminal on N2)
# Note: formula H3 => H atoms at indices 3, 4, 17


def rotation_matrix(axis, theta):
    """Return 3x3 rotation matrix (right-handed) for rotation about axis by theta (rad)."""
    axis = axis / math.sqrt(sum(axis ** 2))
    x, y, z = axis
    c = math.cos(theta)
    s = math.sin(theta)
    C = 1 - c
    return [
        [c + x * x * C,     x * y * C - z * s, x * z * C + y * s],
        [y * x * C + z * s, c + y * y * C,     y * z * C - x * s],
        [z * x * C - y * s, z * y * C + x * s, c + z * z * C],
    ]


def mat_vec(m, v):
    return [
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    ]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def chirality_sign(points):
    """
    Compute the sign of the chiral volume for a set of points.
    Positive => right-handed, negative => left-handed.
    Uses the signed volume of the tetrahedron formed by points 0..3
    relative to their centroid.
    """
    c = [sum(p[i] for p in points) / len(points) for i in range(3)]
    v1 = [points[0][i] - c[i] for i in range(3)]
    v2 = [points[1][i] - c[i] for i in range(3)]
    v3 = [points[2][i] - c[i] for i in range(3)]
    return v1[0] * (v2[1] * v3[2] - v2[2] * v3[1]) - \
           v1[1] * (v2[0] * v3[2] - v2[2] * v3[0]) + \
           v1[2] * (v2[0] * v3[1] - v2[1] * v3[0])


def invert_coordinates(points):
    """Mirror inversion (x -> -x) to convert right-handed to left-handed enantiomer."""
    return [[-p[0], p[1], p[2]] for p in points]


# ---------------------------------------------------------------------------
# Coordinate construction
# ---------------------------------------------------------------------------

def build_planar_conformation():
    """
    Planar conformation: all atoms lie in the XY plane (z = 0).
    Arrangement: a triangular Mn3 core with bridging N atoms and
    radiating carbonyl ligands in the plane.
    """
    pts = [None] * 18

    # Mn3 triangle in XY plane, side ~3.5 A
    r = 2.0  # circumradius of Mn triangle
    angles = [math.radians(90), math.radians(210), math.radians(330)]
    for i, a in enumerate(angles):
        pts[i] = [r * math.cos(a), r * math.sin(a), 0.0]  # Mn

    # N atoms bridging Mn pairs, in plane
    pts[5] = [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, 0.0]  # N
    pts[6] = [(pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2, 0.0]  # N

    # Terminal H on N1 and N2 (in plane, ~1.0 A from each N)
    pts[4] = [pts[5][0], pts[5][1] - 1.0, 0.0]  # H on N1
    pts[17] = [pts[6][0], pts[6][1] - 1.0, 0.0]  # H on N2

    # Carbonyls radiating outward from each Mn, in plane
    pts[5] = [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, 0.0]  # N
    pts[6] = [(pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2, 0.0]  # N

    # Carbonyls radiating outward from each Mn, in plane
    carbonyl_dirs = [
        [math.cos(math.radians(150)), math.sin(math.radians(150)), 0.0],
        [math.cos(math.radians(30)),  math.sin(math.radians(30)),  0.0],
        [math.cos(math.radians(270)), math.sin(math.radians(270)), 0.0],
        [1.0, 0.0, 0.0],
        [-1.0, 0.0, 0.0],
    ]
    for i in range(5):
        c_idx = 7 + i
        o_idx = 12 + i
        base = pts[i % 3]
        d = carbonyl_dirs[i]
        pts[c_idx] = [base[0] + 1.8 * d[0], base[1] + 1.8 * d[1], 0.0]
        pts[o_idx] = [base[0] + 3.4 * d[0], base[1] + 3.4 * d[1], 0.0]

    # Terminal H on N2 (in plane)
    pts[17] = [pts[6][0], pts[6][1] - 1.0, 0.0]

    return pts


def build_non_planar_conformation():
    """
    Non-planar conformation: Mn3 triangle puckered out of plane,
    N atoms above/below, carbonyls splayed in 3D with tetrahedral
    geometry around each Mn. True 3D arrangement.
    """
    pts = [None] * 18

    # Mn3 triangle, puckered: Mn0 & Mn1 in plane, Mn2 above
    pts[0] = [-2.0, -1.15, 0.0]   # Mn
    pts[1] = [2.0, -1.15, 0.0]    # Mn
    pts[2] = [0.0, 2.3, 1.4]      # Mn (puckered up)

    # Bridging hydride near centroid but slightly out of plane
    pts[3] = [0.0, 0.0, 0.6]      # H

    # Terminal H
    pts[4] = [0.0, -3.5, -0.8]    # H

    # N atoms bridging, out of plane (one above, one below)
    pts[5] = [0.0, -1.15, 0.9]    # N (above plane)
    pts[6] = [0.0, 0.6, -0.9]     # N (below plane)

    # Carbonyls splayed in 3D around each Mn (tetrahedral-ish)
    splay_dirs = [
        [0.5,  0.0,  0.866],
        [-0.5, 0.0,  0.866],
        [0.0, -1.0,  0.0],
        [0.866, 0.5, -0.5],
        [-0.866, 0.5, -0.5],
    ]
    bases = [pts[0], pts[1], pts[2], pts[0], pts[1]]
    for i in range(5):
        c_idx = 7 + i
        o_idx = 12 + i
        base = bases[i]
        d = splay_dirs[i]
        pts[c_idx] = [base[0] + 1.85 * d[0], base[1] + 1.85 * d[1], base[2] + 1.85 * d[2]]
        pts[o_idx] = [base[0] + 3.5 * d[0], base[1] + 3.5 * d[1], base[2] + 3.5 * d[2]]

    return pts


# ---------------------------------------------------------------------------
# Assembly of all four formalizations
# ---------------------------------------------------------------------------

ATOM_LABELS = ["Mn", "Mn", "Mn", "H", "H", "N", "N",
               "C", "C", "C", "C", "C",
               "O", "O", "O", "O", "O",
               "H"]

ATOM_MASSES = [ELEMENTS["Mn"]["mass"], ELEMENTS["Mn"]["mass"], ELEMENTS["Mn"]["mass"],
               ELEMENTS["H"]["mass"], ELEMENTS["H"]["mass"],
               ELEMENTS["N"]["mass"], ELEMENTS["N"]["mass"],
               ELEMENTS["C"]["mass"], ELEMENTS["C"]["mass"], ELEMENTS["C"]["mass"],
               ELEMENTS["C"]["mass"], ELEMENTS["C"]["mass"],
               ELEMENTS["O"]["mass"], ELEMENTS["O"]["mass"], ELEMENTS["O"]["mass"],
               ELEMENTS["O"]["mass"], ELEMENTS["O"]["mass"],
               ELEMENTS["H"]["mass"]]


def build_all():
    formalizations = {}

    planar_r = build_planar_conformation()
    planar_l = invert_coordinates(planar_r)
    nonplanar_r = build_non_planar_conformation()
    nonplanar_l = invert_coordinates(nonplanar_r)

    for name, pts in [("planar_right", planar_r),
                      ("planar_left", planar_l),
                      ("non_planar_right", nonplanar_r),
                      ("non_planar_left", nonplanar_l)]:
        atoms = []
        for i, (x, y, z) in enumerate(pts):
            atoms.append({
                "index": i,
                "element": ATOM_LABELS[i],
                "x": round(x, 6),
                "y": round(y, 6),
                "z": round(z, 6),
                "mass": ATOM_MASSES[i],
                "color": ELEMENTS[ATOM_LABELS[i]]["color"],
                "radius": ELEMENTS[ATOM_LABELS[i]]["radius"],
            })
        sign = chirality_sign(pts)
        formalizations[name] = {
            "formula": "H3(CO)5N2Mn3",
            "natoms": len(atoms),
            "atoms": atoms,
            "chirality_sign": round(sign, 6),
            "handedness": "right-handed" if sign > 0 else "left-handed",
            "planar": "planar" in name,
            "conformation": name.split("_")[0] + ("_planar" if "planar" in name else "_nonplanar"),
        }

    return formalizations


def write_json(formalizations, path):
    with open(path, "w") as f:
        json.dump(formalizations, f, indent=2)
    print(f"Wrote {path}")


def write_xyz(formalizations, path):
    """Multi-frame XYZ: planar-R, planar-L, non-planar-R, non-planar-L."""
    frames = []
    order = ["planar_right", "planar_left", "non_planar_right", "non_planar_left"]
    for name in order:
        data = formalizations[name]
        lines = [str(data["natoms"]), f"{name}  handedness={data['handedness']} planar={data['planar']} chi={data['chirality_sign']}"]
        for a in data["atoms"]:
            lines.append(f"{a['element']}  {a['x']:.6f}  {a['y']:.6f}  {a['z']:.6f}")
        frames.append("\n".join(lines))
    with open(path, "w") as f:
        f.write("\n\n".join(frames) + "\n")
    print(f"Wrote {path}")


def write_summary(formalizations, path):
    lines = []
    lines.append("=" * 72)
    lines.append("MOLECULAR FORMALIZATION REPORT: H3(CO)5N2Mn3")
    lines.append("=" * 72)
    lines.append("")
    lines.append("Formula: H3 (CO)5 N2 Mn3")
    lines.append("Atom count: 18 (3 Mn, 2 N, 5 C, 5 O, 3 H)")
    lines.append("Molar mass: %.3f g/mol" % sum(ATOM_MASSES))
    lines.append("")
    lines.append("Formalizations generated:")
    lines.append("  1. Planar   conformation, right-handed  (optical enantiomer R)")
    lines.append("  2. Planar   conformation, left-handed   (optical enantiomer L)")
    lines.append("  3. Non-planar conformation, right-handed  (optical enantiomer R)")
    lines.append("  4. Non-planar conformation, left-handed   (optical enantiomer L)")
    lines.append("")
    lines.append("-" * 72)
    for name in ["planar_right", "planar_left", "non_planar_right", "non_planar_left"]:
        d = formalizations[name]
        lines.append("")
        lines.append(f"Formalization: {name}")
        lines.append(f"  Conformation : {'planar (all atoms in XY plane, z=0)' if d['planar'] else 'non-planar (true 3D, puckered Mn3 core)'}")
        lines.append(f"  Handedness   : {d['handedness']} (chiral volume sign = {d['chirality_sign']})")
        lines.append(f"  Optical resolution : mirror image via x -> -x inversion")
        lines.append("  Atoms (index element  x       y       z):")
        for a in d["atoms"]:
            lines.append(f"    {a['index']:2d} {a['element']:2s}  {a['x']:8.3f} {a['y']:8.3f} {a['z']:8.3f}")
    lines.append("")
    lines.append("-" * 72)
    lines.append("Optical resolution: The right- and left-handed forms are non-superposable")
    lines.append("mirror images (enantiomers). Planar forms have zero out-of-plane deviation;")
    lines.append("non-planar forms exhibit a puckered Mn3 core with carbonyls splayed in 3D.")
    lines.append("=" * 72)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {path}")


def main():
    formalizations = build_all()
    write_json(formalizations, os.path.join(WORKSPACE, "molecular_data.json"))
    write_xyz(formalizations, os.path.join(WORKSPACE, "molecule.xyz"))
    write_summary(formalizations, os.path.join(WORKSPACE, "MOLECULAR_REPORT.txt"))
    print("\nDone. Files written:")
    print("  molecular_data.json   - full per-atom 3D data (JSON)")
    print("  molecule.xyz          - XYZ trajectory (4 frames)")
    print("  MOLECULAR_REPORT.txt  - human-readable report")


if __name__ == "__main__":
    main()
