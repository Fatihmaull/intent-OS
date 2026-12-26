"""Synthetic packet transport, calibration and window stability for the local pilot."""

import math
import random
import time
from collections import deque

from .signal import BAND, RATE, SAMPLES, TARGETS, decode, fixture


def calibrate():
    """Fit thresholds on labeled windows, then evaluate independent simulated trials."""
    idle, hits, gaps = [], [], []
    for label in ("next", "select", "neutral"):
        for seed in range(10):
            _, scores = decode(fixture(label, f"train-{label}-{seed}"))
            if label == "neutral":
                idle.append(max(scores.values()))
            else:
                hits.append(scores[label])
                gaps.append(scores[label] - min(scores.values()))
    if min(hits) <= max(idle) or min(gaps) < 0.15:
        raise ValueError("Kelas kalibrasi bertumpang tindih.")
    profile = {
        "idle": max(idle) + 0.06,
        "threshold": (min(hits) + max(idle)) / 2,
        "margin": min(gaps) / 2,
        "samples": SAMPLES,
        "rate": RATE,
        "band": BAND,
        "source": "synthetic",
        "created": time.time(),
    }
    labels = ("next", "select", "neutral")
    counts = {key: {} for key in labels}
    correct = 0
    for label in labels:
        for seed in range(8):
            result, _ = decode(fixture(label, f"test-{label}-{seed}"), profile)
            counts[label][result] = counts[label].get(result, 0) + 1
            correct += int(label == result)
    profile.update(correct=correct, total=24, matrix=counts)
    return profile


class Window:
    def __init__(self, decoder=None):
        self.decoder = decoder
        self.reset()

    def reset(self):
        self.rows = deque(maxlen=SAMPLES)
        self.last_time = None
        self.last_candidate = None
        self.streak = 0
        self.emitted = None
        self.until_decode = SAMPLES
        self.scores = {}

    def push(self, rows, timestamp, profile=None):
        # Timestamp is the monotonic capture time of the packet's first sample.
        if not rows or not math.isfinite(timestamp):
            raise ValueError("Paket kosong atau waktu tidak valid.")
        gap = abs(timestamp - self.last_time) if self.last_time is not None else 0
        discontinuity = gap > 0.012 and not math.isclose(gap, 0.012, rel_tol=0, abs_tol=1e-12)
        expected = self.rows[-1][0] + 1 if self.rows else rows[0][0]
        if discontinuity or any(
            len(row) != 3
            or row[0] != expected + i
            or any(not math.isfinite(v) or abs(v) >= 8 for v in row[1:])
            for i, row in enumerate(rows)
        ):
            self.reset()
            return "bad"
        self.last_time = timestamp + len(rows) / RATE
        self.rows.extend(rows)
        self.until_decode -= len(rows)
        if self.until_decode > 0:
            return None
        self.until_decode = RATE // 5
        if self.decoder is None:
            label, self.scores = decode(list(self.rows), profile)
        else:
            label, self.scores = self.decoder.decode(list(self.rows), profile)
        if label in ("bad", "uncertain"):
            self.streak = 0
            self.last_candidate = None
            self.emitted = None
            return label
        self.streak = self.streak + 1 if self.last_candidate == label else 1
        self.last_candidate = label
        if self.streak < 2 or self.emitted == label:
            return None
        self.emitted = label
        return label


class Stream:
    def __init__(self, decoder=None):
        self.decoder = decoder
        self.profile = None
        self.rng = random.Random()
        self.offset = 0
        self.last_tick = None
        self.focus = None
        self.window = Window(decoder=decoder)
        self.dropped = 0

    def tick(self, focus, now):
        if focus not in ("select", "next", "neutral", "gap", "flat", "bad"):
            raise ValueError("Target tidak dikenal.")
        elapsed = 0 if self.last_tick is None else now - self.last_tick
        too_late = elapsed > 0.45 and not math.isclose(elapsed, 0.45, rel_tol=0, abs_tol=1e-12)
        if focus in ("gap", "bad") or too_late or elapsed < 0:
            self.dropped += 1
            self.last_tick = now
            self.window = Window(decoder=self.decoder)
            return "bad"
        if focus != self.focus or self.last_tick is None:
            self.focus = focus
            self.last_tick = now
            self.window = Window(decoder=self.decoder)
            return None
        count = int(elapsed * RATE)
        if not count:
            return None
        self.last_tick += count / RATE
        rows = []
        for i in range(self.offset, self.offset + count):
            angle = math.tau * TARGETS.get(focus, 0) * i / RATE
            channels = [
                self.rng.gauss(0, 0.45) + (math.sin(angle + p) if focus in TARGETS else 0)
                for p in (0, 0.8)
            ]
            rows.append((i, *channels) if focus != "flat" else (i, 0, 0))
        start = self.offset / RATE
        self.offset += count
        return self.window.push(rows, start, self.profile)

    def status(self):
        return {
            "samples": self.offset,
            "fill": len(self.window.rows) / SAMPLES,
            "dropped": self.dropped,
            "scores": self.window.scores,
            "candidate": self.window.emitted,
            "focus": self.focus,
            "trace": [[round(x, 2), round(y, 2)] for _, x, y in list(self.window.rows)[-125:]],
        }
