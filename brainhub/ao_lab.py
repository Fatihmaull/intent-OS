"""Exercise the pinned AO binary against a disposable Git project without an AI login."""

import json
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from .ao import AO, AOError, ResultUnavailable
from .control import BRIEF, REVISION, selected


RESULT_WAIT = 15


class NotReady(TimeoutError):
    """AO kept answering without the expected value, unlike a lost connection."""


def await_value(read, matches, label, seconds=15):
    deadline = time.monotonic() + seconds
    last = None
    while time.monotonic() < deadline:
        try:
            last = read()
            if matches(last):
                return last
        except (AOError, ValueError) as error:
            last = str(error)
        time.sleep(0.15)
    raise NotReady(f"{label}: {str(last)[-1200:]}")


class Lab:
    """Bind the control menu to an isolated daemon and scripted Chat provider."""

    def __init__(self, ao, project, root):
        self.ao = ao
        self.project = project
        self.root = root
        self.codex = False

    def wait_turn(self, session, expected):
        def read():
            return self.ao.conversation(session["worker"])["turns"]

        def matches(turns):
            return any(
                t["state"] == expected
                and (not session.get("ao_turn") or t["id"] == session["ao_turn"])
                for t in turns
            )

        turns = await_value(read, matches, expected)
        return next(
            t["id"]
            for t in turns
            if t["state"] == expected
            and (not session.get("ao_turn") or t["id"] == session["ao_turn"])
        )

    def verify_patch(self, session):
        version, patches = self.ao.workspace(session["worker"])
        if "\n".join(patches) != session["ao_diff"]:
            raise ValueError("Versi patch berubah. Review dibatalkan.")

    def read_result(self, current, retry=False):
        expected = "test_distinct_ids" if current["revision"] == 2 else "test_repeated_id"
        try:
            version, patches = await_value(
                lambda: self.ao.workspace(current["worker"]),
                lambda result: expected in "\n".join(result[1]),
                "Diff worktree",
                1 if retry else RESULT_WAIT,
            )
            report = (self.root / current["marker"]).with_suffix(".result").read_text()
        except (NotReady, FileNotFoundError) as error:
            raise ResultUnavailable(str(error)) from error
        current.update(
            workspace_version=version, ao_diff="\n".join(patches), test_result=report
        )

    def run(self, action, before, after, event_id):
        old, current = selected(before), selected(after)
        if action in ("review", "revise", "accept", "diff"):
            self.verify_patch(old)
        if action in ("delegate", "review", "revise", "codex"):
            command = uuid.UUID(event_id).hex
            current["marker"] = command
            task = "build" if action == "delegate" else action
            brief = BRIEF if task in ("build", "codex") else REVISION
            if task == "codex":
                if not self.codex:
                    raise ValueError("Codex belum aktif.")
                (self.root / (command + ".ticket")).write_text(brief)
            if task == "review":
                brief = "Tinjau snapshot " + old["workspace_version"] + "\n" + old["ao_diff"]
            prompt = f"LAB_{task}_{command} " + brief
            if action == "revise":
                sent = self.ao.message(old["worker"], prompt, event_id)
                current["ao_turn"] = sent["turnId"]
            else:
                response = self.ao.delegate(self.project, prompt, event_id, "opencode")
                current["worker"] = response["workerId"]
            current["ao_turn"] = self.wait_turn(current, "running")
        elif action == "stop":
            self.ao.interrupt(old["worker"], old["ao_turn"])
            self.wait_turn(old, "interrupted")
        elif action in ("advance", "ask"):
            self.wait_turn(old, "running")
            marker = self.root / old["marker"]
            tmp = marker.with_suffix(".tmp")
            tmp.write_text(action)
            tmp.replace(marker)
            if action == "ask":
                pending = await_value(lambda: self.approvals(old), bool, "Izin baca")[0]
                current["request"] = pending["requestId"]
                current["permission"] = pending["summary"]
            else:
                self.wait_turn(old, "completed")
                if current["role"] == "builder":
                    self.read_result(current)
        elif action in ("allow", "deny"):
            requests = self.approvals(old)
            decision = "allow" if action == "allow" else "reject"
            if not any(
                x["requestId"] == old["request"]
                and any(d["id"] == decision for d in x["detail"]["decisions"])
                for x in requests
            ):
                raise ValueError("Izin berubah.")
            self.ao.resolve(old["worker"], old["request"], decision)
            await_value(lambda: self.approvals(old), lambda rows: not rows, "Resolusi izin")
            self.wait_turn(old, "running" if action == "allow" else "completed")
            current.pop("permission", None)
            if action == "deny":
                current["status"] = "izin ditolak"

    def approvals(self, session):
        conversation = self.ao.conversation(session["worker"])
        return [
            x
            for x in conversation.get("activities", [])
            if x["activityKind"] == "approval"
            and x["status"] == "pending"
            and x["turnId"] == session["ao_turn"]
        ]

    def close(self):
        for session in self.ao.request("/api/v1/sessions")["sessions"]:
            if session.get("projectId") == self.project and not session.get("isTerminated"):
                try:
                    self.ao.request(self.ao.session_path(session["id"]) + "/kill", {})
                except (AOError, OSError):
                    pass


