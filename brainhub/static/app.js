const el = (id) => document.getElementById(id);
const token = document.querySelector('meta[name="hub-token"]').content;
let state,
  busy = false,
  online = false,
  reconnectPending = false;

function row(text, active = false) {
  const item = document.createElement("li");
  item.textContent = text;
  if (active) {
    item.className = "active";
    item.setAttribute("aria-current", "true");
  }
  return item;
}

function draw(s) {
  state = s;
  const session = s.sessions.find((item) => item.id === s.selected);
  el("sync").textContent = s.ao_lab
    ? s.offline
      ? "Menyambungkan ulang…"
      : "SSE · " + (s.ao_cursor ?? "menunggu event")
    : "Simulasi lokal";
  el("mode").textContent = s.codex
    ? "AGENT ORCHESTRATOR · CODEX TERSEDIA"
    : s.ao_lab
      ? "AGENT ORCHESTRATOR · ACP TIRUAN"
      : "SIMULATOR · TIM LOKAL";
  el("title").textContent = session.title;
  el("status").textContent = session.accepted ? "disetujui" : session.status;
  const source = s.sessions.find((other) => other.id === session.source);
  const context = [];
  if (session.worker) context.push(session.worker);
  if (session.revision)
    context.push(
      "Patch r" + session.revision,
      session.test_result ||
        (session.role === "codex"
          ? "Laporan agent"
          : "Tes kode belum dijalankan"),
    );
  if (session.role === "reviewer") {
    context.push(source.title + " · r" + session.source_revision);
    if (source.revision !== session.source_revision)
      context.push("Review lama");
  }
  if (session.status === "menunggu izin") context.push("Izin baca ledger.py");
  el("revision").textContent = context.join("  /  ");
  el("brief").textContent =
    session.finding ||
    (session.role === "reviewer"
      ? "Tinjau patch r" + session.source_revision + " dari builder asal."
      : s.brief);
  el("count").textContent = String(s.sessions.length);
  el("sessions").replaceChildren(
    ...s.sessions.map((item) => {
      const li = row(item.title, item.id === s.selected);
      const sub = document.createElement("small");
      const source = s.sessions.find((other) => other.id === item.source);
      const stale =
        item.role === "reviewer" &&
        source &&
        source.revision !== item.source_revision;
      sub.textContent =
        item.status +
        (stale ? " · review lama" : "") +
        (item.accepted ? " · disetujui" : "");
      li.append(sub);
      return li;
    }),
  );
  el("menu-title").textContent = s.picker
    ? "Pilih sesi tujuan"
    : s.pending
      ? "Keputusan"
      : "Menu sesi";
  el("menu").replaceChildren(
    ...s.menu.map((m, i) =>
      row(
        s.codex && m.id === "delegate"
          ? "Delegasikan brief · simulasi"
          : m.label,
        i === s.cursor,
      ),
    ),
  );
  el("preview").hidden = !s.pending;
  el("detail").textContent = s.pending ? s.pending.detail : "";
  el("diff").hidden = !s.diff;
  el("diff").textContent = s.diff;
  el("note").textContent = s.note;
  if (s.unresolved === "reconnect") {
    el("note").textContent =
      "Status sesi belum terverifikasi. Coba Sambung ulang.";
    el("troubleshoot").open = true;
  } else if (s.inflight) {
    el("note").textContent = "Perintah dikirim, menunggu hasil AO…";
  } else if (s.unresolved) {
    el("note").textContent =
      "Hasil AO belum diketahui. Pengiriman dibekukan untuk mencegah tugas ganda. Pilih Sambung ulang untuk mencocokkan status di AO.";
  }
  document.querySelector(".targets").classList.toggle("release", !s.armed);
  el("history").replaceChildren(
    ...(s.history.length
      ? [...s.history].reverse()
      : ["Belum ada tindakan."]
    ).map((t) => row(t)),
  );
  document.querySelector(".decoder").hidden = el("source").value === "intent";
  for (const id of ["stream-controls", "experiment", "monitor", "profile"])
    el(id).hidden = !streaming();
  el("help").textContent = streaming()
    ? "Tahan A atau D sekitar 2,2 detik. Lepaskan sampai netral terdeteksi sebelum memilih lagi. Sinyal berasal dari simulator."
    : originalHelp;
  if (s.decoder) {
    el("decoder-title").textContent = s.decoder.label;
    el("decoder-meta").textContent = s.decoder.meta;
    const sampleOption = el("source").querySelector('option[value="samples"]');
    if (sampleOption)
      sampleOption.textContent =
        s.decoder.name === "universal-brain"
          ? "Sampel sintetis · UBM"
          : "Sampel sintetis · CCA";
  }
  const profile = s.calibration;
  el("metrics").textContent = profile
    ? profile.correct +
      "/" +
      profile.total +
      (profile.source === "personal"
        ? " percobaan benar pada uji silang per orang · ambang "
        : " jendela uji sintetis benar · ambang ") +
      profile.threshold.toFixed(2) +
      " · margin " +
      profile.margin.toFixed(2)
    : s.decoder?.name === "universal-brain"
      ? "Belum dikalibrasi. Jalankan Kalibrasi sintetis untuk melatih probe linear Universal Brain."
      : "30 jendela latih dan 24 jendela uji sintetis.";
  el("personal").hidden = s.decoder?.name !== "cca";
  if (s.stream) drawStream(s.stream);
  for (const label of ["next", "select"]) {
    el(label + "-score").textContent =
      (s.stream?.scores || s.scores)[label]?.toFixed(3) ?? "—";
    el(label + "-meter").value = (s.stream?.scores || s.scores)[label] ?? 0;
  }
}

