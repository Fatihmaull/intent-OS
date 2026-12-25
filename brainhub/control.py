"""Transactional two-target controller and deterministic agent-team fixture."""

import json
import sqlite3
import threading
import time
import uuid
from http.client import HTTPException

from .ao import AOError
from .signal import decode, fixture
from .stream import Stream, calibrate
from .sync import NETWORK_ERRORS, recover, refresh


class Conflict(ValueError):
    pass


BRIEF = "Cegah pencatatan transaksi ganda saat ID permintaan yang sama dikirim dua kali. Buktikan dengan tes regresi."
REVISION = "Tambahkan kasus ID berbeda dengan jumlah sama, lalu laporkan hasil tes."
PATCHES = [
    "diff --git a/ledger.py b/ledger.py\n@@ append(transaction) @@\n+ if transaction.id in seen_ids:\n+     return\n+ seen_ids.add(transaction.id)\n  entries.append(transaction)",
    "diff --git a/test_ledger.py b/test_ledger.py\n@@ test_distinct_ids @@\n+ ledger.append(Transaction('a', 20))\n+ ledger.append(Transaction('b', 20))\n+ assert len(ledger.entries) == 2",
]


def new_session(role, title, status, **extra):
    return dict(
        id=uuid.uuid4().hex,
        role=role,
        title=title,
        status=status,
        turn=uuid.uuid4().hex,
        revision=0,
        **extra,
    )


def initial():
    planner = new_session("planner", "Planner", "siap")
    return {
        "sessions": [planner],
        "selected": planner["id"],
        "cursor": 0,
        "pending": None,
        "armed": True,
        "version": 1,
        "note": "Pilih untuk melihat brief sebelum delegasi.",
        "patch": False,
        "history": [],
        "scores": {},
    }


def selected(state):
    return next(s for s in state["sessions"] if s["id"] == state["selected"])


def reviewed(state, session):
    return any(
        s["role"] == "reviewer"
        and s["status"] == "selesai"
        and s["source"] == session["id"]
        and s["source_revision"] == session["revision"]
        for s in state["sessions"]
    )


def options(state):
    session = selected(state)
    if state.get("unresolved") or state.get("offline"):
        return []
    if state["pending"]:
        return [("back", "Kembali"), ("confirm", "Konfirmasi")]
    if state["patch"]:
        return [("back", "Kembali ke sesi")]
    if state.get("picker"):
        return [(s["id"], s["title"]) for s in state["sessions"]] + [("back", "Kembali")]
    if session["role"] == "planner":
        actions = [("delegate", "Delegasikan brief")]
        if state.get("codex"):
            actions.append(("codex", "Delegasikan ke Codex · akun aktif"))
    elif session["role"] == "codex":
        actions = []
        if session["status"] == "berjalan":
            actions.append(("stop", "Stop turn ini"))
        if session.get("ao_diff"):
            actions.append(("diff", "Baca diff Codex"))
    elif session["status"] == "berjalan":
        actions = [("stop", "Stop turn ini"), ("advance", "Terima hasil simulasi")]
        actions.append(("ask", "Simulasikan permintaan izin"))
    elif session["status"] == "menunggu izin":
        actions = [("allow", "Izinkan sekali"), ("deny", "Tolak izin"), ("stop", "Stop turn ini")]
    elif session["role"] == "builder" and session["revision"]:
        actions = [("diff", "Baca diff"), ("review", "Kirim ke reviewer")]
        if session["revision"] < len(PATCHES):
            actions.append(("revise", "Minta revisi"))
        if (
            session["revision"] == len(PATCHES)
            and not session.get("accepted")
            and session.get("test_result") != "Tes gagal"
            and ("worker" not in session or session.get("test_result") == "Tes lulus")
            and reviewed(state, session)
        ):
            actions.append(("accept", "Terima hasil review"))
    else:
        actions = []
    return actions + [("sessions", "Pilih sesi")]


def history(state, message):
    state["history"] = (state["history"] + [message])[-40:]
    state["note"] = message


