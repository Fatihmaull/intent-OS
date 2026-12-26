"""Regressions: stuck recovery, swallowed Stop, orphaned lab, and token parsing."""

import http.client
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock

from brainhub.__main__ import Handler
from brainhub.control import Hub
from brainhub.sync import recover, refresh

ROOT = Path(__file__).resolve().parent.parent


class RecoveryDeadlockTests(unittest.TestCase):
    def recover(self, action, turn_state, decision=None, local="berjalan"):
        lab = Mock()
        activities = []
        if decision:
            activities = [dict(requestId=0, turnId="t", status="resolved",
                               detail=dict(decision=decision))]
        lab.ao.conversation.return_value = dict(
            turns=[dict(id="t", state=turn_state)], messages=[], activities=activities
        )
        old = dict(id="s", role="reviewer", status="berjalan", worker="w", ao_turn="t", request=0)
        before = dict(selected="s", sessions=[old])
        target = dict(selected="s", sessions=[dict(old, status=local)])
        done = recover(lab, before, action, target, str(uuid.uuid4()))
        if done:
            refresh(lab, target)
        return done, target["sessions"][0]["status"]

    def test_turn_that_ended_before_recovery_does_not_freeze_the_hub(self):
        cases = [
            ("allow", "completed", "allow", "berjalan", "selesai"),
            ("allow", "failed", "allow", "berjalan", "gagal"),
            ("deny", "interrupted", "reject", "dihentikan", "dihentikan"),
            ("stop", "failed", None, "dihentikan", "gagal"),
            ("advance", "failed", None, "selesai", "gagal"),
            ("advance", "interrupted", None, "selesai", "dihentikan"),
        ]
        for action, state, decision, local, expected in cases:
            with self.subTest(action=action, state=state):
                self.assertEqual(self.recover(action, state, decision, local), (True, expected))

    def test_unfinished_or_mismatched_effects_stay_unresolved(self):
        for action, state, decision in [
            ("deny", "running", "reject"), ("allow", "completed", "reject"),
            ("stop", "running", None), ("advance", "running", None),
        ]:
            with self.subTest(action=action, state=state):
                self.assertFalse(self.recover(action, state, decision)[0])


class AdapterInputTests(unittest.TestCase):
    def test_cancel_sent_together_with_another_frame_is_not_swallowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, BRAINHUB_LAB_ROOT=tmp)
            proc = subprocess.Popen(
                [sys.executable, str(ROOT / "brainhub/acp_fixture.py"), "acp"],
                env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            )
            try:
                prompt = [{"type": "text", "text": "LAB_build_" + "a" * 32}]
                frames = [
                    dict(id=1, method="session/new", params=dict(cwd=tmp)),
                    dict(id=2, method="session/prompt", params=dict(prompt=prompt)),
                    dict(id=3, method="session/set_mode", params={}),
                    dict(method="session/cancel", params={}),
                ]
                proc.stdin.write("".join(json.dumps(f) + "\n" for f in frames).encode())
                proc.stdin.flush()
                replies = []
                reader = threading.Thread(
                    target=lambda: replies.extend(json.loads(proc.stdout.readline()) for _ in range(3))
                )
                reader.daemon = True
                reader.start()
                reader.join(5)
                self.assertIn(dict(jsonrpc="2.0", id=2, result=dict(stopReason="cancelled")), replies)
            finally:
                proc.kill()
                proc.wait()
                proc.stdin.close()
                proc.stdout.close()


class ShutdownTests(unittest.TestCase):
    def test_terminating_the_hub_still_closes_the_lab(self):
        code = """
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock
import brainhub.__main__ as app
root = Path(sys.argv.pop())
@contextmanager
def lab(*a, **k):
    try:
        yield Mock(root=root, codex=False)
    finally:
        (root / 'closed').write_text('yes')
app.laboratory = lab
app.EventSync = Mock()
sys.argv[1:] = ['--port', '0', '--ao-lab', 'ao']
app.main()
"""
        for signum in (signal.SIGTERM, signal.SIGHUP):
            with self.subTest(signal=signum), tempfile.TemporaryDirectory() as tmp:
                proc = subprocess.Popen([sys.executable, "-c", code, tmp], cwd=ROOT,
                                        stdout=subprocess.PIPE)
                try:
                    self.assertIn(b"Brainmaxxing", proc.stdout.readline())
                    time.sleep(0.2)
                    proc.send_signal(signum)
                    proc.wait(timeout=5)
                    self.assertTrue((Path(tmp) / "closed").exists())
                finally:
                    proc.kill()
                    proc.wait()
                    proc.stdout.close()


class TokenTests(unittest.TestCase):
    def test_non_ascii_token_is_rejected_cleanly(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.hub, server.token = Hub(":memory:"), "test-only-token"
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
        try:
            origin = f"http://127.0.0.1:{server.server_port}"
            conn.request("POST", "/api/input", "{}", {"Origin": origin, "X-Hub-Token": "caf\xe9"})
            self.assertEqual(conn.getresponse().status, 403)
        finally:
            conn.close()
            server.shutdown()
            thread.join(3)
            server.server_close()
            server.hub.db.close()


if __name__ == "__main__":
    unittest.main()