async function request(path, body) {
  const opts = body
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Hub-Token": token },
        body: JSON.stringify(body),
      }
    : {};
  const response = await fetch(path, {
    ...opts,
    signal: AbortSignal.timeout(45000),
  });
  if (!response.ok) {
    const error = Error("HTTP " + response.status);
    error.status = response.status;
    throw error;
  }
  return response.json();
}

function controls() {
  document
    .querySelectorAll("[data-signal], #fault")
    .forEach(
      (b) =>
        (b.disabled =
          busy || !online || !!state?.unresolved || !!state?.offline || paused),
    );
  el("source").disabled = busy;
  el("calibrate").disabled = el("personal").disabled = busy || !online;
  if (state?.offline || (state?.unresolved && !state.inflight))
    el("troubleshoot").open = true;
  el("connection").textContent = online
    ? "● Terhubung lokal"
    : "○ Kontrol terputus";
}

async function update(path, payload) {
  if (busy) return;
  busy = true;
  if (payload && path === "/api/input")
    el("note").textContent = "Input diterima, menunggu hasil…";
  controls();
  try {
    const result = await request(path, payload);
    draw(result);
    online = true;
  } catch (error) {
    online = false;
    if (error.status === 409) {
      resetInput();
      reconnectPending = true;
    }
    el("note").textContent =
      "Kontrol terputus (" +
      error.message +
      "). Sambung ulang untuk membaca hasil terakhir.";
    el("troubleshoot").open = true;
  } finally {
    busy = false;
    controls();
    if (reconnectPending) {
      reconnectPending = false;
      reconnect();
    }
  }
}

function reconnect() {
  if (busy) {
    reconnectPending = true;
    return;
  }
  return update("/api/reconnect", {});
}
function input(signal) {
  if (busy || !online || !state) return;
  return update("/api/input", {
    id: crypto.randomUUID(),
    signal,
    source: el("source").value,
    version: state.version,
    session: state.selected,
  });
}
const originalHelp = el("help").textContent;
const streaming = () => el("source").value === "stream";
let focus = "neutral",
  polling = false,
  paused = false,
  generation = 0;
let frame = 0,
  frameFault = false,
  epoch = 0,
  previous = 0,
  totalFrames = 0,
  misses = 0;

function drawStream(stream) {
  const names = { select: "Pilih", next: "Berikutnya", neutral: "Netral" };
  el("window").value = stream.fill;
  el("focus").textContent = names[stream.focus] || "Menunggu";
  if (stream.recording)
    el("note").textContent =
      "Kalibrasi per orang " +
      stream.recording.trial +
      "/" +
      stream.recording.total +
      " · lihat " +
      names[stream.recording.cue] +
      ". Esc membatalkan.";
  el("packet").textContent = stream.samples + " sampel";
  el("health").textContent =
    stream.dropped +
    " gangguan · " +
    (stream.candidate ? "stabil" : "mengumpulkan sampel");
  const canvas = el("scope"),
    ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  for (let ch = 0; ch < 2; ch++) {
    ctx.strokeStyle = ch ? "#9fbbff" : "#9ae9bb";
    ctx.lineWidth = 2;
    ctx.beginPath();
    stream.trace.forEach((point, i) =>
      ctx.lineTo((i * canvas.width) / 125, 40 + ch * 80 - point[ch] * 15),
    );
    ctx.stroke();
  }
}

