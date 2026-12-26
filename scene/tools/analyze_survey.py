#!/usr/bin/env python3
"""Analyze the Insta360 X6 INSV IMU and write an honest, reproducible survey estimate.

Inputs are produced by tools/extract_survey.py or telemetry-parser:
  build/survey/imu_normalized.npz  (t, g [deg/s], a [m/s^2])
  build/survey/metadata.json

This is a gait-based estimate, NOT a surveyed position. The INSV has no position
or GPS fix: only angular rate and specific force. Absolute step length is not
observable from the IMU alone. We report cadence/step count (well constrained),
the camera's pan around the corner (not the walker's body heading), and a central
distance scenario with explicit uncertainty.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from scipy import signal
except ImportError:
    # Local analysis environment installed scipy here; any regular scipy works.
    sys.path.insert(0, "/tmp/scipy-lib")
    from scipy import signal


ROOT = Path(__file__).resolve().parents[1]
SURVEY = ROOT / "build" / "survey"
OUT = ROOT / "exports" / "survey"
OUT.mkdir(parents=True, exist_ok=True)

G0 = 9.80665
MAIN_LO, MAIN_HI = 1.5, 53.8  # clear walking cadence band
TURN = (17.0, 20.0)            # camera sweep / corner manoeuvre
LEG_SPLIT = 18.0                 # central corner estimate (seconds)
LEG_MEAN = 0.90                    # effective inverted-pendulum length (m)
STEP_CENTRAL = 0.50                 # central scenario (m / step)
STEP_LOW, STEP_HIGH = 0.45, 0.60     # plausible walking scenario band


def quat_mul(q: np.ndarray, r: np.ndarray) -> np.ndarray:
    w1, x1, y1, z1 = q.T
    w2, x2, y2, z2 = r.T
    return np.stack(
        [
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ],
        axis=1,
    )


def qrot(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Rotate vectors v by unit quaternions q (w, x, y, z)."""
    u = q[:, 1:4]
    w = q[:, 0:1]
    return v + 2 * w * np.cross(u, v) + 2 * np.cross(u, np.cross(u, v))


def moving_average(x: np.ndarray, n: int) -> np.ndarray:
    pad = n // 2
    xp = np.pad(x, ((pad, pad), (0, 0)), mode="edge")
    c = np.cumsum(np.vstack([np.zeros((1, x.shape[1])), xp]), axis=0)
    return (c[n : n + len(x)] - c[: len(x)]) / n


def integrate_gyro(t: np.ndarray, g: np.ndarray) -> np.ndarray:
    """Integrate body rates to q(body -> initial body/world)."""
    w = np.radians(g)
    dt = np.diff(t, prepend=t[0])
    q = np.zeros((len(t), 4))
    q[0] = [1.0, 0.0, 0.0, 0.0]
    for k in range(len(t) - 1):
        om = 0.5 * (w[k] + w[k + 1])
        n = np.linalg.norm(om)
        a = n * dt[k + 1] * 0.5
        dq = np.array([np.cos(a), *(np.sin(a) * om / n)]) if n > 1e-12 else np.array([1.0, 0, 0, 0])
        qn = quat_mul_one(q[k], dq)
        q[k + 1] = qn / np.linalg.norm(qn)
    return q


