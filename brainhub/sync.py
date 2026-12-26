"""Reconcile committed commands by their exact AO conversation identity."""

import queue
import threading
import uuid
from http.client import HTTPException

from .ao import AOError, ResultUnavailable

NETWORK_ERRORS = (OSError, HTTPException, AOError, ValueError, KeyError)
UNREAD = "hasil belum terbaca"


def collect(lab, session):
    """Read a finished builder's result. A failure stays with this session, not the hub."""
    previous = session["revision"]
    session["revision"] += 1
    try:
        # Every reconnect retries, so only the first read waits for AO to settle.
        lab.read_result(session, retry=session["status"] == UNREAD)
    except ResultUnavailable:
        session.update(
            revision=previous,
            status=UNREAD,
            finding="Pekerjaan selesai, tetapi hasilnya belum dapat dibaca dari AO. "
            "Pilih Sambung ulang untuk mencoba lagi.",
        )
    else:
        session["status"] = "selesai"
        session.pop("finding", None)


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
    ended = turn["state"] in ("completed", "failed", "cancelled", "interrupted")
    if action in ("stop", "advance") and ended and turn["state"] != "completed":
        # The turn is over, so there is nothing left to wait for; refresh reports how it ended.
        current.clear()
        current.update(old)
        return True
    if action == "stop":
        if turn["state"] == "completed":
            current.clear()
            current.update(old)
            refresh(lab, target)
            current["finding"] = "Turn selesai sebelum penghentian terverifikasi."
            return True
        return False
    if action == "ask":
        pending = lab.approvals(old)
        if len(pending) != 1:
            return False
        current.update(request=pending[0]["requestId"], permission=pending[0]["summary"])
        return True
    if action == "advance" and turn["state"] == "completed":
        if current["role"] == "builder":
            current["revision"] = old["revision"]
            collect(lab, current)
        return True
    if action in ("allow", "deny"):
        resolved = any(
            x.get("requestId") == old["request"]
            and x.get("turnId") == old["ao_turn"]
            and x["status"] == "resolved"
            and x.get("detail", {}).get("decision") == ("allow" if action == "allow" else "reject")
            for x in snapshot.get("activities", [])
        )
        # An allowed turn may have finished before the hub looked again.
        if resolved and (ended or action == "allow"):
            current.pop("permission", None)
            if action == "deny":
                current["status"] = "izin ditolak"
            return True
    return False


def refresh(lab, state, full=True):
    """Update sessions from AO. Events only need sessions whose turn can still change."""
    for session in state["sessions"]:
        if "worker" not in session:
            continue
        if not full and session["status"] not in ("berjalan", "menunggu izin"):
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
        elif status == "completed" and session["status"] in ("berjalan", "menunggu izin", UNREAD):
            session["status"] = "selesai"
            session.pop("request", None)
            if session["role"] == "codex":
                session["finding"] = "\n".join(
                    m.get("text", "")
                    for m in snap["messages"]
                    if m.get("turnId") == turn["id"] and m["role"] == "assistant"
                )[:4000]
                try:
                    version, patches = lab.ao.workspace(session["worker"])
                except (AOError, ValueError):
                    patches = None
                    session["finding"] += "\nDiff tidak dapat dibaca dari AO."
                if patches:
                    session.update(
                        ao_diff="\n".join(patches), workspace_version=version, revision=1
                    )
            elif session["role"] == "builder":
                collect(lab, session)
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


def coalesce(source, stop):
    """Merge events that queued while a snapshot was read; the newest cursor covers them."""
    items = queue.SimpleQueue()

    def pump():
        try:
            for item in source:
                items.put(item)
            items.put(None)
        except Exception as error:
            items.put(error)

    thread = threading.Thread(target=pump, daemon=True)
    thread.start()
    newest = None
    try:
        while True:
            if newest and items.empty():
                yield newest
                newest = None
            item = items.get()
            if isinstance(item, tuple) and item[0] == "event":
                newest = max(newest or item, item)
                continue
            if newest:
                yield newest
                newest = None
            if item is None:
                return
            if isinstance(item, Exception):
                raise item
            yield item
    finally:
        stop()
        thread.join()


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
                ao = self.hub.lab.ao
                events = ao.events(None if tail else cursor, self.stop)
                for kind, seq in coalesce(events, ao.stop_events):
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
