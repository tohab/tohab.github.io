// Plays a playlist (_includes/playlist.liquid) on the page, and marks the track
// that is playing. Without this the tracks are links to YouTube.
(function () {
  const YT = "https://www.youtube.com";

  document.querySelectorAll("[data-playlist]").forEach((root) => {
    const player = root.querySelector(".playlist__player");
    const tracks = Array.from(root.querySelectorAll("[data-track]"));
    let frame;

    const mark = (index) =>
      tracks.forEach((track, i) => {
        if (i === index) track.setAttribute("aria-current", "true");
        else track.removeAttribute("aria-current");
      });

    function play(index) {
      const params = new URLSearchParams({
        list: root.dataset.playlist,
        index: index + 1,
        autoplay: 1,
        playsinline: 1,
        enablejsapi: 1,
        origin: location.origin,
      });
      // A new frame each time: changing the src of the old one would add a step
      // to the browser's Back button.
      const next = document.createElement("iframe");
      next.src = `${YT}/embed/${tracks[index].dataset.track}?${params}`;
      next.title = root.dataset.title;
      next.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      next.allowFullscreen = true;
      // Ask the player to report what it is playing.
      next.addEventListener("load", () => next.contentWindow.postMessage(JSON.stringify({ event: "listening" }), YT));
      frame = next;
      player.replaceChildren(next);
      mark(index);

      const box = player.getBoundingClientRect();
      const top = document.getElementById("navbar")?.offsetHeight || 0;
      if (box.top < top || box.bottom > window.innerHeight) {
        const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        player.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" });
      }
    }

    root.addEventListener("click", (e) => {
      // Leave "open in a new tab" clicks alone.
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      const track = e.target.closest("[data-track]");
      if (!track && !e.target.closest("[data-play-first]")) return;
      e.preventDefault();
      play(track ? tracks.indexOf(track) : 0);
    });

    // Keep up when the player moves on to the next track by itself.
    window.addEventListener("message", (e) => {
      if (!frame || e.source !== frame.contentWindow || e.origin !== YT) return;
      let video;
      try {
        video = JSON.parse(e.data).info?.videoData?.video_id;
      } catch {
        return;
      }
      const index = tracks.findIndex((t) => t.dataset.track === video);
      if (index >= 0) mark(index);
    });
  });
})();
