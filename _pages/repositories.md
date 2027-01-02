---
layout: page
permalink: /repositories/
title: Software
description: Open-source scientific packages, desktop applications, and reproducible research code synchronized from GitHub.
nav: true
nav_order: 4
---

{% assign sw = site.data.software %}

<div class="cc-pub-toolbar">
  <div class="cc-filter-bar" role="group" aria-label="Filter software by language">
    <button type="button" class="cc-pill is-active" data-sw-filter="all">All</button>
    <button type="button" class="cc-pill" data-sw-filter="python">Python</button>
    <button type="button" class="cc-pill" data-sw-filter="matlab">MATLAB</button>
    <button type="button" class="cc-pill" data-sw-filter="wolfram">Wolfram</button>
    <button type="button" class="cc-pill" data-sw-filter="jupyter">Jupyter</button>
  </div>
</div>

<section class="cc-sw-section">
  <h2>Featured Packages</h2>
  <div class="cc-grid-3">
    {% for item in sw.featured %}
    <div class="cc-card" data-sw-card data-lang="{{ item.language | downcase | escape }}">
      <div class="cc-sw-head">
        <img class="cc-sw-logo" src="{{ item.logo | relative_url }}" alt="{{ item.title }} logo" width="44" height="44" loading="lazy">
        <h3><a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a></h3>
      </div>
      <p>{{ item.description }}</p>
      {% if item.title == "pyHamSys" %}
      <div class="cc-copy-chip">
        <code>pip install pyhamsys</code>
        <button type="button" class="cc-copy-btn" data-copy="pip install pyhamsys" title="Copy install command" aria-label="Copy pip install pyhamsys">
          <i class="fa-regular fa-copy"></i> <span>Copy</span>
        </button>
      </div>
      {% endif %}
      <div class="cc-card-meta">
        <span class="cc-tag">{{ item.language }}{% if item.stars and item.stars > 0 %} · ★ {{ item.stars }}{% endif %}</span>
        <span>
          <a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.link_label | default: "GitHub" }}</a>{% for ex in item.extra_links %} · <a href="{{ ex.url }}" target="_blank" rel="noopener noreferrer">{{ ex.label }}</a>{% endfor %}
        </span>
      </div>
    </div>
    {% endfor %}
  </div>
</section>

<section class="cc-sw-section">
  <h2>Research Repositories</h2>
  <div class="cc-grid-2">
    {% for item in sw.repositories %}
    <div class="cc-card cc-card-subtle" data-sw-card data-lang="{{ item.language | downcase | escape }}">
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
</section>

<p class="mt-3"><a href="https://github.com/cchandre" target="_blank" rel="noopener noreferrer">View all repositories on GitHub →</a></p>

<script>
  document.addEventListener("DOMContentLoaded", function () {
    const cards = Array.from(document.querySelectorAll("[data-sw-card]"));
    const pills = Array.from(document.querySelectorAll("[data-sw-filter]"));
    const sections = Array.from(document.querySelectorAll(".cc-sw-section"));

    function matchesLang(card, key) {
      if (key === "all") return true;
      const lang = (card.dataset.lang || "").toLowerCase();
      if (key === "wolfram") return lang.includes("wolfram") || lang.includes("mathematica");
      return lang.includes(key);
    }

    pills.forEach(function (btn) {
      const key = btn.dataset.swFilter;
      const n = cards.filter(function (c) { return matchesLang(c, key); }).length;
      const span = document.createElement("span");
      span.className = "cc-pill-count";
      span.textContent = " (" + n + ")";
      btn.appendChild(span);

      btn.addEventListener("click", function () {
        pills.forEach(function (p) { p.classList.remove("is-active"); });
        btn.classList.add("is-active");

        cards.forEach(function (c) {
          c.classList.toggle("cc-filter-hidden", !matchesLang(c, key));
        });

        sections.forEach(function (sec) {
          const anyVisible = Array.from(sec.querySelectorAll("[data-sw-card]")).some(function (c) {
            return !c.classList.contains("cc-filter-hidden");
          });
          sec.classList.toggle("cc-filter-hidden", !anyVisible);
        });
      });
    });

    document.querySelectorAll("[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const text = btn.dataset.copy;
        const done = function () {
          btn.classList.add("is-copied");
          btn.innerHTML = '<i class="fa-solid fa-check"></i> <span>Copied</span>';
          setTimeout(function () {
            btn.classList.remove("is-copied");
            btn.innerHTML = '<i class="fa-regular fa-copy"></i> <span>Copy</span>';
          }, 1800);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done).catch(function () {
            const ta = document.createElement("textarea");
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            ta.remove();
            done();
          });
        } else {
          const ta = document.createElement("textarea");
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          ta.remove();
          done();
        }
      });
    });
  });
</script>
