"""Reconcile committed commands by their exact AO conversation identity."""

import threading
import uuid
from http.client import HTTPException

from .ao import AOError

NETWORK_ERRORS = (OSError, HTTPException, AOError, ValueError, KeyError)


def recover(lab, state, action, target, event_id):
    """Never re-send an ambiguous request. Match one and only one visible effect."""
    current = next(s for s in target["sessions"] if s["id"] == target["selected"])
    old = next(s for s in state["sessions"] if s["id"] == state["selected"])
    tasks = {"delegate": "build", "review": "review", "revise": "revise", "codex": "codex"}
    if action in tasks:
        marker = uuid.UUID(event_id).hex
        prefix = f"LAB_{tasks[action]}_{marker} "
        sessions = lab.ao.request("/api/v1/sessions")
        if sessions.get("nextCursor"):
            return False
        matches = []
        for worker in sessions["sessions"]:
            if worker.get("projectId") != lab.project or worker.get("mode") != "chat":
                continue
            if action == "revise" and worker["id"] != old["worker"]:
                continue
            snapshot = lab.ao.conversation(worker["id"])
            if snapshot.get("nextCursor"):
                return False
            for msg in snapshot["messages"]:
                if msg["role"] == "user" and msg.get("text", "").startswith(prefix):
                    matches.append((worker["id"], msg["turnId"]))
        if len(matches) != 1:
            return False
        current.update(worker=matches[0][0], ao_turn=matches[0][1], marker=marker)
        return True
    if action in ("diff", "accept"):
        lab.verify_patch(old)
        return True
    snapshot = lab.ao.conversation(old["worker"])
    turn = next((t for t in snapshot["turns"] if t["id"] == old["ao_turn"]), None)
    if not turn:
        return False
    if action == "stop":
        if turn["state"] == "completed":
            current.clear()
            current.update(old)
            refresh(lab, target)
            current["finding"] = "Turn selesai sebelum penghentian terverifikasi."
            return True
        return turn["state"] in ("cancelled", "interrupted")
    if action == "ask":
        pending = lab.approvals(old)
        if len(pending) != 1:
            return False
        current.update(request=pending[0]["requestId"], permission=pending[0]["summary"])
        return True
    if action == "advance" and turn["state"] == "completed":
        if current["role"] == "builder":
            lab.read_result(current)
        return True
    if action in ("allow", "deny"):
        resolved = any(
            x.get("requestId") == old["request"]
            and x.get("turnId") == old["ao_turn"]
            and x["status"] == "resolved"
            and x.get("detail", {}).get("decision") == ("allow" if action == "allow" else "reject")
            for x in snapshot.get("activities", [])
        )
        if resolved and turn["state"] == ("running" if action == "allow" else "completed"):
            current.pop("permission", None)
            if action == "deny":
                current["status"] = "izin ditolak"
            return True
    return False


def refresh(lab, state):
    for session in state["sessions"]:
        if "worker" not in session:
            continue
        snap = lab.ao.conversation(session["worker"])
        turn = next((t for t in snap["turns"] if t["id"] == session["ao_turn"]), None)
        if not turn:
            raise ValueError("Turn tidak ditemukan")
        status = turn["state"]
        if status in ("failed", "interrupted", "cancelled"):
            session["status"] = "gagal" if status == "failed" else "dihentikan"
            session.pop("request", None)
            session.pop("permission", None)
            if turn.get("errorMessage"):
                session["finding"] = turn["errorMessage"][:300]
        elif status == "completed" and session["status"] in ("berjalan", "menunggu izin"):
            session["status"] = "selesai"
            session.pop("request", None)
            if session["role"] == "codex":
                session["finding"] = "\n".join(
                    m.get("text", "")
                    for m in snap["messages"]
                    if m.get("turnId") == turn["id"] and m["role"] == "assistant"
                )[:4000]
                version, patches = lab.ao.workspace(session["worker"])
                if patches:
                    session.update(
                        ao_diff="\n".join(patches), workspace_version=version, revision=1
                    )
            elif session["role"] == "builder":
                session["revision"] += 1
                lab.read_result(session)
        elif status == "running":
            permits = [
                a
                for a in snap.get("activities", [])
                if a.get("turnId") == turn["id"]
                and a.get("activityKind") == "approval"
                and a["status"] == "pending"
            ]
            if permits:
                session.update(
                    status="menunggu izin",
                    request=permits[0]["requestId"],
                    permission=permits[0]["summary"],
                )
            elif session["status"] == "menunggu izin":
                session["status"] = "berjalan"
                session.pop("request", None)
                session.pop("permission", None)


class EventSync:
    def __init__(self, hub):
        self.hub = hub
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.follow, daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        self.hub.lab.ao.stop_events()
        self.thread.join()

    def follow(self):
        delay = 0.25
        tail = False
        while not self.stop.is_set():
            try:
                self.hub.lab.ensure_running()
                if self.stop.is_set():
                    return
                with self.hub.lock:
                    cursor = self.hub.read().get("ao_cursor", 0)
                for kind, seq in self.hub.lab.ao.events(None if tail else cursor, self.stop):
                    if self.stop.is_set():
                        return
                    if kind == "reset":
                        tail = True
                        self.hub.sync(0, reset=True)
                        break
                    if kind == "ready":
                        tail = False
                    if kind == "ready" or seq > cursor:
                        self.hub.sync(seq, reset=kind == "ready" and seq != cursor)
                        cursor = seq
                    delay = 0.25
            except NETWORK_ERRORS:
                if self.stop.is_set():
                    return
                self.hub.disconnected()
            self.stop.wait(delay)
            delay = min(5, delay * 2)
