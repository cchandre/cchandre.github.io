---
layout: page
permalink: /repositories/
title: Software
description: Open-source scientific packages, desktop applications, and reproducible research code synchronized from GitHub.
nav: true
nav_order: 4
---

{% assign sw = site.data.software %}

## Featured Packages

<div class="cc-grid-3">
  {% for item in sw.featured %}
  <div class="cc-card">
    <div class="cc-sw-head">
      <img class="cc-sw-logo" src="{{ item.logo | relative_url }}" alt="{{ item.title }} logo" width="44" height="44" loading="lazy">
      <h3><a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a></h3>
    </div>
    <p>{{ item.description }}</p>
    <div class="cc-card-meta">
      <span class="cc-tag">{{ item.language }}{% if item.stars and item.stars > 0 %} · ★ {{ item.stars }}{% endif %}</span>
      <span>
        <a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.link_label | default: "GitHub" }}</a>{% for ex in item.extra_links %} · <a href="{{ ex.url }}" target="_blank" rel="noopener noreferrer">{{ ex.label }}</a>{% endfor %}
      </span>
    </div>
  </div>
  {% endfor %}
</div>

## Research Repositories

<div class="cc-grid-2">
  {% for item in sw.repositories %}
  <div class="cc-card cc-card-subtle">
    <div class="cc-sw-head">
      <img class="cc-sw-logo" src="{{ item.logo | relative_url }}" alt="{{ item.title }} logo" width="40" height="40" loading="lazy">
      <h3><a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a></h3>
    </div>
    <p>{{ item.description }}</p>
    <div class="cc-card-meta">
      <span class="cc-tag">{{ item.language }}{% if item.stars and item.stars > 0 %} · ★ {{ item.stars }}{% endif %}</span>
      <span>
        <a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.link_label | default: "GitHub" }} →</a>{% for ex in item.extra_links %} · <a href="{{ ex.url }}" target="_blank" rel="noopener noreferrer">{{ ex.label }}</a>{% endfor %}
      </span>
    </div>
  </div>
  {% endfor %}
</div>

<p class="mt-3"><a href="https://github.com/cchandre" target="_blank" rel="noopener noreferrer">View all repositories on GitHub →</a></p>