@contextmanager
def laboratory(binary, codex=False):
    version = subprocess.check_output([binary, "--version"], text=True).strip()
    if "0.15.9 commit b9504148a7f8" not in version:
        raise ValueError(f"Biner di luar versi pilot: {version}")
    with tempfile.TemporaryDirectory(prefix="bh-", dir="/tmp") as temp:
        root = Path(temp).resolve()
        repo = root / "pilot"
        binpath = root / "bin"
        binpath.mkdir()
        shim = binpath / "opencode"
        shim.write_bytes(
            ("#!" + sys.executable + "\n").encode()
            + Path(__file__).with_name("acp_fixture.py").read_bytes()
        )
        shim.chmod(0o700)
        with socket.socket() as port_picker:
            port_picker.bind(("127.0.0.1", 0))
            port = port_picker.getsockname()[1]
        tmux = shutil.which("tmux")
        if tmux:
            (binpath / "tmux").symlink_to(tmux)
        env = {
            "HOME": temp,
            "PATH": f"{binpath}:/usr/bin:/bin",
            "TMPDIR": temp,
            "PYTHONDONTWRITEBYTECODE": "1",
            "AO_DATA_DIR": str(root / "data"),
            "AO_RUN_FILE": str(root / "running.json"),
            "AO_TELEMETRY_REMOTE": "off",
            "AO_PORT": str(port),
            "BRAINHUB_LAB_ROOT": str(root),
            "OPENCODE_DATA_DIR": str(root / "ocdata"),
        }
        if codex:
            cli = shutil.which("codex")
            if (
                not cli
                or subprocess.run(
                    [cli, "login", "status"], capture_output=True, check=False
                ).returncode
            ):
                raise RuntimeError("Login Codex CLI belum siap.")
            env.update(BRAINHUB_CODEX=cli, BRAINHUB_LOGIN_DIR=str(Path.home()))
        for args in (
            ["init", "-q", "-b", "main", str(repo)],
            [
                "-C",
                str(repo),
                "-c",
                "user.name=Lab",
                "-c",
                "user.email=lab@example.invalid",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                "Initialize pilot",
            ],
            ["-C", str(repo), "remote", "add", "origin", str(repo)],
            ["-C", str(repo), "fetch", "-q", "origin", "main"],
            ["-C", str(repo), "remote", "set-head", "origin", "main"],
        ):
            subprocess.run(["git", *args], check=True, env=env)
        with (root / "daemon.log").open("w+") as log:
            # Let the hub drain Chat sessions before the daemon receives Ctrl+C.
            def launch():
                return subprocess.Popen(
                    [binary, "daemon"],
                    cwd=root,
                    env=env,
                    stdout=log,
                    stderr=log,
                    start_new_session=True,
                )

            proc = launch()

            def ready_client():
                deadline = time.monotonic() + 25
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        log.seek(0)
                        raise ConnectionError(log.read()[-700:])
                    try:
                        run = json.loads((root / "running.json").read_text())
                        if run["pid"] != proc.pid:
                            raise ValueError("Identitas daemon uji berbeda.")
                        ao = AO(run["port"])
                        ready = ao.request("/readyz")
                        if ready["pid"] == proc.pid and ready["status"] == "ready":
                            return ao
                    except (OSError, ValueError, AOError):
                        pass
                    time.sleep(0.15)
                raise TimeoutError("Daemon tidak siap dalam 25 detik.")

            try:
                ao = ready_client()
                ao.request("/api/v1/agents/readiness")
                cfg = {role: {"agent": "opencode"} for role in ("worker", "orchestrator")}
                cfg["agentConfig"] = {"permissions": "default"}
                project = ao.request("/api/v1/projects", {"path": str(repo), "config": cfg})[
                    "project"
                ]
                project_id = project["id"]
                if project_id not in {p["id"] for p in ao.request("/api/v1/projects")["projects"]}:
                    raise RuntimeError("Proyek uji gagal didaftarkan.")
                lab = Lab(ao, project_id, root)
                lab.codex = codex

                def ensure_running():
                    nonlocal proc
                    if proc.poll() is not None:
                        proc = launch()
                        lab.ao = ready_client()

                lab.ensure_running = ensure_running
                lab.process = lambda: proc
                try:
                    yield lab
                finally:
                    if proc.poll() is None:
                        lab.close()
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                # Workers may finish flushing files just after daemon shutdown.
                # Keep cleanup bounded and surface failures instead of hiding them.
                for attempt in range(50):
                    try:
                        shutil.rmtree(root)
                        break
                    except FileNotFoundError:
                        break
                    except OSError:
                        if attempt == 49:
                            raise
                        time.sleep(0.1)