def quat_mul_one(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array(
        [
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ]
    )


def tilt_correct(t: np.ndarray, aw: np.ndarray, fs: float, win_s: float = 5.0) -> np.ndarray:
    """Slow gravity tracking corrects roll/pitch drift, preserving 0.5-3 Hz gait."""
    glp = moving_average(aw, int(win_s * fs))
    norm = np.linalg.norm(glp, axis=1)
    target = np.stack([np.zeros(len(t)), -norm, np.zeros(len(t))], axis=1)
    axis = np.cross(glp, target)
    s = np.linalg.norm(axis, axis=1)
    dot = np.einsum("ij,ij->i", glp, target)
    ang = np.arctan2(s, dot)
    axis = axis / np.maximum(s[:, None], 1e-12)
    qc = np.concatenate([np.cos(ang / 2)[:, None], axis * np.sin(ang / 2)[:, None]], axis=1)
    return qrot(qc, aw)


def main() -> None:
    d = np.load(SURVEY / "imu_normalized.npz")
    t, g, a = d["t"], d["g"], d["a"]
    fs = 1.0 / float(np.median(np.diff(t)))
    q = integrate_gyro(t, g)
    aw_raw = qrot(q, a)
    aw = tilt_correct(t, aw_raw, fs)
    np.savez(SURVEY / "world_accel_corrected.npz", t=t, aw=aw, q=q)

    # Camera heading relative to the start. Y is the vertical axis in this stream.
    w, x, y, z = q.T
    camera_yaw = np.degrees(np.arctan2(2 * (w * y + x * z), 1 - 2 * (y * y + x * x)))

    # Vertical gait signal. The mean gravity vector is removed, then 6 Hz LP removes
    # sensor noise; 1.2-2.2 Hz isolates the ~1.6 Hz step cadence.
    ay = aw[:, 1] + G0
    ay_lp = signal.sosfiltfilt(signal.butter(4, 6, "lowpass", fs=fs, output="sos"), ay)
    ay_bp = signal.sosfiltfilt(signal.butter(4, [1.2, 2.2], "bandpass", fs=fs, output="sos"), ay)
    peaks, props = signal.find_peaks(ay_bp, prominence=0.25, distance=int(0.3 * fs))
    peak_t = t[peaks]
    main_mask = (peak_t > MAIN_LO) & (peak_t < MAIN_HI)
    walk_t = peak_t[main_mask]
    walk_prom = props["prominences"][main_mask]
    assert len(walk_t) == 83, len(walk_t)

    # Per-step vertical double integral, with mean acceleration removed inside
    # each peak-to-peak interval and zero initial vertical velocity/position.
    pp, step_len_pend = [], []
    for i in range(len(walk_t) - 1):
        a0, b0 = walk_t[i], walk_t[i + 1]
        m = (t >= a0) & (t <= b0)
        tt = t[m]
        acc = ay_lp[m] - ay_lp[m].mean()
        dtv = np.diff(tt, prepend=tt[0])
        vel = np.cumsum(acc * dtv)
        pos = np.cumsum(vel * dtv)
        rng = float(pos.max() - pos.min())
        pp.append(rng)
        step_len_pend.append(2 * math.sqrt(2 * LEG_MEAN * rng))
    pp = np.array(pp)
    step_len_pend = np.array(step_len_pend)
    intervals = np.diff(walk_t)
    leg1 = walk_t < LEG_SPLIT
    n1, n2 = int(leg1.sum()), int((~leg1).sum())
    assert (n1, n2) == (26, 57), (n1, n2)

    with (OUT / "steps.csv").open("w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(
            [
                "step_index", "peak_time_s", "interval_to_next_s", "prominence_mps2",
                "vertical_osc_pp_m", "pendulum_step_length_m", "segment",
            ]
        )
        for i in range(len(walk_t)):
            wr.writerow(
                [
                    i + 1, f"{walk_t[i]:.3f}",
                    f"{intervals[i]:.3f}" if i < len(intervals) else "",
                    f"{walk_prom[i]:.3f}", f"{pp[i]:.4f}" if i < len(pp) else "",
                    f"{step_len_pend[i]:.3f}" if i < len(step_len_pend) else "",
                    "leg1" if leg1[i] else "leg2",
                ]
            )

    yaw_turn = camera_yaw[(t >= 16.5) & (t <= 20.5)]
    summary = {
        "source": "Insta360 X6 INSV gyro record id3 (raw accel+gyro); no GPS",
        "sample_count": int(len(t)),
        "sample_rate_hz": round(fs, 2),
        "imu_time_range_s": [round(float(t[0]), 3), round(float(t[-1]), 3)],
        "gait_band_hz": [1.2, 2.2],
        "steps_detected_main_walk": int(len(walk_t)),
        "walk_start_s": round(float(walk_t[0]), 3),
        "walk_end_s": round(float(walk_t[-1]), 3),
        "walk_duration_s": round(float(walk_t[-1] - walk_t[0]), 2),
        "mean_step_interval_s": round(float(intervals.mean()), 3),
        "median_step_interval_s": round(float(np.median(intervals)), 3),
        "cadence_steps_per_s": round(1.0 / float(intervals.mean()), 3),
        "cadence_steps_per_min": round(60.0 / float(intervals.mean()), 1),
        "turn_window_s": list(TURN),
        "corner_boundary_assumed_s": LEG_SPLIT,
        "camera_yaw_sweep_peak_to_peak_deg": round(float(yaw_turn.max() - yaw_turn.min()), 1),
        "camera_yaw_note": "camera sweep only; not body turn angle or walking heading",
        "steps_leg1": n1,
        "steps_leg2": n2,
        "pendulum_model": {
            "effective_length_m": LEG_MEAN,
            "mean_vertical_osc_pp_cm": round(float(pp.mean() * 100), 2),
            "mean_step_length_m": round(float(step_len_pend.mean()), 3),
            "total_distance_m": round(float(step_len_pend.sum()), 1),
            "note": "camera vertical oscillation; likely lower bound for COM vault",
        },
        "scenario_step_lengths_m": {
            str(s): {
                "total_m": round(len(walk_t) * s, 1),
                "leg1_m": round(n1 * s, 1),
                "leg2_m": round(n2 * s, 1),
            }
            for s in [STEP_LOW, STEP_CENTRAL, 0.55, STEP_HIGH, 0.65]
        },
        "central_estimate": {
            "assumed_step_length_m": STEP_CENTRAL,
            "total_m": round(len(walk_t) * STEP_CENTRAL, 1),
            "leg1_m": round(n1 * STEP_CENTRAL, 1),
            "leg2_m": round(n2 * STEP_CENTRAL, 1),
        },
        "plausible_distance_band_m": [
            round(len(walk_t) * STEP_LOW, 1), round(len(walk_t) * STEP_HIGH, 1)
        ],
        "caveat": "No absolute scale in IMU; distance is a gait-model estimate, not a surveyed length.",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    draw_chart(t, ay_bp, walk_t, yaw_turn, camera_yaw, intervals, pp, summary)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            pass
    return ImageFont.load_default()


def draw_chart(t, yb, walk_t, yaw_turn, camera_yaw, intervals, pp, summary) -> None:
    W, H = 1800, 1220
    img = Image.new("RGB", (W, H), "#0b1220")
    dr = ImageDraw.Draw(img, "RGBA")
    BG, PANEL, GRID = "#0b1220", "#111c2e", "#22314a"
    TXT, MUTED, TEAL, AMBER, BLUE, ROSE = "#e8f0fb", "#8fa3bf", "#2dd4bf", "#fbbf24", "#60a5fa", "#fb7185"
    F_TITLE, F_SUB = font(38, True), font(21)
    F_PANEL, F_SMALL, F_BIG = font(24, True), font(17), font(34, True)
    dr.text((64, 38), "INSV IMU SURVEY", font=font(20, True), fill=TEAL)
    dr.text((64, 68), "Courtyard walk · 56.1 s · Insta360 X6", font=F_TITLE, fill=TXT)
    dr.text((64, 118), "57,100 samples at 1002 Hz · raw accelerometer + gyro · no GPS fix", font=F_SUB, fill=MUTED)
    dr.rounded_rectangle((1360, 54, 1736, 118), radius=14, fill="#3b1d0d", outline="#9a4a12")
    dr.text((1382, 71), "GAIT ESTIMATE · NOT A SURVEY", font=font(20, True), fill=AMBER)

    def panel(x0, y0, w, h, title, tag):
        dr.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=22, fill=PANEL, outline=GRID, width=2)
        dr.text((x0 + 30, y0 + 22), title, font=F_PANEL, fill=TXT)
        dr.text((x0 + w - 26 - dr.textlength(tag, font=F_SMALL), y0 + 26), tag, font=F_SMALL, fill=MUTED)
        # Leave a header strip above the plot for the title, headline and subline.
        return x0 + 66, y0 + 126, x0 + w - 34, y0 + h - 58

    def axes(x0, y0, x1, y1, xmin, xmax, ymin, ymax, yticks, xlabel="time (s)", yfmt="{:.0f}", grid=True):
        def sx(v): return x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)
        def sy(v): return y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)
        if grid:
            for yv in yticks:
                yy = sy(yv)
                dr.line((x0, yy, x1, yy), fill=GRID, width=1)
                lab = yfmt.format(yv)
                dr.text((x0 - 14 - dr.textlength(lab, font=F_SMALL), yy - 10), lab, font=F_SMALL, fill=MUTED)
            for xv in [v for v in [0, 10, 20, 30, 40, 50, 56] if xmin <= v <= xmax]:
                xx = sx(xv)
                dr.text((xx - 8, y1 + 12), str(xv), font=F_SMALL, fill=MUTED)
            dr.text(((x0 + x1) / 2, y1 + 40), xlabel, font=F_SMALL, fill=MUTED, anchor="ma")
        return sx, sy

    def shade_turn(x0, y0, x1, y1, sx):
        a, b = sx(TURN[0]), sx(TURN[1])
        dr.rectangle((a, y0, b, y1), fill=(251, 191, 36, 24))
        dr.line((a, y0, a, y1), fill=(251, 191, 36, 130), width=2)
        dr.line((b, y0, b, y1), fill=(251, 191, 36, 130), width=2)

    # A. Vertical acceleration with step detections.
    x0, y0, x1, y1 = panel(64, 160, 836, 442, "Vertical gait signal", "1.2–2.2 Hz band")
    sx, sy = axes(x0, y0, x1, y1, -0.2, 57, -1.7, 1.9, [-1.5, -0.75, 0, 0.75, 1.5], yfmt="{:+.1f}")
    shade_turn(x0, y0, x1, y1, sx)
    m = (t >= -0.2) & (t <= 57)
    idx = np.where(m)[0][::5]
    pts = [(sx(float(t[k])), sy(float(np.clip(yb[k], -1.7, 1.9)))) for k in idx]
    dr.line(pts, fill=TEAL, width=3, joint="curve")
    for tt in walk_t:
        k = np.argmin(abs(t - tt))
        yy = float(np.clip(yb[k], -1.7, 1.9))
        dr.ellipse((sx(float(tt)) - 4, sy(yy) - 4, sx(float(tt)) + 4, sy(yy) + 4), fill=AMBER)
    dr.text((x0 + 16, y0 - 68), "83 clear steps", font=F_BIG, fill=TXT)
    dr.text((x0 + 16, y0 - 32), "1.59 steps/s  ·  95.2 steps/min  ·  mean step interval 0.630 s", font=F_SMALL, fill=MUTED)
    dr.text((sx(17.2), y1 - 24), "turn / pan", font=F_SMALL, fill=AMBER)

    # B. Camera yaw: clearly label it as camera orientation, not walking heading.
    x0, y0, x1, y1 = panel(900, 160, 772, 442, "Camera heading from gyro", "pan ≠ body turn")
    sx, sy = axes(x0, y0, x1, y1, -0.2, 57, -75, 40, [-60, -30, 0, 30], yfmt="{:+.0f}°")
    shade_turn(x0, y0, x1, y1, sx)
    dr.line((x0, sy(0), x1, sy(0)), fill=GRID, width=1)
    pts = [(sx(float(t[k])), sy(float(np.clip(camera_yaw[k], -75, 40)))) for k in idx]
    dr.line(pts, fill=BLUE, width=3, joint="curve")
    dr.text((x0 + 16, y0 - 68), "≈ 47° sweep around corner", font=F_BIG, fill=TXT)
    dr.text((x0 + 16, y0 - 32), "Operator pans left, then right; heading swings back toward its earlier level", font=F_SMALL, fill=MUTED)

    # C. Step interval variability.
    x0, y0, x1, y1 = panel(64, 620, 836, 500, "Step interval", "rhythm slows at corner")
    sx, sy = axes(x0, y0, x1, y1, 1.5, 54, 0.42, 0.92, [0.5, 0.6, 0.7, 0.8, 0.9], yfmt="{:.1f}")
    shade_turn(x0, y0, x1, y1, sx)
    dr.line((x0, sy(float(intervals.mean())), x1, sy(float(intervals.mean()))), fill=GRID, width=2)
    pts = [(sx(float(walk_t[i])), sy(float(intervals[i]))) for i in range(len(intervals))]
    dr.line(pts, fill=AMBER, width=2)
    for xx, yy in pts:
        dr.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=AMBER)
    dr.text((x0 + 16, y0 - 68), "0.630 s mean interval", font=F_BIG, fill=TXT)
    dr.text((x0 + 16, y0 - 32), "Intervals stretch to 0.85–0.88 s near the turn", font=F_SMALL, fill=MUTED)

    # D. Cumulative distance scenarios.
    x0, y0, x1, y1 = panel(900, 620, 772, 500, "Distance scenarios", "no absolute scale in IMU")
    sx, sy = axes(x0, y0, x1, y1, -0.2, 57, 0, 60, [0, 15, 30, 45, 60], yfmt="{:.0f}")
    shade_turn(x0, y0, x1, y1, sx)
    # Scenario band 0.45-0.60 m/step.
    for sl, col, alpha, width in [(STEP_HIGH, "#334155", 150, 0), (STEP_LOW, "#334155", 180, 0), (STEP_CENTRAL, TEAL, 255, 4)]:
        pts = [(sx(float(walk_t[0])), sy(0.0))]
        for i in range(1, len(walk_t)):
            pts += [(sx(float(walk_t[i])), sy(float(i * sl))), (sx(float(walk_t[i])), sy(float(i * sl)))]
        pts.append((sx(float(walk_t[-1])), sy(float(len(walk_t) * sl))))
        if width:
            dr.line(pts, fill=col, width=width, joint="curve")
        else:
            dr.line(pts, fill=col, width=18)
    # Re-draw central line on top of band.
    pts = [(sx(float(walk_t[0])), sy(0.0))] + [(sx(float(tt)), sy(float((i + 1) * STEP_CENTRAL))) for i, tt in enumerate(walk_t)]
    dr.line(pts, fill=TEAL, width=4)
    bx = sx(float(walk_t[0] if LEG_SPLIT <= walk_t[0] else LEG_SPLIT))
    dr.line((sx(LEG_SPLIT), y0, sx(LEG_SPLIT), y1), fill=AMBER, width=2)
    dr.text((x0 + 16, y0 - 68), "≈ 41.5 m central", font=F_BIG, fill=TXT)
    dr.text((x0 + 16, y0 - 32), "Assumes 0.50 m/step · plausible band 37–50 m", font=F_SMALL, fill=MUTED)
    dr.text((sx(18.4), sy(37.5)), "leg 2  ≈ 28.5 m", font=F_SMALL, fill=TEAL)
    dr.text((sx(1.5), sy(9.0)), "leg 1 ≈ 13.0 m", font=F_SMALL, fill=TEAL)

    dr.line((64, 1150, 1736, 1150), fill=GRID, width=1)
    dr.text((64, 1166), "Turn window shaded amber (17–20 s). Leg split at 18.0 s. Distances are estimates, not direct IMU measurements.", font=F_SMALL, fill=MUTED)
    img.save(OUT / "imu_timeline.png")


if __name__ == "__main__":
    main()
