"""Lab ACP peer with an optional single-use Codex worker. Only the temporary AO lab puts this file on its PATH."""

import json
import os
import re
import select
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path

LEDGER = """def total(transactions):
    entries = {}
    for request_id, amount in transactions:
        entries.setdefault(request_id, amount)
    return sum(entries.values())
"""
REGRESSION = """import unittest
from ledger import total

class LedgerTests(unittest.TestCase):
    def test_repeated_id(self):
        self.assertEqual(total([("a", 20), ("a", 20)]), 20)
"""
REVISION_TEST = """
    def test_distinct_ids(self):
        self.assertEqual(total([("a", 20), ("b", 20)]), 40)
"""


def emit(**fields):
    print(json.dumps({"jsonrpc": "2.0", **fields}), flush=True)


def reply(sid, seq, text):
    emit(
        method="session/update",
        params={
            "sessionId": sid,
            "update": {
                "sessionUpdate": "agent_message_chunk",
                "content": {"type": "text", "text": text},
            },
        },
    )
    emit(id=seq, result={"stopReason": "end_turn"})


def permission(sid):
    emit(
        id="fixture-read",
        method="session/request_permission",
        params={
            "sessionId": sid,
            "toolCall": {"toolCallId": "read-1", "title": "Baca ledger.py", "kind": "read"},
            "options": [
                {"optionId": "allow", "name": "Izinkan sekali", "kind": "allow_once"},
                {"optionId": "reject", "name": "Tolak", "kind": "reject_once"},
            ],
        },
    )


