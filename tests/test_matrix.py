"""Additional boundary and concurrency cases from TEST_PLAN.md."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from brainhub.control import Conflict, Hub
from test_hub import Pilot


class MatrixTests(unittest.TestCase):
    def test_preview_deadline_boundaries(self):
        for elapsed, accepted in ((29.999, True), (30.0, False), (30.001, False)):
            with self.subTest(elapsed=elapsed):
                now = [100.0]
                hub = Hub(':memory:', clock=lambda: now[0])
                try:
                    pilot = Pilot(hub)
                    pilot.choose('delegate')
                    pilot.input('neutral')
                    event = pilot.event('select')
                    now[0] += elapsed
                    if accepted:
                        hub.input(event)
                    else:
                        with self.assertRaises(Conflict):
                            hub.input(event)
                    self.assertEqual(len(hub.snapshot()['sessions']), 2 if accepted else 1)
                finally:
                    hub.db.close()

    def test_two_tabs_confirm_same_version(self):
        for iteration in range(20):
            with self.subTest(iteration=iteration):
                hub = Hub(':memory:')
                try:
                    pilot = Pilot(hub)
                    pilot.choose('delegate')
                    pilot.input('neutral')
                    events = [pilot.event('select'), pilot.event('select')]
                    def submit(event):
                        try:
                            hub.input(event)
                            return 'accepted'
                        except Conflict:
                            return 'stale'
                    with ThreadPoolExecutor(2) as pool:
                        results = list(pool.map(submit, events))
                    self.assertCountEqual(results, ['accepted', 'stale'])
                    self.assertEqual(len(hub.snapshot()['sessions']), 2)
                    self.assertIsNone(hub.snapshot()['pending'])
                finally:
                    hub.db.close()

    def test_stale_tab_after_navigation(self):
        hub = Hub(':memory:')
        try:
            pilot = Pilot(hub)
            pilot.input('neutral')
            old = pilot.event('select')
            pilot.input('next')
            with self.assertRaises(Conflict):
                hub.input(old)
            self.assertEqual(len(hub.snapshot()['sessions']), 1)
            self.assertIsNone(hub.snapshot()['pending'])
        finally:
            hub.db.close()

class SignalBoundaryTests(unittest.TestCase):
    def test_window_packet_boundaries(self):
        from brainhub.signal import fixture
        from brainhub.stream import Window
        for gap, bad in ((0.011, False), (0.012, False), (-0.012, False), (0.013, True), (-0.013, True)):
            window = Window()
            rows = fixture('select')
            window.push(rows[:25], 0)
            self.assertEqual(window.push(rows[25:50], .1 + gap), 'bad' if bad else None)
        for amplitude, bad in ((7.99, False), (8, True), (8.01, True), (-7.99, False), (-8, True), (-8.01, True)):
            window = Window()
            rows = fixture('select')[:25]
            rows[0] = (0, amplitude, 0)
            self.assertEqual(window.push(rows, 0), 'bad' if bad else None)

    def test_tick_discontinuity_boundaries(self):
        from brainhub.stream import Stream
        for delta, bad in ((.1, False), (.449, False), (.45, False), (.451, True), (-.001, True)):
            with self.subTest(delta=delta):
                stream = Stream()
                stream.tick('select', .1)
                self.assertEqual(stream.tick('select', .1+delta), 'bad' if bad else None)

    def test_calibration_failure_preserves_profile(self):
        from unittest.mock import patch
        hub = Hub(':memory:')
        try:
            previous = hub.calibrate()['calibration']
            Pilot(hub).choose('delegate')
            with patch('brainhub.control.calibrate', side_effect=ValueError('injected overlap')):
                with self.assertRaises(ValueError):
                    hub.calibrate()
            self.assertEqual(hub.snapshot()['calibration'], previous)
            self.assertEqual(len(hub.snapshot()['sessions']), 1)
            self.assertIsNone(hub.snapshot()['pending'])
            self.assertFalse(hub.snapshot()['armed'])
            self.assertEqual(hub.stream.profile, previous)
        finally:
            hub.db.close()

class AcceptanceTests(unittest.TestCase):
    def test_ao_requires_explicit_successful_tests(self):
        from brainhub.control import options, initial, new_session
        state=initial()
        builder=new_session('builder','Builder','selesai',worker='ao-worker')
        builder['revision']=2
        reviewer=new_session('reviewer','Reviewer','selesai',source=builder['id'],source_revision=2)
        state['sessions'] += [builder,reviewer];state['selected']=builder['id']
        for result in (None,'','Tes gagal','unknown'):
            builder['test_result']=result
            self.assertNotIn('accept',dict(options(state)))
        builder['test_result']='Tes lulus'
        self.assertIn('accept',dict(options(state)))
