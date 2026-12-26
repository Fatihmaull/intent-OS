"""Synthetic packet transport, calibration and window stability for the local pilot."""

import math
import random
import statistics
import time
from collections import deque

from .signal import (
    BAND,
    RATE,
    SAMPLES,
    TARGETS,
    bandpass,
    classify,
    decode,
    fixture,
    moments,
    weighted,
)

# One person's calibration: about two minutes, with a rest at neutral between targets.
ROUND = ("next", "neutral", "select", "neutral")
ROUNDS = 5
LEAD = RATE  # The gaze moves to the new cue; not used for fitting.
HOLD = RATE * 5
STEP = RATE // 5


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


def mix(trials):
    """Channel weights that keep the most target power for this person."""
    # Larger root of det(P - r T) = 0, with P the power at the watched target and T the total.
    windows = [(m[1][label], m[0]) for label, ms in trials if label in TARGETS for m in ms]
    (pa, pb, pc), (ta, tb, tc) = [[sum(v) for v in zip(*side)] for side in zip(*windows)]
    a, b, c = ta * tc - tb * tb, pa * tc + pc * ta - 2 * pb * tb, pa * pc - pb * pb
    if a <= 1e-12 * ta * tc:
        raise ValueError("Kedua kanal berisi sinyal yang sama.")
    root = (b + math.sqrt(max(0, b * b - 4 * a * c))) / (2 * a)
    rows = (pa - root * ta, pb - root * tb), (pb - root * tb, pc - root * tc)
    x, y = max(rows, key=lambda row: math.hypot(*row))
    length = math.hypot(x, y)
    return [y / length, -x / length] if length else [1.0, 0.0]


def held(scores, target=None):
    """Highest level that two consecutive windows both reach for the same target."""
    return max(
        min(a[k], b[k])
        for a, b in zip(scores, scores[1:])
        for k in ([target] if target else TARGETS)
    )


def limits(trials):
    weights = mix(trials)
    levels = {"target": [], "neutral": []}
    for label, ms in trials:
        scores = [weighted(m, weights) for m in ms]
        if label in TARGETS:
            levels["target"].append(held(scores, label))
        else:
            levels["neutral"].append(held(scores))
    rest, typical = max(levels["neutral"]), statistics.median(levels["target"])
    if typical <= rest:
        raise ValueError("Sinyal target belum terpisah dari netral.")
    threshold = (rest + typical) / 2
    # A neutral limit at the threshold selects more, but one long gaze can then select twice.
    return {
        "weights": weights,
        "threshold": threshold,
        "idle": (rest + threshold) / 2,
        "margin": 0.1,
    }


def choice(labels):
    """What the hub would act on in one trial: an unsure window blocks targets until neutral."""
    armed = True
    for a, b in zip(labels, labels[1:]):
        if a == "uncertain":
            armed = False
        elif a == b == "neutral":
            armed = True
        elif a == b and armed:
            return a
    return "neutral"


def personal(recordings):
    """Fit one person's weights and limits, scored on rounds left out of the fit."""
    trials = []
    for label, rows in recordings:
        starts = range(0, len(rows) - SAMPLES + 1, STEP)
        windows = [list(zip(*rows[s : s + SAMPLES]))[1:] for s in starts]
        trials.append((label, [moments([bandpass(c) for c in w]) for w in windows]))
    profile = limits(trials)
    size = len(ROUND)
    counts = {key: {} for key in ("next", "select", "neutral")}
    correct = 0
    for start in range(0, len(trials), size):
        try:
            fitted = limits(trials[:start] + trials[start + size :])
        except ValueError:
            fitted = None
        for label, ms in trials[start : start + size]:
            seen = [classify(weighted(m, fitted["weights"]), fitted) for m in ms] if fitted else []
            result = choice(seen)
            counts[label][result] = counts[label].get(result, 0) + 1
            correct += int(label == result)
    profile.update(
        backend="cca",
        samples=SAMPLES,
        rate=RATE,
        band=BAND,
        source="personal",
        created=time.time(),
        correct=correct,
        total=len(trials),
        matrix=counts,
    )
    return profile


class Recording:
    """Labeled trials of one person, kept in memory only."""

    def __init__(self):
        self.plan = ROUND * ROUNDS
        self.trials = []
        self.rows = []

    @property
    def cue(self):
        return self.plan[len(self.trials)]

    @property
    def done(self):
        return len(self.trials) == len(self.plan)

    def add(self, rows):
        self.rows.extend(rows)
        if len(self.rows) >= LEAD + HOLD:
            self.trials.append((self.cue, self.rows[LEAD : LEAD + HOLD]))
            self.rows = []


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
        self.until_decode = STEP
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
        self.recording = None

    def tick(self, focus, now):
        if focus not in ("select", "next", "neutral", "gap", "flat", "bad"):
            raise ValueError("Target tidak dikenal.")
        elapsed = 0 if self.last_tick is None else now - self.last_tick
        too_late = elapsed > 0.45 and not math.isclose(elapsed, 0.45, rel_tol=0, abs_tol=1e-12)
        if focus in ("gap", "bad") or too_late or elapsed < 0:
            self.dropped += 1
            self.last_tick = now
            self.window = Window(decoder=self.decoder)
            if self.recording:
                self.recording.rows = []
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
        if self.recording:
            self.recording.add(rows)
        return self.window.push(rows, start, self.profile)

    def status(self):
        return {
            "samples": self.offset,
            "fill": len(self.window.rows) / SAMPLES,
            "dropped": self.dropped,
            "scores": self.window.scores,
            "candidate": self.window.emitted,
            "focus": self.focus,
            "recording": self.recording
            and {
                "cue": self.recording.cue,
                "trial": len(self.recording.trials) + 1,
                "total": len(self.recording.plan),
            },
            "trace": [[round(x, 2), round(y, 2)] for _, x, y in list(self.window.rows)[-125:]],
        }
