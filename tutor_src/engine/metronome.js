/* Compact Web Audio metronome. Lookahead scheduler, no setInterval drift. */
(function () {
  var LOOKAHEAD_MS = 25;
  var SCHEDULE_AHEAD = 0.12;
  var BPM_MIN = 30;
  var BPM_MAX = 240;
  var active = null;

  function clamp(value) {
    return Math.max(BPM_MIN, Math.min(BPM_MAX, value));
  }

  function Metronome(root) {
    this.root = root;
    this.bpm = clamp(parseInt(root.getAttribute("data-bpm"), 10) || 80);
    this.beats = parseInt(root.getAttribute("data-beats"), 10) || 4;
    this.subdivision = parseInt(root.getAttribute("data-subdivision"), 10) || 1;
    this.dotStep = parseInt(root.getAttribute("data-dot-step"), 10) || 1;
    this.playing = false;
    this.ctx = null;
    this.nextTime = 0;
    this.pulse = 0;
    this.timer = null;
    this.playBtn = root.querySelector(".metro-play");
    this.bpmEl = root.querySelector(".metro-bpm");
    this.dots = Array.prototype.slice.call(root.querySelectorAll(".metro-dot"));
    this.bind();
    this.render();
  }

  Metronome.prototype.bind = function () {
    var self = this;
    this.playBtn.addEventListener("click", function () {
      if (self.playing) self.stop();
      else self.start();
    });
    this.root.querySelector(".metro-minus").addEventListener("click", function () {
      self.setBpm(self.bpm - 1);
    });
    this.root.querySelector(".metro-plus").addEventListener("click", function () {
      self.setBpm(self.bpm + 1);
    });
    Array.prototype.forEach.call(this.root.querySelectorAll(".metro-sub"), function (btn) {
      btn.addEventListener("click", function () {
        self.setSubdivision(parseInt(btn.getAttribute("data-sub"), 10) || 1);
      });
    });
  };

  Metronome.prototype.setBpm = function (value) {
    this.bpm = clamp(value);
    this.render();
  };

  Metronome.prototype.setSubdivision = function (value) {
    this.subdivision = value === 2 || value === 3 ? value : 1;
    this.render();
  };

  Metronome.prototype.render = function () {
    this.bpmEl.textContent = String(this.bpm);
    this.playBtn.textContent = this.playing ? "Stop" : "Play";
    this.playBtn.setAttribute("aria-pressed", this.playing ? "true" : "false");
    this.playBtn.setAttribute("aria-label", this.playing ? "Stop metronome" : "Play metronome");
    Array.prototype.forEach.call(this.root.querySelectorAll(".metro-sub"), function (btn) {
      var on = parseInt(btn.getAttribute("data-sub"), 10) === this.subdivision;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    }, this);
  };

  Metronome.prototype.start = function () {
    if (active && active !== this) active.stop();
    active = this;
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return;
    this.ctx = this.ctx || new Ctx();
    if (this.ctx.state === "suspended") this.ctx.resume();
    this.playing = true;
    this.pulse = 0;
    this.nextTime = this.ctx.currentTime + 0.05;
    this.render();
    this.scheduler();
  };

  Metronome.prototype.stop = function () {
    this.playing = false;
    if (this.timer) {
      clearTimeout(this.timer);
      this.timer = null;
    }
    this.dots.forEach(function (dot) {
      dot.classList.remove("is-active");
    });
    if (active === this) active = null;
    this.render();
  };

  Metronome.prototype.secondsPerPulse = function () {
    return 60 / (this.bpm * this.subdivision);
  };

  Metronome.prototype.scheduler = function () {
    if (!this.playing || !this.ctx) return;
    while (this.nextTime < this.ctx.currentTime + SCHEDULE_AHEAD) {
      this.schedulePulse(this.pulse, this.nextTime);
      this.nextTime += this.secondsPerPulse();
      this.pulse += 1;
    }
    var self = this;
    this.timer = setTimeout(function () {
      self.scheduler();
    }, LOOKAHEAD_MS);
  };

  Metronome.prototype.schedulePulse = function (pulse, time) {
    var pulsesPerBar = this.beats * this.subdivision;
    var pos = pulse % pulsesPerBar;
    var isMain = pos % this.subdivision === 0;
    var beatIndex = Math.floor(pos / this.subdivision) % this.beats;
    var accent = isMain && beatIndex === 0;
    this.click(time, accent, isMain);
    var delay = Math.max(0, (time - this.ctx.currentTime) * 1000);
    var self = this;
    setTimeout(function () {
      if (!self.playing) return;
      self.dots.forEach(function (dot, index) {
        dot.classList.toggle("is-active", index === beatIndex);
      });
    }, delay);
  };

  Metronome.prototype.click = function (time, accent, isMain) {
    var osc = this.ctx.createOscillator();
    var gain = this.ctx.createGain();
    osc.frequency.value = accent ? 1240 : isMain ? 880 : 660;
    gain.gain.setValueAtTime(0.0001, time);
    gain.gain.exponentialRampToValueAtTime(accent ? 0.22 : isMain ? 0.12 : 0.06, time + 0.002);
    gain.gain.exponentialRampToValueAtTime(0.0001, time + 0.05);
    osc.connect(gain);
    gain.connect(this.ctx.destination);
    osc.start(time);
    osc.stop(time + 0.06);
  };

  function boot() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-metronome]"), function (node) {
      if (!node._metro) node._metro = new Metronome(node);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
