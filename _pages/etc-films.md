---
layout: music
permalink: /etc/films/
title: films
---

<p class="listen__intro">Sometimes I record random YouTube that are somewhat entertaining.</p>

<section class="listen__single listen__single--lead" aria-labelledby="banana-story">
  <div class="embed-responsive embed-responsive-16by9">
    <iframe
      class="embed-responsive-item"
      src="https://www.youtube.com/embed/xyevx3CnEbc"
      title="Banana Story"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      allowfullscreen
      loading="lazy"
    ></iframe>
  </div>
  <div>
    <div class="home-label">Story, 2025</div>
    <h2 id="banana-story">Banana Story</h2>
    <p>Here's a story I performed with my friend Leon about an unusual tour bus experience shortly after we moved to Taiwan. Performed with First Person Story at the West Berkeley Fencing Club on April 11th, 2025. Thanks to Dean Wyrzykowski for filming!</p>
  </div>
</section>

<section class="listen__lead" aria-labelledby="cuppa">
  <div class="home-label">Series</div>
  <h2 id="cuppa">mornin' cuppa' tea!</h2>
  {% include playlist.liquid list=site.data.playlists.cuppa %}
</section>
