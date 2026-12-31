---
layout: default
permalink: /blog/
title: blog
banner: illustrated # or `painted`, for the original banner (assets/img/blog-banner.png)
paper: true # wide container and name seal, like the home page
nav: true
nav_order: 1
pagination:
  enabled: true
  collection: posts
  permalink: /page/:num/
  per_page: 10
  sort_field: date
  sort_reverse: true
  trail:
    before: 2
    after: 2
---

{% assign postlist = paginator.posts | default: site.posts %}
{% assign first_page = true %}
{% if paginator.page and paginator.page > 1 %}{% assign first_page = false %}{% endif %}
{% assign years = site.posts | group_by_exp: "p", "p.date | date: '%Y'" %}

<div class="home blog">
  <header class="blog-banner blog-banner--{{ page.banner }}">
    {% if page.banner == 'painted' %}
      <img src="{{ '/assets/img/blog-banner.png' | relative_url }}" alt="A painted scene of green hills, apple trees and clouds, with someone sitting under the largest tree" width="940" height="200">
    {% else %}
      {% include blog/banner.svg %}
    {% endif %}
    <h1>{{ site.blog_name }}</h1>
  </header>

  <div class="blog-layout">
    <div class="blog-main">
      <ul class="post-list home-shelf">
        {% for post in postlist %}
          {% if first_page and forloop.first %}
            <li class="blog-latest">
              <a class="home-card" href="{{ post.redirect | default: post.url | relative_url }}">
                <span class="home-card__body">
                  <span class="home-card__meta"><span class="blog-latest__new">latest</span><span>{{ post.date | date: '%B %-d, %Y' }}</span></span>
                  <span class="home-card__t">{{ post.title }}</span>
                  <span class="home-card__q">{{ post.content | strip_html | normalize_whitespace | truncatewords: 42 }}</span>
                </span>
              </a>
            </li>
          {% else %}
            {% include blog/row.liquid post=post date='%b %-d, %Y' %}
          {% endif %}
        {% endfor %}
      </ul>
      {% include pagination.liquid %}
    </div>

    <aside class="blog-side" aria-label="Browse the blog">
      <section>
        <h2 class="home-label">tags</h2>
        <!-- The 20 most used tags, A to Z; the rest sit behind the toggle. The more posts a tag has, the bigger it is. -->
        {% assign ranked = '' | split: '' %}
        {% for tag in site.tags %}
          {% assign key = tag[1].size | plus: 10000 | append: '|' | append: tag[0] %}
          {% assign ranked = ranked | push: key %}
        {% endfor %}
        {% assign ranked = ranked | sort | reverse %}
        {% assign top_tags = '' | split: '' %}
        {% assign more_tags = '' | split: '' %}
        {% for key in ranked %}
          {% assign tag = key | split: '|' | last %}
          {% if forloop.index <= 20 %}
            {% assign top_tags = top_tags | push: tag %}
          {% else %}
            {% assign more_tags = more_tags | push: tag %}
          {% endif %}
        {% endfor %}
        {% assign top_tags = top_tags | sort_natural %}
        {% assign more_tags = more_tags | sort_natural %}
        <ul class="blog-tags">
          {% for tag in top_tags %}
            {% assign count = site.tags[tag].size | at_most: 25 %}
            <li><a href="{{ tag | slugify | prepend: '/blog/tag/' | relative_url }}" style="--n: {{ count }}">#{{ tag }}</a></li>
          {% endfor %}
        </ul>
        {% if more_tags.size > 0 %}
          <details class="blog-more">
            <summary>{{ more_tags.size }} more tags</summary>
            <ul class="blog-tags">
              {% for tag in more_tags %}
                {% assign count = site.tags[tag].size | at_most: 25 %}
                <li><a href="{{ tag | slugify | prepend: '/blog/tag/' | relative_url }}" style="--n: {{ count }}">#{{ tag }}</a></li>
              {% endfor %}
            </ul>
          </details>
        {% endif %}
      </section>

      <section>
        <h2 class="home-label">rohan's times</h2>
        {% assign times = '' | split: '' %}
        {% for post in site.posts %}
          {% assign lower = post.title | downcase %}
          {% if lower contains "rohan's times" or post.tags contains 'update' %}
            {% assign times = times | push: post %}
          {% endif %}
        {% endfor %}
        <ul class="blog-times">
          {% for post in times %}
            {% assign label = post.title | remove_first: "rohan's times, " %}
            {% if label == post.title %}
              {% comment %} An update with a title of its own is listed by season, like the rest. {% endcomment %}
              {% assign month = post.date | date: '%-m' | plus: 0 %}
              {% case month %}
                {% when 3, 4, 5 %}{% assign season = 'spring' %}
                {% when 6, 7, 8 %}{% assign season = 'summer' %}
                {% when 9, 10, 11 %}{% assign season = 'fall' %}
                {% else %}{% assign season = 'winter' %}
              {% endcase %}
              {% assign label = post.date | date: '%Y' | prepend: ' ' | prepend: season %}
            {% endif %}
            <li><a href="{{ post.url | relative_url }}">{{ label }}</a></li>
          {% endfor %}
        </ul>
      </section>

      <section>
        <h2 class="home-label">archives</h2>
        <ul class="blog-years">
          {% for y in years %}
            <li><a href="{{ '/blog/' | append: y.name | append: '/' | relative_url }}">{{ y.name }}</a></li>
          {% endfor %}
        </ul>
      </section>

      <a class="blog-rss" href="{{ '/feed.xml' | relative_url }}" target="_blank" rel="noopener"><b>RSS</b><span>get new posts</span></a>
    </aside>
  </div>
</div>
