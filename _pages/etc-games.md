---
layout: games
permalink: /etc/games/
title: games

---
{% assign games = site.games | sort: 'order' %}
{% if games.size > 0 %}
  <ul class="games-grid">
    {% for game in games %}
      <li>
        <a class="home-card" href="{{ game.url | replace: '.js', '/' | relative_url }}">
          {% assign game_slug = game.path | split: '/' | last | remove: '.js' %}
          {% assign default_preview = '/assets/img/games/' | append: game_slug | append: '.jpg' %}
          <span class="home-shot">
            <img src="{{ game.preview_image | default: default_preview | relative_url }}" alt="Screenshot of {{ game.title | escape }}" width="660" height="495" loading="lazy" decoding="async">
          </span>
          <span class="home-card__body">
            <span class="home-card__t">{{ game.title }}</span>
          </span>
        </a>
      </li>
    {% endfor %}
  </ul>
{% else %}
  <p>more prototypes are brewing.</p>
{% endif %}
