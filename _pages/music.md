---
layout: music
permalink: /music/
title: music
nav: true
nav_order: 2
---

{% capture album_body %}
<p>I recorded 補習BAND (buxiband) album in Taiwan with Leon Chou, Etienne Lalonde, and Noé Largeron. I played alto saxophone on most tracks, and also some flute and voice. We recorded on June 4th, 2023. More details on the tracks and backstory are written in <a href="{{ '/blog/2023/2023-11-band-album-is-out/' | relative_url }}">buxiband post-mortem</a>.</p>
{% endcapture %}
<section class="listen__lead" aria-labelledby="buxiband">
  <div class="home-label">Album, 2023</div>
  <h2 id="buxiband" class="home-zh" lang="zh-Hant">補習BAND</h2>
  {% include playlist.liquid list=site.data.playlists.buxiband body=album_body %}
</section>

<section class="listen__single" aria-labelledby="girl-over-there">
  <div class="embed-responsive embed-responsive-16by9">
    <iframe
      class="embed-responsive-item"
      src="https://www.youtube.com/embed/seMfndxvle4"
      title="對面的女孩看過來 (Girl Over There, Look Over Here)"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      allowfullscreen
      loading="lazy"
    ></iframe>
  </div>
  <div>
    <div class="home-label">Open mic, 2025</div>
    <h2 id="girl-over-there">對面的女孩看過來 (Girl Over There, Look Over Here)</h2>
    <p>I played this classic Taiwanese song at an open mic I hosted on October 30th, 2025.</p>
  </div>
</section>

<p class="listen__thanks">thanks for listening!</p>
