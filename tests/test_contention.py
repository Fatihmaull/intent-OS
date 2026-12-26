"""P02: a slow AO daemon must not freeze the HUD, and bursts must not multiply reads."""

import threading
import time
import unittest
import uuid
from unittest.mock import Mock

from brainhub.control import Hub, new_session, selected
from brainhub.sync import EventSync
from test_hub import Pilot


def snapshot(state="running"):
    return {"turns": [{"id": "t", "state": state}], "messages": [], "activities": []}


class ContentionTests(unittest.TestCase):
    def setUp(self):
        self.lab = Mock(codex=False)
        self.lab.ao.conversation.return_value = snapshot()
        self.hub = Hub(":memory:", lab=self.lab)
        self.addCleanup(self.hub.db.close)
        self.pilot = Pilot(self.hub)
        self.release = threading.Event()
        self.entered = threading.Event()
        self.addCleanup(self.release.set)

    def block(self, result=None):
        def wait(*_):
            self.entered.set()
            self.release.wait(5)
            return result

        return wait

    def start(self, function, *args):
        thread = threading.Thread(target=function, args=args, daemon=True)
        thread.start()
        return thread

    def add_sessions(self, *statuses):
        state = self.hub.read()
        for i, status in enumerate(statuses):
            state["sessions"].append(
                new_session("reviewer", f"R{i}", status, worker=f"w{i}", ao_turn="t",
                            source=state["sessions"][0]["id"], source_revision=0)
            )
        with self.hub.db:
            self.hub.save(state)

    def begin_delegate(self):
        self.lab.run.side_effect = self.block()
        self.pilot.choose("delegate")
        self.pilot.input("neutral")
        event = self.pilot.event("select")
        thread = self.start(self.hub.input, event)
        self.assertTrue(self.entered.wait(2))
        return event, thread

    def prompt(self, function, *args):
        """Run while AO is blocked; fail instead of hanging when the lock is held."""
        result = []
        thread = self.start(lambda: result.append(function(*args)))
        thread.join(1)
        self.assertFalse(thread.is_alive(), "Terblokir oleh I/O AO")
        return result[0]

    def test_command_in_flight_does_not_block_or_duplicate(self):
        event, thread = self.begin_delegate()
        state = self.prompt(self.hub.snapshot)
        self.assertTrue(state["inflight"])
        self.assertEqual(state["menu"], [])
        self.assertTrue(self.prompt(self.hub.input, event)["inflight"])
        self.assertTrue(self.prompt(self.hub.reconnect)["inflight"])
        tick = dict(id=str(uuid.uuid4()), version=state["version"],
                    session=state["selected"], signal="neutral")
        self.assertIn("stream", self.prompt(self.hub.tick, tick))
        self.lab.ao.request.assert_not_called()
        self.release.set()
        thread.join(2)
        done = self.hub.snapshot()
        self.assertFalse(done["inflight"])
        self.assertFalse(done.get("unresolved"))
        self.assertEqual(len(done["sessions"]), 2)
        self.assertGreater(done["version"], state["version"])
        self.assertEqual(self.lab.run.call_count, 1)

    def test_preview_expiry_during_command_does_not_change_version(self):
        now = [100]
        self.hub.clock = lambda: now[0]
        _, thread = self.begin_delegate()
        version = self.prompt(self.hub.snapshot)["version"]
        now[0] += 31
        self.assertEqual(self.prompt(self.hub.snapshot)["version"], version)
        self.release.set()
        thread.join(2)
        self.assertGreater(self.hub.snapshot()["version"], version)

    def test_slow_sync_keeps_navigation_and_applies_result(self):
        self.add_sessions("berjalan")
        self.lab.ao.conversation.side_effect = self.block(snapshot("completed"))
        thread = self.start(self.hub.sync, 7)
        self.assertTrue(self.entered.wait(2))
        self.prompt(self.pilot.input, "neutral")
        self.prompt(self.pilot.input, "next")
        self.release.set()
        thread.join(2)
        state = self.hub.snapshot()
        self.assertEqual(state["sessions"][1]["status"], "selesai")
        self.assertEqual(state["ao_cursor"], 7)
        self.assertFalse(state["armed"])

    def test_sync_started_before_stop_cannot_overwrite_it(self):
        self.add_sessions("berjalan")
        state = self.hub.read()
        state["selected"] = state["sessions"][1]["id"]
        with self.hub.db:
            self.hub.save(state)
        replies = iter([self.block(snapshot("running")), lambda *_: snapshot("interrupted")])
        self.lab.ao.conversation.side_effect = lambda *a: next(replies)(*a)
        thread = self.start(self.hub.sync, 7)
        self.assertTrue(self.entered.wait(2))
        # The menu starts on Stop; it must run while the older read is still pending.
        self.prompt(self.pilot.input, "neutral")
        self.prompt(self.pilot.input, "select")
        self.lab.run.assert_called_once()
        self.release.set()
        thread.join(2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(selected(self.hub.snapshot())["status"], "dihentikan")

    def test_slow_reconnect_cancels_preview_first(self):
        self.add_sessions("berjalan")
        self.pilot.choose("delegate")
        self.lab.ao.conversation.side_effect = self.block(snapshot())
        thread = self.start(self.hub.reconnect)
        self.assertTrue(self.entered.wait(2))
        state = self.prompt(self.hub.snapshot)
        self.assertIsNone(state["pending"])
        self.assertFalse(state["armed"])
        self.release.set()
        thread.join(2)

    def test_events_skip_finished_sessions_but_reset_reads_all(self):
        self.add_sessions("berjalan", "selesai", "dihentikan")
        self.hub.sync(5)
        self.assertEqual(self.lab.ao.conversation.call_count, 1)
        self.hub.sync(6, reset=True)
        self.assertEqual(self.lab.ao.conversation.call_count, 4)

    def test_event_burst_is_coalesced_to_latest_cursor(self):
        self.add_sessions("berjalan")
        self.hub.sync(1)
        self.lab.ao.conversation.reset_mock()

        def slow(*_):
            time.sleep(0.02)
            return snapshot()

        self.lab.ao.conversation.side_effect = slow
        sync = None

        def events(cursor, stop):
            yield "ready", 1
            for seq in range(2, 202):
                yield "event", seq
            stop.wait(5)

        self.lab.ao.events.side_effect = events
        self.lab.ao.stop_events.side_effect = lambda: sync and sync.stop.set()
        sync = EventSync(self.hub)
        try:
            deadline = time.monotonic() + 3
            while self.hub.snapshot()["ao_cursor"] < 201 and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertEqual(self.hub.snapshot()["ao_cursor"], 201)
            self.assertLess(self.lab.ao.conversation.call_count, 20)
        finally:
            sync.close()

    def test_view_sends_only_the_open_diff(self):
        self.add_sessions("selesai")
        state = self.hub.read()
        state["sessions"][1]["ao_diff"] = "x" * 100_000
        state.update(selected=state["sessions"][1]["id"], patch=True)
        with self.hub.db:
            self.hub.save(state)
        view = self.hub.snapshot()
        self.assertEqual(len(view["diff"]), 100_000)
        self.assertNotIn("ao_diff", view["sessions"][1])


if __name__ == "__main__":
    unittest.main()
