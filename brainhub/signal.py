"""Two-channel, two-target CCA baseline for synthetic windows (no dependencies)."""

import math
import random

RATE = 250
SAMPLES = RATE * 2
TARGETS = {"next": 10, "select": 12}


def fixture(label, seed=7):
    rng = random.Random(seed)
    rows = []
    for i in range(SAMPLES):
        t = i / RATE
        f = TARGETS.get(label, 0)
        channels = [
            math.sin(2 * math.pi * f * t + phase) + rng.gauss(0, 0.45) if f else rng.gauss(0, 0.45)
            for phase in (0, 0.8)
        ]
        if label == "flat":
            channels = [0, 0]
        rows.append((i, *channels))
    if label == "gap":
        del rows[SAMPLES // 2]
    return rows


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def basis(columns):
    vectors = []
    for column in columns:
        mean = sum(column) / len(column)
        v = [x - mean for x in column]
        for previous in vectors:
            overlap = dot(v, previous)
            v = [x - overlap * y for x, y in zip(v, previous)]
        length = math.sqrt(dot(v, v))
        if length > 1e-8:
            vectors.append([x / length for x in v])
    return vectors


def reference(frequency):
    return basis(
        [
            [wave(2 * math.pi * frequency * h * i / RATE) for i in range(SAMPLES)]
            for h in (1, 2)
            for wave in (math.sin, math.cos)
        ]
    )


REFERENCES = {target: reference(f) for target, f in TARGETS.items()}


def correlation(channels, refs):
    # Largest singular value of Q_eeg.T @ Q_ref for two EEG channels.
    a, b = [[dot(channel, ref) for ref in refs] for channel in channels]
    aa, bb, ab = dot(a, a), dot(b, b), dot(a, b)
    return math.sqrt(max(0, (aa + bb + math.hypot(aa - bb, 2 * ab)) / 2))


def decode(rows, profile=None):
    limits = profile or {"threshold": 0.65, "idle": 0.30, "margin": 0.18}
    if len(rows) != SAMPLES or any(
        len(row) != 3 or row[0] != rows[0][0] + i or any(not math.isfinite(x) for x in row)
        for i, row in enumerate(rows)
    ):
        return "bad", {}
    channels = basis(list(zip(*rows))[1:])
    if len(channels) != 2:
        return "bad", {}
    scores = {k: correlation(channels, refs) for k, refs in REFERENCES.items()}
    first, second = sorted(scores, key=scores.get, reverse=True)
    if scores[first] < limits["idle"]:
        return "neutral", scores
    if scores[first] < limits["threshold"] or scores[first] - scores[second] < limits["margin"]:
        return "uncertain", scores
    return first, scores
