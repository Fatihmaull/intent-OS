"""Small loopback client for the AO v0.15.9 surface used by the BCI lab."""

import http.client
import json
import socket
import time
from urllib.parse import quote


class AOError(Exception):
    def __init__(self, status, body):
        self.status = status
        super().__init__(f"HTTP {status}: {body[:400]}")


class WorkspaceRefreshing(ValueError):
    """The daemon has not yet published a complete workspace snapshot."""


class ResultUnavailable(ValueError):
    """AO answers, but this one session's finished result cannot be read."""


class AO:
    def __init__(self, port):
        self.port = port
        self.event_socket = None

    def request(self, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=8)
        try:
            conn.request(
                "GET" if body is None else "POST",
                path,
                None if body is None else json.dumps(body),
                {"Content-Type": "application/json"},
            )
            response = conn.getresponse()
            payload = response.read().decode()
            if not 200 <= response.status < 300:
                raise AOError(response.status, payload)
            return (
                json.loads(payload)
                if payload and "json" in response.getheader("Content-Type", "")
                else payload
            )
        finally:
            conn.close()

    def delegate(self, project_id, brief, command_id, agent):
        return self.request(
            "/api/v1/orchestrators/delegate",
            {
                "projectId": project_id,
                "brief": brief,
                "agent": agent,
                "mode": "chat",
                "approvalMode": "default",
                "clientRequestId": command_id,
            },
        )

    def conversation(self, session_id):
        return self.request(self.session_path(session_id) + "/conversation")

    def message(self, session_id, text, command_id):
        return self.request(
            self.session_path(session_id) + "/conversation/messages",
            {"text": text, "clientMessageId": command_id},
        )

    def interrupt(self, session_id, turn_id):
        if not turn_id:
            raise ValueError("Stop memerlukan turn tujuan.")
        return self.request(
            self.session_path(session_id) + "/conversation/interrupt", {"turnId": turn_id}
        )

    def resolve(self, session_id, request_id, decision_id):
        return self.request(
            self.session_path(session_id)
            + "/conversation/approvals/"
            + quote(str(request_id), safe="")
            + "/resolve",
            {"decisionId": decision_id},
        )

    def workspace(self, session_id):
        deadline = time.monotonic() + 2
        while True:
            try:
                return self._workspace(session_id)
            except WorkspaceRefreshing:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.1)

    def _workspace(self, session_id):
        base = self.session_path(session_id) + "/workspace"
        manifest = self.request(base + "/manifest")
        if manifest["degraded"] or manifest["truncated"]:
            raise ValueError("Manifest belum siap untuk review.")
        if manifest["stale"] or manifest["refreshing"]:
            raise WorkspaceRefreshing("Manifest sedang diperbarui. Coba lagi setelah sinkronisasi.")
        paths = [file["path"] for file in manifest["files"]]
        if not paths:
            return manifest["workspaceVersion"], []
        if len(paths) > 100:
            raise ValueError("Patch melebihi batas satu permintaan review.")
        result = self.request(
            base + "/diffs",
            {
                "scope": "combined",
                "paths": paths,
                "contextLines": 3,
                "ignoreWhitespace": False,
                "workspaceVersion": manifest["workspaceVersion"],
            },
        )
        if result["workspaceVersion"] != manifest["workspaceVersion"] or any(
            g["errors"] or g["deferred"] or g["truncated"] for g in result["groups"]
        ):
            raise ValueError("Diff berubah atau tidak lengkap.")
        return result["workspaceVersion"], [g["patch"] for g in result["groups"]]

    @staticmethod
    def session_path(sid):
        return "/api/v1/sessions/" + quote(sid, safe="")

    def events(self, after, stop):
        """Yield committed SSE IDs. AO snapshots remain authoritative for turn state."""
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=25)
        try:
            headers = {"Accept": "text/event-stream"}
            if after is not None:
                headers["Last-Event-ID"] = str(after)
            conn.request("GET", "/api/v1/events", headers=headers)
            # http.client drops conn.sock once a close-delimited response starts.
            self.event_socket = conn.sock
            response = conn.getresponse()
            if response.status in (400, 409, 410, 416):
                yield "reset", 0
                return
            if response.status != 200 or not response.getheader("Content-Type", "").startswith(
                "text/event-stream"
            ):
                raise AOError(response.status, "SSE tidak tersedia")
            start = int(response.getheader("X-Ao-Event-After", str(after or 0)))
            yield "ready", start
            event_id = None
            kind = ""
            while not stop.is_set():
                raw = response.readline(1024 * 1024)
                if not raw:
                    raise ConnectionError("SSE terputus")
                line = raw.rstrip(b"\r\n")
                if line.startswith(b"id:"):
                    event_id = int(line[3:].strip())
                elif line.startswith(b"event:"):
                    kind = line[6:].strip().decode()
                elif not line:
                    if kind in {"reset", "resync", "replay_reset"}:
                        yield "reset", 0
                        return
                    if event_id is not None:
                        yield "event", event_id
                    event_id, kind = None, ""
        finally:
            self.event_socket = None
            conn.close()

    def stop_events(self):
        sock = self.event_socket
        if sock:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
