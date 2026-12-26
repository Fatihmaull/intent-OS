import math
import random
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from brainhub.control import Hub
from brainhub.decoders import CCADecoder, UniversalBrainDecoder
from brainhub.signal import RATE, TARGETS, bandpass, decode, moments, weighted
from brainhub.stream import HOLD, ROUND, ROUNDS, choice, personal


def trial(label, name, gain=(1, 0), noise=(1, 1)):
    """One gaze by a person whose channels differ in target strength and noise."""
    rng = random.Random(name)
    return [
        (
            i,
            *(
                g * math.sin(math.tau * TARGETS.get(label, 0) * i / RATE + 0.4) + rng.gauss(0, n)
                for g, n in zip(gain, noise)
            ),
        )
        for i in range(HOLD)
    ]


def person(**kind):
    return [(label, trial(label, f"{r}-{i}", **kind)) for r in range(ROUNDS) for i, label in enumerate(ROUND)]


class PersonalTests(unittest.TestCase):
    def test_weights_follow_the_channel_that_carries_the_target(self):
        for gain, strong in (((1, 0), 0), ((0, 1), 1)):
            profile = personal(person(gain=gain))
            self.assertGreater(abs(profile["weights"][strong]), 0.95)
            self.assertLess(profile["idle"], profile["threshold"])
            self.assertEqual((profile["correct"], profile["total"]), (20, 20))
            self.assertTrue(CCADecoder().accepts(profile))
            for label in ("next", "select", "neutral"):
                self.assertEqual(decode(trial(label, "new", gain=gain)[:500], profile)[0], label)

    def test_weights_are_the_best_mix(self):
        recordings = person(gain=(1, 0.5), noise=(1, 0.7))
        best = personal(recordings)["weights"]
        windows = [
            (label, moments([bandpass(c) for c in list(zip(*rows[:500]))[1:]]))
            for label, rows in recordings
            if label in TARGETS
        ]

        def total(w):
            return sum(weighted(m, w)[label] ** 2 for label, m in windows)

        grid = [(math.cos(a / 20), math.sin(a / 20)) for a in range(63)]
        self.assertGreater(total(best), max(map(total, grid)) * 0.995)

    def test_no_response_is_refused(self):
        with self.assertRaises(ValueError):
            personal(person(gain=(0, 0)))

    def test_same_signal_on_both_channels_is_refused(self):
        with self.assertRaises(ValueError):
            personal([(label, [(i, a, a) for i, a, _ in rows]) for label, rows in person()])

    def test_choice_follows_the_hub(self):
        for labels, expected in (
            (["next", "next"], "next"),
            (["next", "select", "next"], "neutral"),
            (["uncertain", "next", "next"], "neutral"),
            (["uncertain", "neutral", "neutral", "next", "next"], "next"),
            ([], "neutral"),
        ):
            self.assertEqual(choice(labels), expected)


class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "hub.sqlite3"
        self.hub = Hub(self.path)
        self.addCleanup(self.hub.close)
        self.now = 0

    def tick(self, signal="neutral"):
        s = self.hub.snapshot()
        self.now += 0.4
        with patch("brainhub.control.time.monotonic", return_value=self.now):
            return self.hub.tick(
                dict(id=str(uuid.uuid4()), version=s["version"], session=s["selected"], signal=signal)
            )

    def run_until(self, done):
        for _ in range(500):
            state = self.tick()
            if done(state):
                return state
        self.fail("Kalibrasi tidak selesai.")

    def test_guided_trials_make_a_saved_profile_without_any_action(self):
        self.hub.record()
        cues = []

        def finished(state):
            step = state["stream"]["recording"]
            if step and step["trial"] > len(cues):
                cues.append(step["cue"])
            return not step

        state = self.run_until(finished)
        self.assertEqual(tuple(cues), ROUND * ROUNDS)
        self.assertEqual(state["calibration"]["source"], "personal")
        self.assertTrue(state["decoder"]["calibrated"])
        self.assertFalse(state["armed"])
        self.assertFalse(state["history"])
        self.assertEqual(self.hub.db.execute("SELECT count(*) FROM inputs").fetchone()[0], 0)
        restored = Hub(self.path)
        self.addCleanup(restored.close)
        self.assertEqual(restored.stream.profile, state["calibration"])

    def test_a_gap_repeats_the_trial(self):
        self.hub.record()
        self.run_until(lambda s: s["stream"]["recording"]["trial"] == 2)
        for _ in range(5):
            self.tick()
        self.assertTrue(self.hub.stream.recording.rows)
        state = self.tick("gap")
        self.assertFalse(self.hub.stream.recording.rows)
        self.assertEqual(state["stream"]["recording"]["trial"], 2)

    def test_reconnect_cancels_and_keeps_the_old_profile(self):
        old = self.hub.calibrate()["calibration"]
        self.hub.record()
        self.tick()
        self.hub.reconnect()
        self.assertIsNone(self.hub.stream.recording)
        self.assertEqual(self.hub.snapshot()["calibration"], old)

    def test_refused_fit_keeps_the_old_profile_and_says_why(self):
        old = self.hub.calibrate()["calibration"]
        self.hub.record()
        with patch("brainhub.control.personal", side_effect=ValueError("Belum terpisah.")):
            state = self.run_until(lambda s: not s["stream"]["recording"])
        self.assertEqual(state["calibration"], old)
        self.assertIn("Belum terpisah.", state["note"])

    def test_other_decoder_is_refused(self):
        hub = Hub(":memory:", decoder=UniversalBrainDecoder(encoder=lambda *_: [1.0]))
        self.addCleanup(hub.close)
        with self.assertRaises(ValueError):
            hub.record()


if __name__ == "__main__":
    unittest.main()
