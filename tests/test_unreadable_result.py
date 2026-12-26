"""One unreadable AO diff must not take every other session offline."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from brainhub.ao_lab import Lab
from brainhub.control import Hub, new_session
from test_hub import Pilot

READY = ("v1", ["test_repeated_id"])


class UnreadableResultTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        (root / "m.result").write_text("Tes lulus")
        self.ao = Mock()
        self.states = {"w-bad": "completed", "w-good": "running"}
        self.ao.conversation.side_effect = lambda worker: dict(
            turns=[dict(id="t", state=self.states[worker])], messages=[], activities=[]
        )
        self.ao.workspace.side_effect = ValueError("Manifest belum siap untuk review.")
        self.hub = Hub(":memory:", lab=Lab(self.ao, "project", root))
        self.addCleanup(self.hub.close)
        fast = patch("brainhub.ao_lab.RESULT_WAIT", 0.2)
        fast.start()
        self.addCleanup(fast.stop)

    def add(self, role="builder", selected="bad"):
        state = self.hub.read()
        for name in ("bad", "good"):
            session = new_session(role if name == "bad" else "reviewer", name, "berjalan",
                                  worker="w-" + name, ao_turn="t", marker="m",
                                  source=state["sessions"][0]["id"], source_revision=0)
            state["sessions"].append(session)
            if name == selected:
                state["selected"] = session["id"]
        with self.hub.db:
            self.hub.save(state)

    def session(self, title, state=None):
        return next(s for s in (state or self.hub.snapshot())["sessions"] if s["title"] == title)

    def check_isolated(self):
        state = self.hub.snapshot()
        self.assertFalse(state.get("offline"))
        self.assertFalse(state.get("unresolved"))
        self.assertEqual(self.session("bad", state)["revision"], 0)
        self.assertEqual(self.session("good", state)["status"], "berjalan")
        self.assertEqual([m["id"] for m in state["menu"]], ["sessions"])

    def test_event_marks_only_that_session_and_reconnect_retries(self):
        self.add()
        self.hub.sync(5)
        self.check_isolated()
        self.assertEqual(self.session("bad")["status"], "hasil belum terbaca")
        calls = self.ao.workspace.call_count
        self.hub.sync(6)
        self.assertEqual(self.ao.workspace.call_count, calls)
        self.ao.workspace.side_effect = None
        self.ao.workspace.return_value = READY
        done = self.session("bad", self.hub.reconnect())
        self.assertEqual((done["status"], done["revision"], done["test_result"]),
                         ("selesai", 1, "Tes lulus"))
        self.assertNotIn("finding", done)

    def test_failed_command_recovers_without_locking_the_hub(self):
        self.add()
        self.states["w-bad"] = "running"
        lab = self.hub.lab

        def finish(*_):
            self.states["w-bad"] = "completed"
            raise ValueError("Diff worktree")

        with patch.object(lab, "run", side_effect=finish):
            pilot = Pilot(self.hub)
            pilot.input("neutral")
            pilot.input("next")
            pilot.input("neutral")
            self.assertTrue(pilot.input("select")["unresolved"])
        self.hub.reconnect()
        self.check_isolated()

    def test_codex_report_survives_an_unreadable_diff(self):
        self.add(role="codex")
        self.hub.sync(5)
        self.check_isolated()

    def test_lost_connection_still_marks_the_hub_offline(self):
        self.add()
        self.ao.workspace.side_effect = ConnectionRefusedError()
        with self.assertRaises(OSError):
            self.hub.sync(5)
        self.assertEqual(self.session("bad")["status"], "berjalan")


if __name__ == "__main__":
    unittest.main()