function stopStimulus() {
  if (frame) cancelAnimationFrame(frame);
  frame = 0;
  el("visual").hidden = true;
  el("stimulus").textContent = "Mulai stimulus";
}
function animate(now) {
  const dt = previous ? now - previous : 0;
  if (!previous) epoch = now;
  previous = now;
  const elapsed = now - epoch;
  if (dt > 35) {
    misses++;
    frameFault = true;
  }
  if (
    elapsed >= 15000 ||
    document.hidden ||
    paused ||
    !streaming() ||
    dt > 120
  ) {
    stopStimulus();
    el("timing").textContent =
      "Selesai · " + totalFrames + " frame · " + misses + " terlambat";
    return;
  }
  for (const [id, hz] of [
    ["left", 10],
    ["right", 12],
  ]) {
    const ctx = el(id).getContext("2d");
    ctx.clearRect(0, 0, 54, 54);
    ctx.fillStyle =
      "rgba(166,213,190," +
      (0.5 + 0.13 * Math.sin((2 * Math.PI * hz * elapsed) / 1000)) +
      ")";
    ctx.beginPath();
    ctx.arc(27, 27, 21, 0, 2 * Math.PI);
    ctx.fill();
  }
  totalFrames++;
  if (totalFrames % 10 === 0)
    el("timing").textContent =
      Math.round((1000 * (totalFrames - 1)) / elapsed) +
      " fps · " +
      misses +
      " terlambat · Esc berhenti";
  frame = requestAnimationFrame(animate);
}
el("stimulus").onclick = () => {
  if (frame) {
    stopStimulus();
    el("timing").textContent = "Stimulus mati";
    return;
  }
  if (paused || document.hidden || !streaming()) return;
  totalFrames = previous = misses = 0;
  el("visual").hidden = false;
  el("stimulus").textContent = "Hentikan stimulus";
  frame = requestAnimationFrame(animate);
};
function release() {
  focus = "neutral";
}
function resetInput() {
  generation++;
  release();
  stopStimulus();
  frameFault = false;
  el("timing").textContent = "Stimulus mati";
  el("window").value = 0;
}
function resume() {
  resetInput();
  paused = false;
  el("rest").textContent = "Jeda baca";
  reconnect();
}
el("rest").onclick = () => {
  if (paused) {
    resume();
    return;
  }
  resetInput();
  paused = true;
  el("rest").textContent = "Lanjutkan";
  reconnect();
};
el("calibrate").onclick = () => {
  resetInput();
  update("/api/calibrate", {});
};
el("personal").onclick = () => {
  resetInput();
  update("/api/calibrate", { personal: true });
};
for (const button of document.querySelectorAll("[data-signal]")) {
  button.addEventListener("pointerdown", (e) => {
    if (streaming() && !paused) {
      button.setPointerCapture(e.pointerId);
      focus = button.dataset.signal;
    }
  });
  button.addEventListener("lostpointercapture", release);
  button.onclick = () => {
    if (!streaming()) input(button.dataset.signal);
  };
}
el("fault").onclick = () => {
  if (streaming()) {
    frameFault = true;
    release();
    return;
  }
  input(el("source").value === "samples" ? "gap" : "bad");
};
el("reconnect").onclick = resume;
el("source").onchange = () => {
  el("source").blur();
  resume();
};
window.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    resetInput();
    reconnect();
    return;
  }
  if (
    e.repeat ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    e.target.matches("select,input,textarea")
  )
    return;
  const signal = { a: "next", s: "neutral", d: "select" }[e.key.toLowerCase()];
  if (!signal || paused) return;
  e.preventDefault();
  if (streaming()) focus = signal;
  else input(signal);
});
window.addEventListener("keyup", (e) => {
  if (["a", "d", "s"].includes(e.key.toLowerCase())) release();
});
window.addEventListener("blur", () => {
  resetInput();
  reconnect();
});
window.addEventListener("online", () => {
  resetInput();
  reconnect();
});
document.addEventListener("visibilitychange", () => {
  resetInput();
  reconnect();
});
el("experiment").addEventListener("toggle", () => {
  if (!el("experiment").open) stopStimulus();
});

async function poll() {
  if (document.hidden || !online || busy || polling || !state) return;
  const version = state.version,
    current = generation;
  const stream = streaming() && !paused && !state.offline && !state.unresolved;
  polling = true;
  try {
    const payload = stream
      ? {
          id: crypto.randomUUID(),
          version,
          session: state.selected,
          signal: frameFault ? "gap" : focus,
        }
      : undefined;
    if (stream) frameFault = false;
    const result = await request(
      stream ? "/api/stream" : "/api/state",
      payload,
    );
    if (current !== generation || busy || version !== state.version) return;
    if (
      stream ||
      result.version !== version ||
      result.inflight !== state.inflight ||
      result.ao_cursor !== state.ao_cursor
    ) {
      draw(result);
      controls();
    }
  } catch (error) {
    if (current === generation && !busy) {
      resetInput();
      online = false;
      controls();
      el("troubleshoot").open = true;
      el("note").textContent =
        "Koneksi terputus. Sambung ulang untuk memeriksa sesi.";
    }
  } finally {
    polling = false;
  }
}
setInterval(() => {
  if (streaming() && !paused) poll();
}, 100);
setInterval(() => {
  if (!streaming() || paused) poll();
}, 800);
reconnect();