def apply_action(state, key, now):
    session = selected(state)
    if key == "back":
        state.update(picker=False, patch=False, pending=None)
    elif state.get("picker"):
        state.update(selected=key, picker=False)
    elif key == "sessions":
        state["picker"] = True
    elif key == "diff":
        state["patch"] = True
        state["note"] = "Diff terbuka. Beri netral sebelum kembali."
    elif key == "ask":
        session.update(status="menunggu izin", request=uuid.uuid4().hex)
        history(state, f"{session['title']} meminta izin membaca ledger.py.")
    elif key in ("codex", "delegate", "revise", "review", "allow", "deny", "accept"):
        detail = {
            "delegate": BRIEF,
            "codex": "Gunakan kuota akun Codex untuk menulis dan menguji ledger.py di repo uji. "
            + BRIEF,
            "revise": REVISION,
            "review": f"Periksa snapshot patch r{session['revision']} dari {session['title']}.",
            "allow": "Izinkan membaca ledger.py sekali.",
            "deny": "Tolak pembacaan ledger.py dan akhiri turn simulasi.",
            "accept": f"Catat persetujuan pengguna untuk patch r{session['revision']}.",
        }[key]
        state["pending"] = {
            "action": key,
            "detail": detail,
            "target": session["id"],
            "revision": session["revision"],
            "turn": session["turn"],
            "request": session.get("request"),
            "expires": now + 30,
        }
        state["cursor"] = 1
        return
    elif key == "confirm":
        pending = state["pending"]
        if (pending["target"], pending["turn"], pending["revision"], pending["request"]) != (
            session["id"],
            session["turn"],
            session["revision"],
            session.get("request"),
        ):
            raise Conflict("Tujuan pratinjau berubah.")
        action = pending["action"]
        state["pending"] = None
        if action in ("delegate", "codex", "review"):
            role = {"delegate": "builder", "codex": "codex", "review": "reviewer"}[action]
            number = 1 + sum(s["role"] == role for s in state["sessions"])
            worker = new_session(
                role,
                f"{role.capitalize()} {number}",
                "berjalan",
                source=session["id"],
                source_revision=session["revision"],
            )
            state["sessions"].append(worker)
            state["selected"] = worker["id"]
            history(state, f"{worker['title']} menerima tugas dari {session['title']}.")
        elif action == "revise":
            session.update(turn=uuid.uuid4().hex, status="berjalan")
            history(state, f"{session['title']} menerima permintaan revisi.")
        elif action in ("allow", "deny"):
            session.pop("request")
            session["status"] = "berjalan" if action == "allow" else "dihentikan"
            verb = "diizinkan" if action == "allow" else "ditolak"
            history(state, f"Pembacaan ledger.py oleh {session['title']} {verb}.")
        else:
            session["accepted"] = True
            history(state, f"Patch r{session['revision']} dari {session['title']} disetujui.")
    elif key == "stop":
        session.pop("request", None)
        session["status"] = "dihentikan"
        history(state, f"Turn {session['turn'][:6]} di {session['title']} dihentikan.")
    elif key == "advance":
        session["status"] = "selesai"
        if session["role"] == "builder":
            session["revision"] += 1
            history(
                state, f"{session['title']} menghasilkan patch simulasi r{session['revision']}."
            )
        else:
            session["finding"] = (
                "Tambahkan tes untuk dua ID berbeda dengan jumlah sama."
                if session["source_revision"] == 1
                else "Kedua kasus tercakup dalam fixture."
            )
            history(
                state,
                f"{session['title']} memeriksa r{session['source_revision']}. {session['finding']}",
            )
    state["cursor"] = 0