def handle_task(sid, seq, workspace, task, marker):
    """Wait for a lab control or an ACP cancellation while a turn is running."""
    while True:
        if select.select([sys.stdin], [], [], 0.05)[0]:
            line = sys.stdin.readline()
            if not line:
                return
            frame = json.loads(line)
            if frame.get("method") == "session/cancel":
                emit(id=seq, result={"stopReason": "cancelled"})
                return
            if frame.get("id") == "fixture-read":
                decision = frame.get("result", {}).get("outcome", {}).get("optionId")
                if decision != "allow":
                    reply(sid, seq, "Izin ditolak.")
                    return
            elif "id" in frame:
                emit(id=frame["id"], result={})
        if not marker.exists():
            continue
        command = marker.read_text()
        marker.unlink()
        if command == "ask":
            permission(sid)
        if command == "advance":
            message = "Fixture selesai."
            if task in ("build", "revise"):
                (workspace / "ledger.py").write_text(LEDGER)
                tests = REGRESSION + (REVISION_TEST if task == "revise" else "")
                (workspace / "test_ledger.py").write_text(tests)
                result = subprocess.run(
                    [sys.executable, "-B", "-m", "unittest", "test_ledger"],
                    cwd=workspace,
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                message = "Tes lulus" if result.returncode == 0 else "Tes gagal"
                marker.with_suffix(".result").write_text(message)
            reply(sid, seq, message)
            return


def run_codex(sid, seq, workspace, marker):
    ticket = marker.with_suffix(".ticket")
    if not ticket.is_file() or "BRAINHUB_CODEX" not in os.environ:
        emit(id=seq, error={"code": -32000, "message": "Tiket Codex tidak tersedia."})
        return
    ticket.rename(marker.with_suffix(".consumed"))
    brief = marker.with_suffix(".consumed").read_text()
    prompt = (
        brief + " Buat ledger.py dengan fungsi total(transactions) untuk daftar pasangan "
        "(request_id, amount). Hitung hanya transaksi pertama per ID. Buat test_ledger.py "
        "dengan unittest untuk ID berulang dan ID berbeda bernilai sama. Jalankan tes. "
        "Batasi perubahan pada kedua file itu. Jangan commit atau akses jaringan. "
        "Jawab singkat dalam bahasa Indonesia dengan hasil tes."
    )
    env = {
        "HOME": os.environ["BRAINHUB_LOGIN_DIR"],
        "PATH": "/usr/bin:/bin:/opt/homebrew/bin",
        "LANG": "en_US.UTF-8",
        "TMPDIR": os.environ["TMPDIR"],
    }
    result = marker.with_suffix(".reply")
    args = [
        os.environ["BRAINHUB_CODEX"],
        "exec",
        "--ignore-user-config",
        "--ephemeral",
        "--sandbox",
        "workspace-write",
        prompt,
    ]
    with result.open("w") as out:
        proc = None
        termination_requested = False

        def terminate_adapter(signum, frame):
            nonlocal termination_requested
            termination_requested = True

        previous_term = signal.signal(signal.SIGTERM, terminate_adapter)
        try:
            if termination_requested:
                raise SystemExit(128 + signal.SIGTERM)
            proc = subprocess.Popen(
                args,
                cwd=workspace,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            deadline = time.monotonic() + 240
            marker.with_suffix(".process.json").write_text(json.dumps({"pid": proc.pid, "workspace": str(workspace)}))
            while proc.poll() is None:
                if termination_requested:
                    raise SystemExit(128 + signal.SIGTERM)
                if time.monotonic() > deadline:
                    emit(id=seq, error={"code": -32000, "message": "Batas waktu Codex tercapai."})
                    return
                if select.select([sys.stdin], [], [], 0.15)[0]:
                    line = sys.stdin.readline()
                    if not line or json.loads(line).get("method") == "session/cancel":
                        emit(id=seq, result={"stopReason": "cancelled"})
                        return
            if termination_requested:
                raise SystemExit(128 + signal.SIGTERM)
        finally:
            try:
                if proc is not None and proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
            finally:
                signal.signal(signal.SIGTERM, previous_term)
    if proc.returncode or not result.stat().st_size:
        emit(
            id=seq,
            error={
                "code": -32000,
                "message": f"Codex berhenti dengan kode {proc.returncode}. Periksa login dan kuota.",
            },
        )
    else:
        reply(sid, seq, result.read_text()[:4000])


def serve():
    # select() cannot see lines that a buffered reader already took, such as a Stop.
    sys.stdin = open(0, "rb", buffering=0)
    sid = uuid.uuid4().hex
    workspace = None
    root = Path(os.environ["BRAINHUB_LAB_ROOT"]).resolve()
    while line := sys.stdin.readline():
        frame = json.loads(line)
        method, seq = frame.get("method"), frame.get("id")
        params = frame.get("params", {})
        if method == "initialize":
            emit(id=seq, result={"protocolVersion": 1, "agentCapabilities": {}, "authMethods": []})
        elif method in ("session/new", "session/load", "session/resume"):
            workspace = Path(params["cwd"]).resolve()
            emit(id=seq, result={"sessionId": sid})
        elif method == "session/prompt":
            prompt = " ".join(p.get("text", "") for p in params.get("prompt", []))
            background = workspace is None or any(
                part in ("background-tasks", "model-discovery") for part in workspace.parts
            )
            task = re.search(r"LAB_(build|review|revise|codex)_([a-f0-9]{32})", prompt)
            if background:
                reply(sid, seq, '{"title":"Ledger pilot","slug":"ledger-pilot"}')
            elif task and workspace.is_relative_to(root):
                if task[1] == "codex":
                    run_codex(sid, seq, workspace, root / task[2])
                else:
                    handle_task(sid, seq, workspace, task[1], root / task[2])
            else:
                reply(sid, seq, "Fixture siap.")
        elif method and seq is not None:
            emit(id=seq, result={})


if __name__ == "__main__":
    if sys.argv[1:2] == ["acp"]:
        serve()
    elif sys.argv[1:2] == ["auth"]:
        print("0 credentials")
    elif sys.argv[1:2] == ["--version"]:
        print("1.0.0")
    else:
        sys.exit(2)
