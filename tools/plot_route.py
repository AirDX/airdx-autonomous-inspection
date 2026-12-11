#!/usr/bin/env python3
"""Plot the inspection route defined in ros/inspection_master/src/path_ref.py.

The waypoints are read straight from path_ref.py (no copy), then replayed with a
simple kinematic model of the same switching logic the ROS node uses:
advance to the next waypoint once the vehicle is within 1 m of it, after a 1 s hold.

The replay is a kinematic illustration of the waypoint logic, NOT flight data and
NOT a PX4 simulation. Vehicle limits below are assumptions chosen to look like a
small multirotor in position mode.

Usage:  python3 tools/plot_route.py   ->  docs/inspection_route.png
"""
import ast
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "ros" / "inspection_master" / "src" / "path_ref.py"
OUT = ROOT / "docs" / "inspection_route.png"

# --- read the waypoint list `wps = [...]` from path_ref.py -------------------
tree = ast.parse(SRC.read_text())
wps = None
for node in tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "wps":
        wps = ast.literal_eval(node.value)
P = np.array([w[:3] for w in wps], dtype=float)  # x, y, z in the local ENU frame [m]

# --- kinematic replay (assumed limits) ----------------------------------------
DT, VMAX, AMAX, KP = 0.02, 2.0, 2.5, 1.2      # s, m/s, m/s^2, 1/s
ACCEPT, HOLD = 1.0, 1.0                         # m, s  (same as path_ref.py)

p = np.array([0.0, 0.0, 0.0]); v = np.zeros(3); t = 0.0
k = 0; hold = 0.0; traj = [(t, *p)]; reached = []
while k < len(P) and t < 400:
    e = P[k] - p
    v_cmd = KP * e
    n = np.linalg.norm(v_cmd)
    if n > VMAX:
        v_cmd *= VMAX / n
    dv = v_cmd - v
    n = np.linalg.norm(dv)
    if n > AMAX * DT:
        dv *= AMAX * DT / n
    v += dv; p = p + v * DT; t += DT
    traj.append((t, *p))
    if np.linalg.norm(P[k] - p) < ACCEPT:
        hold += DT
        if hold >= HOLD:
            reached.append(t); k += 1; hold = 0.0
    else:
        hold = 0.0
T = np.array(traj)
path_len = np.sum(np.linalg.norm(np.diff(T[:, 1:], axis=0), axis=1))

# --- figure -------------------------------------------------------------------
BG, FG, AMBER, CYAN, GRID = "#07111D", "#DCE6F0", "#F2A900", "#4CC3E8", "#22344A"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": FG, "axes.labelcolor": FG,
                     "xtick.color": FG, "ytick.color": FG, "axes.edgecolor": GRID})
fig = plt.figure(figsize=(14, 6.2), facecolor=BG)

ax = fig.add_subplot(1, 2, 1, projection="3d", facecolor=BG)
ax.plot(T[:, 1], T[:, 2], T[:, 3], color=AMBER, lw=2, label="replayed path")
ax.scatter(P[:, 0], P[:, 1], P[:, 2], color=CYAN, s=36, depthshade=False, label="waypoints")
for i, w in enumerate(P):
    ax.text(w[0], w[1], w[2] + 0.7, str(i + 1), color=CYAN, fontsize=8)
for a in (ax.xaxis, ax.yaxis, ax.zaxis):
    a.set_pane_color((0.03, 0.07, 0.11, 1.0)); a._axinfo["grid"]["color"] = GRID
ax.set_xlabel("x [m]"); ax.set_ylabel("y [m]"); ax.set_zlabel("z [m]")
ax.set_box_aspect((np.ptp(T[:, 1]) + 4, np.ptp(T[:, 2]) + 4, np.ptp(T[:, 3]) + 4))
ax.view_init(elev=24, azim=-58)
ax.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
ax.set_title("Inspection route, path_ref.py (14 waypoints)", color=FG, fontsize=12, pad=4)

bx = fig.add_subplot(2, 2, 2, facecolor=BG)
bx.plot(T[:, 2], T[:, 1], color=AMBER, lw=1.8)
bx.scatter(P[:, 1], P[:, 0], color=CYAN, s=22, zorder=3)
for i, w in enumerate(P):
    bx.annotate(str(i + 1), (w[1], w[0]), xytext=(4, 4), textcoords="offset points", color=CYAN, fontsize=8)
bx.set_xlabel("y [m]"); bx.set_ylabel("x [m]"); bx.set_aspect("equal", adjustable="datalim")
bx.grid(color=GRID, lw=0.6); bx.set_title("Top view", color=FG, fontsize=11)

cx = fig.add_subplot(2, 2, 4, facecolor=BG)
cx.plot(T[:, 0], T[:, 3], color=AMBER, lw=1.8)
for tr in reached:
    cx.axvline(tr, color=CYAN, lw=0.6, alpha=0.5)
cx.set_xlabel("time [s]"); cx.set_ylabel("altitude z [m]"); cx.grid(color=GRID, lw=0.6)
cx.set_title(f"Altitude; vertical lines = waypoint reached   ({path_len:.0f} m, {T[-1,0]:.0f} s)",
             color=FG, fontsize=11)

fig.text(0.01, 0.01, "Kinematic replay of the waypoint-switching logic (1 m acceptance, 1 s hold); "
         f"assumed limits {VMAX} m/s, {AMAX} m/s². Illustration, not flight data.",
         color="#8FA3B8", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 1))
OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=150, facecolor=BG)
print(f"saved {OUT}  |  path {path_len:.1f} m, {T[-1,0]:.1f} s, {len(reached)}/{len(P)} waypoints")
