/* Vanilla Tutor widgets. Bind to data-widget roots; skip missing pieces. */
(function () {
  var LOOKAHEAD_MS = 25;
  var SCHEDULE_AHEAD = 0.12;
  var NOTE_SEMITONE = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
  var INTERVAL_SEMITONE = {
    unison: 0, P1: 0, m2: 1, M2: 2, m3: 3, M3: 4, P4: 5, A4: 6, d5: 6,
    P5: 7, m6: 8, M6: 9, m7: 10, M7: 11, P8: 12, octave: 12
  };
  var audioCtx = null;
  var activeTransport = null;

  function qs(root, sel) { return root.querySelector(sel); }
  function qsa(root, sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); }
  function attr(el, name, fallback) {
    if (!el) return fallback;
    var value = el.getAttribute(name);
    return value == null || value === "" ? fallback : value;
  }
  function parseJSON(text, fallback) {
    if (!text) return fallback;
    try { return JSON.parse(text); } catch (err) {
      if (typeof text === "string" && text.indexOf(" ") >= 0) return text.split(/\s+/).filter(Boolean);
      return fallback;
    }
  }
  function clamp(n, min, max) { return Math.max(min, Math.min(max, n)); }
  function truthy(value) { return /^(true|yes|1)$/i.test(String(value || "")); }
  function on(el, type, fn) { if (el) el.addEventListener(type, fn); }
  function setPressed(el, pressed) {
    if (el) el.setAttribute("aria-pressed", pressed ? "true" : "false");
  }
  function first(root, selectors) {
    for (var i = 0; i < selectors.length; i += 1) {
      var node = qs(root, selectors[i]);
      if (node) return node;
    }
    return null;
  }

  function ensureAudio() {
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    if (!audioCtx) audioCtx = new Ctx();
    if (audioCtx.state === "suspended") audioCtx.resume();
    return audioCtx;
  }

  function noteToFreq(id) {
    var match = String(id || "").trim().match(/^([A-Ga-g])([#b♯♭]?)(-?\d+)$/);
    if (!match) return 0;
    var letter = match[1].toUpperCase();
    var accidental = match[2];
    var octave = Number(match[3]);
    var semitone = NOTE_SEMITONE[letter];
    if (accidental === "#" || accidental === "♯") semitone += 1;
    if (accidental === "b" || accidental === "♭") semitone -= 1;
    var midi = (octave + 1) * 12 + semitone;
    return 440 * Math.pow(2, (midi - 69) / 12);
  }

  function playTone(freq, duration, type, gainValue) {
    var ctx = ensureAudio();
    if (!ctx || !freq) return;
    var now = ctx.currentTime;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.type = type || "sine";
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(gainValue || 0.12, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + duration + 0.02);
  }

  function playClick(time, freq, gainValue, dur) {
    var ctx = audioCtx;
    if (!ctx) return;
    var osc = ctx.createOscillator();
    var gain = ctx.createGain();
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.0001, time);
    gain.gain.exponentialRampToValueAtTime(gainValue, time + 0.002);
    gain.gain.exponentialRampToValueAtTime(0.0001, time + dur);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(time);
    osc.stop(time + dur + 0.01);
  }

  function playNoise(time, dur, gainValue, highpass) {
    var ctx = audioCtx;
    if (!ctx) return;
    var length = Math.max(1, Math.floor(ctx.sampleRate * dur));
    var buffer = ctx.createBuffer(1, length, ctx.sampleRate);
    var data = buffer.getChannelData(0);
    for (var i = 0; i < length; i += 1) data[i] = Math.random() * 2 - 1;
    var src = ctx.createBufferSource();
    var filter = ctx.createBiquadFilter();
    var gain = ctx.createGain();
    src.buffer = buffer;
    filter.type = highpass ? "highpass" : "lowpass";
    filter.frequency.value = highpass ? 1800 : 420;
    gain.gain.setValueAtTime(gainValue, time);
    gain.gain.exponentialRampToValueAtTime(0.0001, time + dur);
    src.connect(filter);
    filter.connect(gain);
    gain.connect(ctx.destination);
    src.start(time);
    src.stop(time + dur + 0.01);
  }

  function stopTransport(except) {
    if (activeTransport && activeTransport !== except && activeTransport.stop) activeTransport.stop();
  }

  function bindPlayToggle(root, api) {
    var playBtn = first(root, ["[data-play]", "[data-start]", "[data-widget-play]"]);
    var stopBtn = first(root, ["[data-stop]", "[data-widget-stop]"]);
    if (playBtn) {
      on(playBtn, "click", function () {
        if (api.playing) api.stop();
        else api.start();
      });
    }
    if (stopBtn) on(stopBtn, "click", function () { api.stop(); });
    api.playBtn = playBtn;
    api.stopBtn = stopBtn;
    if (playBtn && !playBtn.getAttribute("data-play-label")) {
      playBtn.setAttribute("data-play-label", playBtn.textContent || "Play");
    }
    api.renderPlay = function () {
      if (!playBtn) return;
      var playing = !!api.playing;
      if (!stopBtn) {
        playBtn.textContent = playing
          ? (playBtn.getAttribute("data-stop-label") || "Stop")
          : (playBtn.getAttribute("data-play-label") || "Play");
      }
      setPressed(playBtn, playing);
      playBtn.setAttribute("aria-label", playing ? "Stop" : "Play");
    };
  }

  function bindBpm(root, api, fallback) {
    api.bpm = clamp(parseInt(attr(root, "data-bpm", String(fallback || 80)), 10) || fallback || 80, 30, 240);
    var slider = qs(root, "[data-bpm-slider]");
    var readout = first(root, ["[data-bpm-value]", "[data-bpm-readout]"]);
    if (slider) {
      slider.min = slider.min || "30";
      slider.max = slider.max || "240";
      slider.value = String(api.bpm);
      on(slider, "input", function () {
        api.bpm = clamp(parseInt(slider.value, 10) || api.bpm, 30, 240);
        if (readout) readout.textContent = String(api.bpm);
      });
    }
    if (readout) readout.textContent = String(api.bpm);
  }

  /* ----- 1. Finger explorer ----- */
  function holeStateFromChar(ch, hole) {
    if (ch === "-") return "open";
    if (ch === "|") return "half";
    if (ch === String(hole) || (ch && ch !== " ")) return "closed";
    return "open";
  }

  function charFromState(state, hole) {
    if (state === "open") return "-";
    if (state === "half") return "|";
    return String(hole);
  }

  function patternStates(pattern) {
    var text = String(pattern || "");
    var states = [];
    for (var i = 1; i <= 9; i += 1) states.push(holeStateFromChar(text.charAt(i - 1), i));
    return states;
  }

  function statesPattern(states) {
    return states.map(function (state, index) { return charFromState(state, index + 1); }).join("");
  }

  function nextHoleState(state) {
    if (state === "closed") return "open";
    if (state === "open") return "half";
    return "closed";
  }

  function setupFingerExplorer(root) {
    var fingerings = parseJSON(attr(root, "data-fingerings", ""), {});
    var notes = parseJSON(attr(root, "data-notes", ""), []);
    var upper = parseJSON(attr(root, "data-upper", ""), []);
    if (!notes.length) notes = Object.keys(fingerings);
    var start = attr(root, "data-start", notes[0] || "");
    var register = attr(root, "data-register", "all");
    var audioOn = attr(root, "data-audio", "true") !== "false";
    var current = start;
    var states = patternStates(fingerings[current] || "");
    var exploring = false;
    var codeEl = first(root, ["[data-finger-code]", "[data-code]", "[data-pattern-code]"]);
    var resetBtn = first(root, ["[data-reset-chart]", "[data-finger-reset]", "[data-reset]"]);
    var previewBtn = first(root, ["[data-pitch-preview]", "[data-play-pitch]", "[data-preview]"]);
    var noteLabel = first(root, ["[data-note-label]", "[data-current-note]"]);

    function verifiedPattern(note) {
      return Object.prototype.hasOwnProperty.call(fingerings, note) ? String(fingerings[note]) : "";
    }

    function isUpper(note) { return upper.indexOf(note) >= 0; }

    function applyRegister(next) {
      register = next || "all";
      qsa(root, "[data-register-filter]").forEach(function (btn) {
        var value = attr(btn, "data-register-filter", "all");
        setPressed(btn, value === register);
      });
      qsa(root, "[data-note]").forEach(function (btn) {
        var note = attr(btn, "data-note", "");
        var show = register === "all" || (register === "upper" ? isUpper(note) : !isUpper(note));
        btn.hidden = !show;
      });
      root.setAttribute("data-register", register);
    }

    function paintHoles() {
      var code = exploring ? statesPattern(states) : (verifiedPattern(current) || statesPattern(states));
      if (!exploring) states = patternStates(code);
      if (codeEl) codeEl.textContent = code;
      if (noteLabel) noteLabel.textContent = current;
      qsa(root, "[data-hole]").forEach(function (holeEl) {
        var hole = parseInt(attr(holeEl, "data-hole", "0"), 10);
        if (hole < 1 || hole > 9) return;
        var state = states[hole - 1];
        holeEl.setAttribute("data-state", state);
        holeEl.classList.toggle("is-closed", state === "closed");
        holeEl.classList.toggle("is-open", state === "open");
        holeEl.classList.toggle("is-half", state === "half");
        setPressed(holeEl, state === "closed");
        holeEl.setAttribute("aria-label", "Hole " + hole + " " + state);
        var fill = holeEl.querySelector("circle, .hole-fill") || (holeEl.tagName && holeEl.tagName.toLowerCase() === "circle" ? holeEl : null);
        if (fill && fill.setAttribute) {
          fill.setAttribute("data-state", state);
          if (fill.tagName && fill.tagName.toLowerCase() === "circle") {
            fill.setAttribute("fill", state === "closed" ? "currentColor" : state === "half" ? "url(#half)" : "transparent");
          }
        }
      });
      qsa(root, "[data-note]").forEach(function (btn) {
        setPressed(btn, attr(btn, "data-note", "") === current);
      });
      root.setAttribute("data-current-note", current);
      root.classList.toggle("is-exploring", exploring);
    }

    function selectNote(note) {
      if (!note) return;
      current = note;
      exploring = false;
      states = patternStates(verifiedPattern(current));
      paintHoles();
    }

    qsa(root, "[data-note]").forEach(function (btn) {
      on(btn, "click", function () { selectNote(attr(btn, "data-note", "")); });
    });
    qsa(root, "[data-register-filter]").forEach(function (btn) {
      on(btn, "click", function () { applyRegister(attr(btn, "data-register-filter", "all")); });
    });
    qsa(root, "[data-hole]").forEach(function (holeEl) {
      on(holeEl, "click", function () {
        var hole = parseInt(attr(holeEl, "data-hole", "0"), 10);
        if (hole < 1 || hole > 9) return;
        exploring = true;
        states[hole - 1] = nextHoleState(states[hole - 1]);
        paintHoles();
      });
    });
    on(resetBtn, "click", function () {
      exploring = false;
      states = patternStates(verifiedPattern(current));
      paintHoles();
    });
    if (previewBtn) {
      if (!audioOn) previewBtn.hidden = true;
      on(previewBtn, "click", function () {
        if (!audioOn) return;
        playTone(noteToFreq(current), 0.7, "triangle", 0.14);
      });
    }
    applyRegister(register);
    selectNote(start || notes[0] || "");
  }

  /* ----- 2. Register visual ----- */
  function setupRegisterVisual(root) {
    var mode = attr(root, "data-register", "low") === "upper" ? "upper" : "low";
    var previewBtn = first(root, ["[data-register-preview]", "[data-preview]", "[data-pitch-preview]"]);

    function setMode(next) {
      mode = next === "upper" ? "upper" : "low";
      qsa(root, "[data-register-mode]").forEach(function (btn) {
        setPressed(btn, attr(btn, "data-register-mode", "") === mode);
      });
      qsa(root, "[data-register-panel]").forEach(function (panel) {
        var onPanel = attr(panel, "data-register-panel", "") === mode;
        panel.hidden = !onPanel;
        panel.classList.toggle("is-active", onPanel);
      });
      root.setAttribute("data-register", mode);
    }

    qsa(root, "[data-register-mode]").forEach(function (btn) {
      on(btn, "click", function () { setMode(attr(btn, "data-register-mode", "low")); });
    });
    on(previewBtn, "click", function () {
      playTone(mode === "upper" ? 587.33 : 392.0, 0.55, "triangle", 0.12);
    });
    setMode(mode);
  }

  /* ----- 3. Drone / interval trainer ----- */
  function setupDrone(root) {
    var rootNote = attr(root, "data-root", "G4");
    var osc = null;
    var gain = null;
    var playing = false;
    var api = { playing: false, stop: stopDrone, start: startDrone };

    function rootFreq() { return noteToFreq(rootNote) || 392.0; }

    function setRoot(note) {
      if (!note) return;
      rootNote = note;
      root.setAttribute("data-root", rootNote);
      qsa(root, "[data-drone-root]").forEach(function (el) {
        if (el.tagName && el.tagName.toLowerCase() === "select") el.value = rootNote;
        else setPressed(el, attr(el, "data-drone-root", attr(el, "data-note", "")) === rootNote);
      });
      if (playing && osc) osc.frequency.setTargetAtTime(rootFreq(), audioCtx.currentTime, 0.03);
    }

    function startDrone() {
      var ctx = ensureAudio();
      if (!ctx) return;
      stopTransport(api);
      stopDrone();
      osc = ctx.createOscillator();
      gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.value = rootFreq();
      gain.gain.setValueAtTime(0.0001, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.08, ctx.currentTime + 0.08);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      playing = true;
      api.playing = true;
      activeTransport = api;
      root.classList.add("is-playing");
      api.renderPlay();
    }

    function stopDrone() {
      if (gain && audioCtx) {
        try {
          gain.gain.cancelScheduledValues(audioCtx.currentTime);
          gain.gain.setTargetAtTime(0.0001, audioCtx.currentTime, 0.04);
        } catch (err) {}
      }
      if (osc) {
        try { osc.stop(audioCtx ? audioCtx.currentTime + 0.12 : 0); } catch (err) {}
      }
      osc = null;
      gain = null;
      playing = false;
      api.playing = false;
      if (activeTransport === api) activeTransport = null;
      root.classList.remove("is-playing");
      if (api.renderPlay) api.renderPlay();
    }

    function intervalFreq(value) {
      var raw = String(value || "").trim();
      if (!raw) return rootFreq();
      if (/^[A-Ga-g][#b♯♭]?-?\d+$/.test(raw)) return noteToFreq(raw);
      if (INTERVAL_SEMITONE.hasOwnProperty(raw)) return rootFreq() * Math.pow(2, INTERVAL_SEMITONE[raw] / 12);
      var semis = Number(raw);
      if (!Number.isNaN(semis)) return rootFreq() * Math.pow(2, semis / 12);
      return rootFreq();
    }

    bindPlayToggle(root, api);
    var droneStart = qs(root, "[data-drone-start]");
    var droneStop = qs(root, "[data-drone-stop]");
    on(droneStart, "click", startDrone);
    on(droneStop, "click", stopDrone);
    qsa(root, "[data-interval]").forEach(function (btn) {
      on(btn, "click", function () {
        playTone(intervalFreq(attr(btn, "data-interval", "")), 0.8, "triangle", 0.13);
        qsa(root, "[data-interval]").forEach(function (other) { setPressed(other, other === btn); });
      });
    });
    qsa(root, "[data-drone-root]").forEach(function (el) {
      if (el.tagName && el.tagName.toLowerCase() === "select") {
        if (!el.value) el.value = rootNote;
        on(el, "change", function () { setRoot(el.value); });
      } else {
        on(el, "click", function () { setRoot(attr(el, "data-drone-root", attr(el, "data-note", ""))); });
      }
    });
    setRoot(rootNote);
    api.renderPlay();
  }

  /* ----- 4. TUBS player ----- */
  function voiceKind(name) {
    var label = String(name || "").toLowerCase();
    if (/bell|gankogui|kenken|atoke/.test(label)) return "bell";
    if (/foot|feet|stomp/.test(label)) return "feet";
    if (/shaker|axatse|rattle/.test(label)) return "shaker";
    return "drum";
  }

  function playVoice(kind, time) {
    if (kind === "bell") playClick(time, 1320, 0.16, 0.07);
    else if (kind === "feet") {
      playClick(time, 90, 0.2, 0.09);
      playNoise(time, 0.06, 0.08, false);
    } else if (kind === "shaker") playNoise(time, 0.08, 0.12, true);
    else {
      playClick(time, 180, 0.18, 0.08);
      playNoise(time, 0.07, 0.1, false);
    }
  }

  function setupTubsPlayer(root) {
    var cells = qsa(root, "[data-voice][data-step]");
    var stepIds = [];
    cells.forEach(function (cell) {
      var step = attr(cell, "data-step", "");
      if (step !== "" && stepIds.indexOf(step) < 0) stepIds.push(step);
    });
    stepIds.sort(function (a, b) { return Number(a) - Number(b); });
    var pulses = parseInt(attr(root, "data-pulses", "0"), 10) || stepIds.length;
    var voices = [];
    cells.forEach(function (cell) {
      var voice = attr(cell, "data-voice", "");
      if (voice && voices.indexOf(voice) < 0) voices.push(voice);
    });
    var muted = {};
    var solo = {};
    var api = {
      playing: false,
      timer: null,
      pulse: 0,
      nextTime: 0,
      start: start,
      stop: stop
    };
    bindBpm(root, api, 80);
    bindPlayToggle(root, api);

    function anySolo() {
      return voices.some(function (voice) { return solo[voice]; });
    }

    function audible(voice) {
      if (muted[voice]) return false;
      if (anySolo()) return !!solo[voice];
      return true;
    }

    function cellAt(voice, step) {
      for (var i = 0; i < cells.length; i += 1) {
        if (attr(cells[i], "data-voice", "") === voice && String(attr(cells[i], "data-step", "")) === String(step)) return cells[i];
      }
      return null;
    }

    function paintPlayhead(step) {
      cells.forEach(function (cell) {
        cell.classList.toggle("is-playhead", String(attr(cell, "data-step", "")) === String(step));
      });
    }

    function stepForPulse(pulse) {
      if (stepIds.length) return stepIds[pulse % stepIds.length];
      return String(pulses ? pulse % pulses : 0);
    }

    function schedulePulse(pulse, time) {
      var step = stepForPulse(pulse);
      voices.forEach(function (voice) {
        var cell = cellAt(voice, step);
        if (cell && /^(1|true|yes)$/i.test(attr(cell, "data-hit", "")) && audible(voice)) playVoice(voiceKind(voice), time);
      });
      var delay = Math.max(0, (time - audioCtx.currentTime) * 1000);
      setTimeout(function () {
        if (!api.playing) return;
        paintPlayhead(step);
      }, delay);
    }

    function scheduler() {
      if (!api.playing || !audioCtx) return;
      while (api.nextTime < audioCtx.currentTime + SCHEDULE_AHEAD) {
        schedulePulse(api.pulse, api.nextTime);
        api.nextTime += 60 / api.bpm;
        api.pulse += 1;
      }
      api.timer = setTimeout(scheduler, LOOKAHEAD_MS);
    }

    function start() {
      if (!ensureAudio()) return;
      stopTransport(api);
      api.playing = true;
      api.pulse = 0;
      api.nextTime = audioCtx.currentTime + 0.05;
      activeTransport = api;
      root.classList.add("is-playing");
      api.renderPlay();
      scheduler();
    }

    function stop() {
      api.playing = false;
      if (api.timer) {
        clearTimeout(api.timer);
        api.timer = null;
      }
      paintPlayhead(-1);
      if (activeTransport === api) activeTransport = null;
      root.classList.remove("is-playing");
      api.renderPlay();
    }

    cells.forEach(function (cell) {
      on(cell, "click", function () {
        var hit = /^(1|true|yes)$/i.test(attr(cell, "data-hit", ""));
        cell.setAttribute("data-hit", hit ? "0" : "1");
        cell.classList.toggle("is-hit", !hit);
        setPressed(cell, !hit);
      });
      cell.classList.toggle("is-hit", /^(1|true|yes)$/i.test(attr(cell, "data-hit", "")));
    });
    qsa(root, "[data-mute][data-voice]").forEach(function (btn) {
      on(btn, "click", function () {
        var voice = attr(btn, "data-voice", "");
        muted[voice] = !muted[voice];
        setPressed(btn, muted[voice]);
        btn.classList.toggle("is-muted", muted[voice]);
      });
    });
    qsa(root, "[data-solo][data-voice]").forEach(function (btn) {
      on(btn, "click", function () {
        var voice = attr(btn, "data-voice", "");
        solo[voice] = !solo[voice];
        setPressed(btn, solo[voice]);
        btn.classList.toggle("is-solo", solo[voice]);
      });
    });
    api.renderPlay();
  }

  /* ----- 5. Pulse clock ----- */
  function parsePattern(pattern, pulses) {
    var raw = String(pattern || "").trim();
    var tokens = raw.indexOf(" ") >= 0 ? raw.split(/\s+/) : raw.split("");
    var hits = [];
    for (var i = 0; i < pulses; i += 1) {
      var token = tokens[i] || ".";
      hits.push(/^[XxOo1*]$/.test(token) || token.toLowerCase() === "hit");
    }
    return hits;
  }

  function setupPulseClock(root) {
    var pulses = parseInt(attr(root, "data-pulses", "12"), 10) === 16 ? 16 : 12;
    var hits = parsePattern(attr(root, "data-pattern", ""), pulses);
    var nodes = qsa(root, "[data-pulse], [data-step]");
    var api = { playing: false, timer: null, pulse: 0, nextTime: 0, start: start, stop: stop };
    bindBpm(root, api, 80);
    bindPlayToggle(root, api);

    function paint(step) {
      nodes.forEach(function (node, index) {
        var i = attr(node, "data-pulse", attr(node, "data-step", String(index)));
        var n = parseInt(i, 10) || 0;
        node.classList.toggle("is-hit", !!hits[n]);
        node.classList.toggle("is-playhead", n === step);
        node.classList.toggle("is-active", n === step);
      });
      root.setAttribute("data-current-step", String(step < 0 ? "" : step));
    }

    function scheduler() {
      if (!api.playing || !audioCtx) return;
      while (api.nextTime < audioCtx.currentTime + SCHEDULE_AHEAD) {
        var step = api.pulse % pulses;
        playClick(api.nextTime, hits[step] ? 980 : 620, hits[step] ? 0.16 : 0.07, 0.05);
        var delay = Math.max(0, (api.nextTime - audioCtx.currentTime) * 1000);
        (function (captured) {
          setTimeout(function () {
            if (api.playing) paint(captured);
          }, delay);
        })(step);
        api.nextTime += 60 / api.bpm;
        api.pulse += 1;
      }
      api.timer = setTimeout(scheduler, LOOKAHEAD_MS);
    }

    function start() {
      if (!ensureAudio()) return;
      stopTransport(api);
      api.playing = true;
      api.pulse = 0;
      api.nextTime = audioCtx.currentTime + 0.05;
      activeTransport = api;
      root.classList.add("is-playing");
      api.renderPlay();
      scheduler();
    }

    function stop() {
      api.playing = false;
      if (api.timer) clearTimeout(api.timer);
      api.timer = null;
      paint(-1);
      if (activeTransport === api) activeTransport = null;
      root.classList.remove("is-playing");
      api.renderPlay();
    }

    paint(-1);
    api.renderPlay();
  }

  /* ----- 6. Cross-rhythm ----- */
  function setupCrossRhythm(root) {
    var ratio = String(attr(root, "data-ratio", "3:2")).split(":");
    var left = Math.max(1, parseInt(ratio[0], 10) || 3);
    var right = Math.max(1, parseInt(ratio[1], 10) || 2);
    var lanes = [
      { count: left, freq: 880, nodes: qsa(root, '[data-lane="a"] [data-pulse], [data-lane="a"] [data-step], [data-cross-lane="a"] [data-pulse]') },
      { count: right, freq: 587, nodes: qsa(root, '[data-lane="b"] [data-pulse], [data-lane="b"] [data-step], [data-cross-lane="b"] [data-pulse]') }
    ];
    if (!lanes[0].nodes.length) lanes[0].nodes = qsa(root, "[data-lane-a] [data-pulse], [data-pulse-a]");
    if (!lanes[1].nodes.length) lanes[1].nodes = qsa(root, "[data-lane-b] [data-pulse], [data-pulse-b]");
    var api = { playing: false, timer: null, nextTime: 0, cycleStart: 0, start: start, stop: stop };
    bindBpm(root, api, 72);
    bindPlayToggle(root, api);

    function cycleSec() { return (60 / api.bpm) * left; }

    function paint(elapsed) {
      var cycle = cycleSec() || 1;
      var pos = ((elapsed % cycle) + cycle) % cycle;
      lanes.forEach(function (lane) {
        var idx = Math.floor((pos / cycle) * lane.count) % lane.count;
        lane.nodes.forEach(function (node, index) {
          var n = parseInt(attr(node, "data-pulse", attr(node, "data-step", String(index))), 10) || 0;
          node.classList.toggle("is-playhead", n === idx);
          node.classList.toggle("is-active", n === idx);
        });
      });
      var align = Math.abs((pos / cycle) * left - Math.round((pos / cycle) * left)) < 0.04 &&
        Math.abs((pos / cycle) * right - Math.round((pos / cycle) * right)) < 0.04;
      root.classList.toggle("is-aligned", align);
    }

    function scheduler() {
      if (!api.playing || !audioCtx) return;
      var cycle = cycleSec();
      var grid = cycle / (left * right);
      while (api.nextTime < audioCtx.currentTime + SCHEDULE_AHEAD) {
        var t = api.nextTime - api.cycleStart;
        var pos = ((t % cycle) + cycle) % cycle;
        var slot = Math.round(pos / grid) % (left * right);
        if (slot % right === 0) playClick(api.nextTime, lanes[0].freq, 0.14, 0.05);
        if (slot % left === 0) playClick(api.nextTime, lanes[1].freq, 0.12, 0.05);
        var delay = Math.max(0, (api.nextTime - audioCtx.currentTime) * 1000);
        (function (captured) {
          setTimeout(function () {
            if (api.playing) paint(captured);
          }, delay);
        })(t);
        api.nextTime += grid;
      }
      api.timer = setTimeout(scheduler, LOOKAHEAD_MS);
    }

    function start() {
      if (!ensureAudio()) return;
      stopTransport(api);
      api.playing = true;
      api.cycleStart = audioCtx.currentTime + 0.05;
      api.nextTime = api.cycleStart;
      activeTransport = api;
      root.classList.add("is-playing");
      api.renderPlay();
      scheduler();
    }

    function stop() {
      api.playing = false;
      if (api.timer) clearTimeout(api.timer);
      api.timer = null;
      lanes.forEach(function (lane) {
        lane.nodes.forEach(function (node) {
          node.classList.remove("is-playhead");
          node.classList.remove("is-active");
        });
      });
      root.classList.remove("is-playing", "is-aligned");
      if (activeTransport === api) activeTransport = null;
      api.renderPlay();
    }

    api.renderPlay();
  }

  /* ----- 7. Breath compare ----- */
  function parseBreathPlan(pattern, bpm, breathsMin, exhaleRatio) {
    var numeric = String(pattern || "").split("/")[0].trim();
    var parts = /^\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)+$/.test(numeric) ? numeric.split("-").map(Number) : [];
    var cycleSec;
    if (parts.length) cycleSec = parts.reduce(function (sum, n) { return sum + n; }, 0);
    else if (breathsMin > 0) cycleSec = 60 / breathsMin;
    else if (bpm > 0) cycleSec = 60 / bpm;
    else cycleSec = 10;
    var inhale = parts[0] || cycleSec / (1 + (exhaleRatio || 1));
    var exhale = parts.length > 1 ? parts[parts.length - 1] : cycleSec - inhale;
    return { cycleSec: cycleSec, inhale: inhale, exhale: exhale, bpm: breathsMin || bpm || 60 / cycleSec, exhaleRatio: exhaleRatio || (inhale ? exhale / inhale : 1) };
  }

  function setupBreathCompare(root) {
    var preview = first(root, ["[data-cadence-preview]", "[data-breath-preview]", "[data-compare-preview]"]);
    var bpmBar = first(root, ["[data-bpm-bar]", "[data-compare-bpm-bar]"]);
    var exhaleBar = first(root, ["[data-exhale-bar]", "[data-compare-exhale-bar]"]);
    var bpmRead = first(root, ["[data-compare-bpm]", "[data-bpm-value]"]);
    var exhaleRead = first(root, ["[data-compare-exhale]", "[data-exhale-value]"]);
    var raf = 0;
    var started = 0;
    var plan = null;

    function setBar(el, ratio) {
      if (!el) return;
      var pct = Math.round(clamp(ratio, 0, 1) * 100) + "%";
      if (el.tagName && (el.tagName.toLowerCase() === "meter" || el.tagName.toLowerCase() === "progress")) el.value = clamp(ratio, 0, 1);
      else el.style.width = pct;
    }

    function animate(now) {
      if (!plan) return;
      var t = ((now - started) / 1000) % plan.cycleSec;
      var inhalePhase = t < plan.inhale;
      var progress = inhalePhase ? t / plan.inhale : Math.min(1, (t - plan.inhale) / Math.max(0.001, plan.cycleSec - plan.inhale));
      var scale = inhalePhase ? 0.72 + 0.28 * progress : 1 - 0.28 * progress;
      if (preview) {
        preview.style.transform = "scale(" + scale.toFixed(3) + ")";
        preview.setAttribute("data-phase", inhalePhase ? "inhale" : "exhale");
      }
      raf = requestAnimationFrame(animate);
    }

    function selectPractice(btn) {
      qsa(root, "[data-practice]").forEach(function (other) { setPressed(other, other === btn); });
      var bpm = Number(attr(btn, "data-bpm", "0")) || 0;
      var breaths = Number(attr(btn, "data-breaths-min", attr(btn, "data-breaths", "0"))) || 0;
      var ratio = Number(attr(btn, "data-exhale-ratio", "1")) || 1;
      plan = parseBreathPlan(attr(btn, "data-pattern", ""), bpm, breaths, ratio);
      if (bpmRead) bpmRead.textContent = String(Math.round(plan.bpm * 10) / 10);
      if (exhaleRead) exhaleRead.textContent = String(Math.round(plan.exhaleRatio * 100) / 100);
      setBar(bpmBar, plan.bpm / 12);
      setBar(exhaleBar, plan.exhaleRatio / 3);
      root.setAttribute("data-practice-current", attr(btn, "data-practice", ""));
      cancelAnimationFrame(raf);
      started = performance.now();
      raf = requestAnimationFrame(animate);
    }

    qsa(root, "[data-practice]").forEach(function (btn) {
      on(btn, "click", function () { selectPractice(btn); });
    });
    var firstPractice = qs(root, "[data-practice]");
    if (firstPractice) selectPractice(firstPractice);
  }

  /* ----- 8. Posture ----- */
  function setupPosture(root) {
    var copyNodes = qsa(root, "[data-checkpoint-copy]");

    function showCopy(id, btn) {
      var text = attr(btn, "data-copy", "") || (btn && btn.getAttribute("title")) || "";
      copyNodes.forEach(function (node) {
        var key = attr(node, "data-checkpoint-copy", "");
        var match = !key || key === id;
        if (match) {
          if (text) node.textContent = text;
          node.hidden = false;
          node.classList.add("is-active");
        } else {
          node.hidden = true;
          node.classList.remove("is-active");
        }
      });
    }

    function activate(id, btn) {
      qsa(root, "[data-checkpoint]").forEach(function (node) {
        var onNode = attr(node, "data-checkpoint", "") === id;
        node.classList.toggle("is-active", onNode);
        setPressed(node, onNode);
      });
      showCopy(id, btn);
      root.setAttribute("data-checkpoint-current", id);
    }

    qsa(root, "[data-checkpoint]").forEach(function (btn) {
      on(btn, "click", function () { activate(attr(btn, "data-checkpoint", ""), btn); });
    });
  }

  /* ----- 9. Session builder ----- */
  function setupSessionBuilder(root) {
    var mode = "core";
    var totalEl = qs(root, "[data-session-total]");
    var planEl = qs(root, "[data-session-plan]");
    var startBtn = first(root, ["[data-session-start]", "[data-start]"]);
    var timerEl = first(root, ["[data-session-timer]", "[data-timer]"]);
    var timerId = 0;
    var startedAt = 0;

    function items() { return qsa(root, "[data-session-item]"); }

    function visible(item) {
      var tier = attr(item, "data-tier", "core");
      return mode === "deeper" || tier !== "deeper";
    }

    function selected() {
      return items().filter(function (item) {
        if (!visible(item)) return false;
        if (item.matches("input")) return item.checked;
        return item.getAttribute("aria-pressed") === "true" || item.classList.contains("is-selected") || item.checked;
      });
    }

    function render() {
      qsa(root, "[data-session-mode]").forEach(function (btn) {
        setPressed(btn, attr(btn, "data-session-mode", "") === mode);
      });
      items().forEach(function (item) {
        var row = item.closest("[data-session-row]") || item.parentNode;
        if (row && row !== root) row.hidden = !visible(item);
        item.disabled = !visible(item);
      });
      var chosen = selected();
      var minutes = chosen.reduce(function (sum, item) {
        return sum + (Number(attr(item, "data-minutes", "0")) || 0);
      }, 0);
      if (totalEl) totalEl.textContent = String(minutes);
      if (planEl) {
        planEl.innerHTML = "";
        chosen.forEach(function (item, index) {
          var li = document.createElement("li");
          li.setAttribute("data-session-plan-item", String(index));
          var label = item.getAttribute("data-label") || item.textContent || attr(item, "data-session-item", "Item");
          li.textContent = label.trim() + " · " + (attr(item, "data-minutes", "0") || "0") + " min";
          planEl.appendChild(li);
        });
      }
      root.setAttribute("data-session-mode-current", mode);
    }

    qsa(root, "[data-session-mode]").forEach(function (btn) {
      on(btn, "click", function () {
        mode = attr(btn, "data-session-mode", "core") === "deeper" ? "deeper" : "core";
        render();
      });
    });
    items().forEach(function (item) {
      on(item, "change", render);
      on(item, "click", function () {
        if (!item.matches("input")) {
          var onNow = item.getAttribute("aria-pressed") === "true";
          setPressed(item, !onNow);
          item.classList.toggle("is-selected", !onNow);
          render();
        }
      });
    });
    on(startBtn, "click", function () {
      var chosen = selected();
      items().forEach(function (item) { item.classList.remove("is-current"); });
      qsa(root, "[data-session-plan-item]").forEach(function (node) { node.classList.remove("is-current"); });
      if (chosen[0]) chosen[0].classList.add("is-current");
      var firstPlan = qs(root, "[data-session-plan-item]");
      if (firstPlan) firstPlan.classList.add("is-current");
      startedAt = Date.now();
      if (timerId) clearInterval(timerId);
      if (timerEl) {
        timerEl.textContent = "0:00";
        timerId = setInterval(function () {
          var sec = Math.floor((Date.now() - startedAt) / 1000);
          timerEl.textContent = Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2, "0");
        }, 250);
      }
    });
    render();
  }

  /* ----- 10. Safety guide ----- */
  function answerRisk(btn) {
    var risk = (attr(btn, "data-risk", "") || attr(btn, "data-outcome", "") || attr(btn, "data-flag", "")).toLowerCase();
    if (truthy(attr(btn, "data-red-flag", "")) || risk === "stop" || risk === "red") return "stop";
    if (risk === "gentle") return "gentle";
    if (risk === "solo-safe" || risk === "safe") return "solo-safe";
    var text = ((btn.textContent || "") + " " + attr(btn, "data-answer", "") + " " + attr(btn, "value", "")).toLowerCase();
    var affirmative = /^(yes|true|1|y)$/i.test(attr(btn, "data-answer", "")) || /^(yes|true)\b/.test(text);
    if (affirmative && /crisis|suicid/.test(text)) return "stop";
    if (affirmative && /faint/.test(text)) return "stop";
    return "";
  }

  function setupSafetyGuide(root) {
    var result = qs(root, "[data-safety-result]");
    var questions = qsa(root, "[data-safety-question], [data-question]");
    if (!questions.length) questions = [root];

    function selectedAnswers() {
      var chosen = [];
      questions.forEach(function (group) {
        qsa(group, "[data-answer]").forEach(function (btn) {
          if (btn.getAttribute("aria-pressed") === "true" || btn.classList.contains("is-selected")) chosen.push(btn);
        });
      });
      return chosen;
    }

    function affirmative(btn) {
      var value = (attr(btn, "data-answer", "") + " " + (btn.textContent || "")).toLowerCase();
      if (attr(btn, "data-risk", "") === "stop" || truthy(attr(btn, "data-red-flag", ""))) return true;
      return /^(yes|true|1|y)\b/.test(value.trim()) || /\byes\b/.test(value);
    }

    function combinedFlags(answers) {
      var text = answers.filter(affirmative).map(function (btn) {
        var group = btn.closest("[data-safety-question], [data-question]") || root;
        var prompt = attr(group, "data-safety-question", "") + " " + attr(group, "data-question", "");
        var heading = group.querySelector("p, legend, h3, h4");
        return (prompt + " " + ((heading && heading.textContent) || "") + " " + (btn.textContent || "") + " " + attr(btn, "data-answer", "") + " " + attr(btn, "data-flag", "")).toLowerCase();
      }).join(" ");
      var pregnancy = /pregnan/.test(text);
      var intense = /intense|strong|hypervent|holotropic|wim hof|kapalabhati|bhastrika/.test(text);
      var water = /water|bath|pool|shower|drown/.test(text);
      var retention = /retention|hold|kumbhaka/.test(text);
      var unsupervised = /unsupervised|alone/.test(text);
      var hyper = /hypervent|intense breath|holotropic|intense/.test(text);
      if (/crisis|suicid/.test(text)) return "stop";
      if (/faint/.test(text)) return "stop";
      if (pregnancy && intense) return "stop";
      if (water && retention) return "stop";
      if (unsupervised && hyper) return "stop";
      if (answers.some(function (btn) { return attr(btn, "data-risk", "") === "gentle" || attr(btn, "data-outcome", "") === "gentle"; })) return "gentle";
      return "";
    }

    function render() {
      var answers = selectedAnswers();
      var outcome = "solo-safe";
      answers.forEach(function (btn) {
        var risk = answerRisk(btn);
        if (risk === "stop") outcome = "stop";
        else if (risk === "gentle" && outcome !== "stop") outcome = "gentle";
      });
      var combined = combinedFlags(answers);
      if (combined === "stop") outcome = "stop";
      else if (combined === "gentle" && outcome !== "stop") outcome = "gentle";
      if (!answers.length) outcome = "";
      if (result) {
        result.setAttribute("data-outcome", outcome);
        result.hidden = false;
        var copy = qs(result, "[data-outcome-copy='" + outcome + "']");
        qsa(result, "[data-outcome-copy]").forEach(function (node) {
          node.hidden = attr(node, "data-outcome-copy", "") !== outcome;
        });
        if (!copy && outcome) {
          var fallback = {
            "solo-safe": "This checklist points toward a gentle solo practice. This is education, not a diagnosis.",
            gentle: "Keep the practice gentle, seated, and short. This is education, not a diagnosis.",
            stop: "Stop. Do not start this practice from this checklist. Seek appropriate support. This is education, not a diagnosis."
          };
          if (!qs(result, "[data-outcome-copy]")) result.textContent = fallback[outcome] || "";
        }
      }
      root.setAttribute("data-outcome", outcome);
    }

    questions.forEach(function (group) {
      qsa(group, "[data-answer]").forEach(function (btn) {
        on(btn, "click", function () {
          qsa(group, "[data-answer]").forEach(function (other) {
            setPressed(other, other === btn);
            other.classList.toggle("is-selected", other === btn);
          });
          render();
        });
      });
    });
    qsa(root, ".safety-copy, [data-safety-copy], [data-988]").forEach(function (node) {
      node.hidden = false;
    });
    render();
  }

  var SETUPS = {
    "finger-explorer": setupFingerExplorer,
    "register-visual": setupRegisterVisual,
    drone: setupDrone,
    "tubs-player": setupTubsPlayer,
    "pulse-clock": setupPulseClock,
    "cross-rhythm": setupCrossRhythm,
    "breath-compare": setupBreathCompare,
    posture: setupPosture,
    "session-builder": setupSessionBuilder,
    "safety-guide": setupSafetyGuide
  };

  function boot() {
    Object.keys(SETUPS).forEach(function (name) {
      qsa(document, '[data-widget="' + name + '"]').forEach(function (root) {
        if (root._tutorWidget) return;
        root._tutorWidget = true;
        try { SETUPS[name](root); } catch (err) { root._tutorWidget = false; }
      });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