class Hub:
    def __init__(self, filename, clock=time.time, lab=None):
        self.lab = lab
        self.lock = threading.RLock()
        self.stream = Stream()
        self.clock = clock
        self.db = sqlite3.connect(filename, check_same_thread=False)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS hub (id INTEGER PRIMARY KEY, data TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS inputs (
                event_id TEXT PRIMARY KEY, signal TEXT, source TEXT, session TEXT,
                menu_version INTEGER, outcome TEXT, created REAL);
        """)
        with self.db:
            first = self.db.execute("SELECT 1 FROM hub WHERE id=1").fetchone()
            state = self.read() if first else initial()
            if first:
                self.disarm(state, "Hub dimulai ulang. Beri netral untuk melanjutkan.")
            self.stream.profile = state.get("calibration")
            state["codex"] = getattr(lab, "codex", False) is True
            self.save(state)

    def read(self):
        return json.loads(self.db.execute("SELECT data FROM hub WHERE id=1").fetchone()[0])

    def save(self, state):
        self.db.execute("INSERT OR REPLACE INTO hub VALUES(1,?)", (json.dumps(state),))

    @staticmethod
    def disarm(state, message):
        state.update(pending=None, armed=False, cursor=0, scores={}, note=message)
        state["version"] += 1

    def fresh(self):
        state = self.read()
        if state["pending"] and self.clock() >= state["pending"]["expires"]:
            self.disarm(state, "Pratinjau kedaluwarsa. Pilih ulang.")
            self.save(state)
        return state

    def view(self, state):
        session = selected(state)
        patch = ""
        if state["patch"]:
            patch = session.get("ao_diff") or "\n".join(PATCHES[: session["revision"]])
        public = {k: v for k, v in state.items() if k != "outbox"}
        return dict(
            public,
            menu=[{"id": k, "label": v} for k, v in options(state)],
            diff=patch,
            brief=BRIEF,
            ao_lab=self.lab is not None,
        )

    def snapshot(self):
        with self.lock, self.db:
            return self.view(self.fresh())

    def reconcile(self, state):
        command = state.get("unresolved")
        if command and state.get("outbox"):
            action, target = state["outbox"]
            if not recover(self.lab, state, action, target, command):
                return False
            target["version"] = state["version"]
            if "ao_cursor" in state:
                target["ao_cursor"] = state["ao_cursor"]
            state.clear()
            state.update(target)
            self.db.execute(
                "UPDATE inputs SET outcome=? WHERE event_id=?", ("recovered:" + action, command)
            )
            history(state, "Perintah ditemukan di AO tanpa pengiriman ulang.")
        if state.get("unresolved"):
            return False
        refresh(self.lab, state)
        return True

    def sync(self, cursor, reset=False):
        with self.lock, self.db:
            state = self.read()
            old = json.dumps(state["sessions"])
            recovered = state.get("unresolved")
            if self.reconcile(state):
                if (
                    old != json.dumps(state["sessions"])
                    or recovered
                    or state.get("offline")
                    or reset
                ):
                    self.stream = Stream()
                    self.stream.profile = state.get("calibration")
                    self.disarm(state, "Status AO diperbarui. Beri netral untuk melanjutkan.")
                    state["patch"] = False
                state["offline"] = False
                state["ao_cursor"] = cursor
                self.save(state)

    def disconnected(self):
        with self.lock, self.db:
            state = self.read()
            if not state.get("offline"):
                self.disarm(state, "Koneksi AO terputus. Menyambungkan ulang…")
                state["offline"] = True
                self.save(state)

    def reconnect(self):
        with self.lock, self.db:
            state = self.read()
            self.stream = Stream()
            self.stream.profile = state.get("calibration")
            self.disarm(state, "Kontrol tersambung. Beri netral untuk mengaktifkan pilihan.")
            if self.lab:
                try:
                    if self.reconcile(state):
                        state["offline"] = False
                except NETWORK_ERRORS:
                    state["offline"] = True
                    history(state, "Status sesi AO belum dapat diverifikasi.")
            self.save(state)
            return self.view(state)

    def calibrate(self):
        failure = None
        with self.lock, self.db:
            state = self.read()
            self.disarm(state, "Kalibrasi sintetis selesai. Beri netral untuk melanjutkan.")
            self.stream = Stream()
            self.stream.profile = state.get("calibration")
            try:
                state["calibration"] = self.stream.profile = calibrate()
            except ValueError as error:
                failure = error
                state["note"] = "Kalibrasi gagal. Profil sebelumnya dipertahankan. Beri netral sebelum memilih."
            self.save(state)
            result = self.view(state)
        if failure is not None:
            raise failure
        return result

    def tick(self, event):
        with self.lock, self.db:
            state = self.fresh()
            if (event["version"], event["session"]) != (state["version"], state["selected"]):
                self.stream = Stream()
                self.stream.profile = state.get("calibration")
                return self.view(state)
            label = self.stream.tick(event["signal"], time.monotonic())
            if label is None:
                result = self.view(state)
            else:
                result = self.consume(event, label, "stream", self.stream.window.scores)
            result["stream"] = self.stream.status()
            return result

    def input(self, event):
        event_id = str(uuid.UUID(event["id"]))
        label, source = event["signal"], event["source"]
        if source not in ("intent", "samples") or label not in (
            "next",
            "select",
            "neutral",
            "bad",
            "uncertain",
            "gap",
            "flat",
        ):
            raise ValueError("Input tidak dikenal.")
        if source == "samples" and label not in ("next", "select", "neutral", "gap", "flat"):
            raise ValueError("Fixture sampel tidak tersedia.")
        scores = {}
        if source == "samples":
            label, scores = decode(fixture(label, uuid.UUID(event_id).int))
        return self.consume(event, label, source, scores)

    def consume(self, event, label, source, scores):
        event_id = str(uuid.UUID(event["id"]))
        with self.lock, self.db:
            state = self.fresh()
            if state.get("unresolved") or state.get("offline"):
                return self.view(state)
            if self.db.execute("SELECT 1 FROM inputs WHERE event_id=?", (event_id,)).fetchone():
                return self.view(state)
            if (event["version"], event["session"]) != (state["version"], state["selected"]):
                raise Conflict("Menu berubah. Muat keadaan terbaru lalu pilih ulang.")
            if source != "stream":
                self.stream = Stream()
                self.stream.profile = state.get("calibration")
            state["scores"] = scores
            outcome = "hold"
            if label == "neutral":
                state.update(armed=True, note="Netral terdeteksi. Pilihan berikutnya siap.")
                outcome = "neutral"
            elif label not in ("select", "next"):
                self.disarm(state, "Input ditolak. Beri netral sebelum memilih lagi.")
                outcome = "abstain"
            elif state["armed"]:
                state["armed"] = False
                menu = options(state)
                if label == "next":
                    state["cursor"] = (state["cursor"] + 1) % len(menu)
                    outcome = "next"
                else:
                    outcome = menu[state["cursor"]][0]
                    action = state["pending"]["action"] if outcome == "confirm" else outcome
                    apply_action(state, outcome, self.clock())
                    if self.lab and outcome in ("confirm", "advance", "stop", "ask", "diff"):
                        return self.dispatch(
                            state, event_id, {**event, "source": source}, action, label
                        )
                if outcome not in ("confirm", "stop", "advance", "ask", "diff"):
                    state["note"] = "Pilihan diterima. Beri netral sebelum input berikutnya."
            else:
                state["note"] = "Pilihan ditahan. Beri netral dahulu."
            state["version"] += 1
            self.db.execute(
                "INSERT INTO inputs VALUES(?,?,?,?,?,?,?)",
                (
                    event_id,
                    label,
                    source,
                    event["session"],
                    event["version"],
                    outcome,
                    self.clock(),
                ),
            )
            self.save(state)
            return self.view(state)

    def dispatch(self, state, event_id, event, action, label):
        # Persist the command and freeze its original target before network I/O.
        before = self.read()
        self.db.execute(
            "INSERT INTO inputs VALUES(?,?,?,?,?,?,?)",
            (
                event_id,
                label,
                event["source"],
                event["session"],
                event["version"],
                "pending:" + action,
                self.clock(),
            ),
        )
        before["unresolved"] = event_id
        before["outbox"] = [action, json.loads(json.dumps(state))]
        self.save(before)
        self.db.commit()
        try:
            self.lab.run(action, before, state, event_id)
        except (AOError, HTTPException, OSError, KeyError, ValueError) as error:
            state = before
            self.disarm(state, "Hasil AO belum diketahui. Pengiriman dibekukan.")
            history(state, f"{action} · hasil belum diketahui ({type(error).__name__}).")
            if isinstance(error, ValueError):
                history(state, str(error)[:300])
            outcome = "unknown:" + action
        else:
            outcome = "verified:" + action
            state["version"] += 1
        self.db.execute("UPDATE inputs SET outcome=? WHERE event_id=?", (outcome, event_id))
        self.save(state)
        return self.view(state)
