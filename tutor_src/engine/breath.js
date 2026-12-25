/* Lightweight breath pacer for Tutor course pages. */
(function () {
  const cards = document.querySelectorAll("[data-breath-pacer]");
  if (!cards.length) return;

  cards.forEach((card) => setup(card));

  function setup(card) {
    const pattern = card.getAttribute("data-pattern") || "natural";
    const phasesAttr = card.getAttribute("data-phases") || "";
    const durationMin = Number(card.getAttribute("data-duration-min") || "0");
    const cyclesAttr = Number(card.getAttribute("data-cycles") || "0");
    const mode = card.getAttribute("data-mode") || "";
    const plan = buildPlan(pattern, phasesAttr, mode);
    const phaseEl = card.querySelector("[data-breath-phase]");
    const countEl = card.querySelector("[data-breath-count]");
    const timerEl = card.querySelector("[data-breath-timer]");
    const ring = card.querySelector("[data-breath-ring]");
    const bar = card.querySelector("[data-breath-bar]");
    const startBtn = card.querySelector("[data-breath-start]");
    const pauseBtn = card.querySelector("[data-breath-pause]");
    const resetBtn = card.querySelector("[data-breath-reset]");
    let running = false;
    let startedAt = 0;
    let elapsedBefore = 0;
    let raf = 0;
    let phaseIndex = 0;
    let phaseStarted = 0;
    let completedCycles = 0;

    function totalLimitMs() {
      if (durationMin > 0) return durationMin * 60 * 1000;
      if (cyclesAttr > 0 && plan.cycleMs > 0) return cyclesAttr * plan.cycleMs;
      return 0;
    }

    function nowElapsed() {
      return elapsedBefore + (running ? performance.now() - startedAt : 0);
    }

    function setVisual(phase, progress) {
      const inhale = /inhale|in\b|top/.test(phase.kind);
      const exhale = /exhale|out/.test(phase.kind);
      const hold = /hold|retention|empty/.test(phase.kind);
      let scale = 0.72;
      if (inhale) scale = 0.72 + 0.28 * progress;
      else if (exhale) scale = 1 - 0.28 * progress;
      else if (hold) scale = phase.kind.indexOf("out") >= 0 || phase.kind.indexOf("empty") >= 0 ? 0.72 : 1;
      if (ring) ring.style.transform = "scale(" + scale.toFixed(3) + ")";
      if (bar) bar.style.width = Math.round(progress * 100) + "%";
      card.dataset.phase = phase.kind;
    }

    function paint() {
      const elapsed = nowElapsed();
      if (timerEl) timerEl.textContent = formatTime(elapsed);
      if (!plan.phases.length) {
        if (phaseEl) phaseEl.textContent = mode === "observe" || pattern === "natural" ? "Observe" : "Breathe";
        if (countEl) countEl.textContent = "";
        return;
      }
      let remain = elapsed;
      const cycleMs = plan.cycleMs || 1;
      completedCycles = Math.floor(remain / cycleMs);
      remain = remain % cycleMs;
      let acc = 0;
      let current = plan.phases[0];
      let progress = 0;
      for (let i = 0; i < plan.phases.length; i += 1) {
        const phase = plan.phases[i];
        if (remain < acc + phase.ms) {
          current = phase;
          progress = phase.ms ? (remain - acc) / phase.ms : 1;
          phaseIndex = i;
          break;
        }
        acc += phase.ms;
        current = phase;
        progress = 1;
      }
      if (phaseEl) phaseEl.textContent = current.label;
      if (countEl) {
        const left = Math.max(0, Math.ceil((current.ms * (1 - progress)) / 1000));
        countEl.textContent = plan.timed ? String(left) : "";
      }
      setVisual(current, progress);
      const limit = totalLimitMs();
      if (limit && elapsed >= limit) {
        pause();
        if (phaseEl) phaseEl.textContent = "Complete";
      }
    }

    function tick() {
      paint();
      if (running) raf = requestAnimationFrame(tick);
    }

    function start() {
      if (running) return;
      running = true;
      startedAt = performance.now();
      card.classList.add("is-active");
      if (startBtn) startBtn.hidden = true;
      if (pauseBtn) pauseBtn.hidden = false;
      tick();
    }

    function pause() {
      if (!running) return;
      elapsedBefore = nowElapsed();
      running = false;
      cancelAnimationFrame(raf);
      card.classList.remove("is-active");
      if (startBtn) startBtn.hidden = false;
      if (pauseBtn) pauseBtn.hidden = true;
      paint();
    }

    function reset() {
      running = false;
      cancelAnimationFrame(raf);
      elapsedBefore = 0;
      phaseIndex = 0;
      completedCycles = 0;
      card.classList.remove("is-active");
      if (startBtn) startBtn.hidden = false;
      if (pauseBtn) pauseBtn.hidden = true;
      if (ring) ring.style.transform = "scale(0.72)";
      if (bar) bar.style.width = "0%";
      if (phaseEl) phaseEl.textContent = plan.idleLabel;
      if (countEl) countEl.textContent = "";
      if (timerEl) timerEl.textContent = "0:00";
      card.dataset.phase = "idle";
    }

    if (startBtn) startBtn.addEventListener("click", start);
    if (pauseBtn) pauseBtn.addEventListener("click", pause);
    if (resetBtn) resetBtn.addEventListener("click", reset);
    reset();
  }

  function buildPlan(pattern, phasesAttr, mode) {
    const names = phasesAttr
      ? phasesAttr.split(",").map((part) => part.trim()).filter(Boolean)
      : [];
    const numeric = parseNumericPattern(pattern);
    if (numeric.length) {
      const phases = numeric.map((seconds, index) => ({
        kind: names[index] || defaultKind(index, numeric.length),
        label: labelFor(names[index] || defaultKind(index, numeric.length)),
        ms: Math.max(1, seconds) * 1000,
      }));
      return {
        phases,
        cycleMs: phases.reduce((sum, phase) => sum + phase.ms, 0),
        timed: true,
        idleLabel: "Ready",
      };
    }
    if (/inhale-top-up-inhale-long-exhale/.test(pattern)) {
      const phases = [
        { kind: "inhale", label: "Inhale", ms: 3000 },
        { kind: "inhale_top_up", label: "Top-up inhale", ms: 1500 },
        { kind: "exhale_long", label: "Long exhale", ms: 6000 },
      ];
      return { phases, cycleMs: 10500, timed: mode !== "self-paced", idleLabel: "Ready" };
    }
    if (/connected/.test(pattern)) {
      const phases = [
        { kind: "inhale", label: "Inhale", ms: 4000 },
        { kind: "exhale", label: "Exhale", ms: 4000 },
      ];
      return { phases, cycleMs: 8000, timed: false, idleLabel: "Ready" };
    }
    if (mode === "observe" || pattern === "natural" || /natural/.test(pattern)) {
      return { phases: [], cycleMs: 0, timed: false, idleLabel: "Observe" };
    }
    const phases = [
      { kind: "inhale", label: "Inhale", ms: 4000 },
      { kind: "exhale", label: "Exhale", ms: 4000 },
    ];
    return { phases, cycleMs: 8000, timed: false, idleLabel: "Ready" };
  }

  function parseNumericPattern(pattern) {
    const first = String(pattern || "").split("/")[0].trim();
    if (!/^\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)+$/.test(first) && !/^\d+(?:\.\d+)?-\d+(?:\.\d+)?$/.test(first)) {
      const boxed = first.match(/^(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)$/);
      if (boxed) return boxed.slice(1).map(Number);
      return [];
    }
    return first.split("-").map(Number).filter((n) => !Number.isNaN(n));
  }

  function defaultKind(index, length) {
    if (length === 2) return index === 0 ? "inhale" : "exhale";
    if (length === 3) return ["inhale", "hold_in", "exhale"][index];
    return ["inhale", "hold_in", "exhale", "hold_out"][index] || "phase";
  }

  function labelFor(kind) {
    return String(kind || "phase")
      .replace(/_/g, " ")
      .replace(/\b\w/g, (ch) => ch.toUpperCase());
  }

  function formatTime(ms) {
    const total = Math.max(0, Math.floor(ms / 1000));
    const minutes = Math.floor(total / 60);
    const seconds = total % 60;
    return minutes + ":" + String(seconds).padStart(2, "0");
  }
})();
