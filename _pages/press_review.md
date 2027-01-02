---
layout: page
permalink: /press-review/
title: Press
description: Curated readings on science, peer review, scholarly publishing, and research integrity.
nav: true
nav_order: 6
---

{% assign press = site.data.press %}
{% assign grouped = press.items | group_by: "group" %}

<div class="cc-pub-toolbar">
  <div class="cc-filter-bar" role="group" aria-label="Filter press articles by category">
    <button type="button" class="cc-pill is-active" data-press-filter="all">All</button>
    {% for cat in press.categories %}
    <button type="button" class="cc-pill" data-press-filter="{{ cat.id }}"><i class="{{ cat.icon }}"></i> {{ cat.short }}</button>
    {% endfor %}
  </div>
  <button type="button" class="cc-admin-trigger" data-admin-open="press" title="Add press item (Shift+A)" aria-label="Add press item">
    <i class="fa-solid fa-plus"></i> Add
  </button>
</div>

<div class="cc-press-sections">
{% for section in grouped %}
  <h2>{{ section.name }}</h2>
  <ul class="cc-press-list" data-group="{{ section.name }}">
    {% for item in section.items %}
      {% assign cat_meta = press.categories | where: "id", item.category | first %}
      <li data-cat="{{ item.category }}">
        <span class="cc-cat-icon" title="{{ cat_meta.label | default: item.category }}"><i class="{{ cat_meta.icon | default: 'fa-solid fa-bookmark' }}"></i></span>
        <a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a>
        {% if item.source and item.source != "" %}<span class="cc-source">{{ item.source }}</span>{% endif %}
        {% if item.note and item.note != "" %}<div class="cc-note">{{ item.note }}</div>{% endif %}
      </li>
    {% endfor %}
  </ul>
{% endfor %}
</div>

<div class="cc-modal-backdrop" id="cc-admin-modal" aria-hidden="true">
  <div class="cc-modal" role="dialog" aria-modal="true" aria-labelledby="cc-modal-title">
    <div class="cc-modal-head">
      <h3 id="cc-modal-title">Add Press Item</h3>
      <button type="button" class="cc-modal-close" data-admin-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-admin-form" data-admin-type="press" data-repo="cchandre/cchandre.github.io" data-file="_data/press.yml">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="press-group">Year / Group</label>
          <input id="press-group" name="group" type="text" required placeholder="e.g. 2027">
        </div>
        <div class="cc-field">
          <label for="press-category">Category</label>
          <select id="press-category" name="category" required>
            {% for cat in press.categories %}
            <option value="{{ cat.id }}">{{ cat.label }}</option>
            {% endfor %}
          </select>
        </div>
      </div>

      <div class="cc-field">
        <label for="press-title">Article Title</label>
        <input id="press-title" name="title" type="text" required placeholder="Title of the article">
      </div>

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="press-url">URL</label>
          <input id="press-url" name="url" type="url" required placeholder="https://...">
        </div>
        <div class="cc-field">
          <label for="press-source">Source</label>
          <input id="press-source" name="source" type="text" required placeholder="e.g. Nature, The Scholarly Kitchen">
        </div>
      </div>

      <div class="cc-field">
        <label for="press-note">Optional Note</label>
        <textarea id="press-note" name="note" rows="2" placeholder="Optional personal commentary or quote"></textarea>
      </div>

      <div class="cc-auth-box">
        <div class="cc-form-grid">
          <div class="cc-field">
            <label for="admin-token"><i class="fa-solid fa-lock"></i> Access Password (GitHub Token)</label>
            <input id="admin-token" name="password" type="password" autocomplete="current-password" required placeholder="Paste PAT once — Keychain / Touch ID autofills">
          </div>
          <div class="cc-field">
            <label for="admin-branch">Branch</label>
            <select id="admin-branch" name="branch">
              <option value="al-folio" selected>al-folio</option>
              <option value="main">main</option>
            </select>
          </div>
        </div>
        <label class="cc-check">
          <input type="checkbox" id="admin-session-remember" checked>
          Keep unlocked for this browser tab only (clears when tab closes)
        </label>
      </div>

      <div class="cc-modal-status" id="cc-admin-status" role="status" aria-live="polite"></div>

      <div class="cc-modal-actions">
        <button type="button" class="cc-btn cc-btn-outline" data-admin-close>Cancel</button>
        <button type="submit" class="cc-btn" id="cc-admin-submit">Publish to GitHub</button>
      </div>
    </form>
  </div>
</div>

<script>
  document.addEventListener("DOMContentLoaded", function () {
    const root = document.querySelector(".cc-press-sections");
    if (!root) return;
    const items = Array.from(root.querySelectorAll("ul.cc-press-list > li"));
    const pills = Array.from(document.querySelectorAll("[data-press-filter]"));

    const counts = { all: items.length };
    items.forEach(function (li) {
      const c = li.dataset.cat;
      counts[c] = (counts[c] || 0) + 1;
    });

    pills.forEach(function (btn) {
      const cat = btn.dataset.pressFilter;
      const countSpan = document.createElement("span");
      countSpan.className = "cc-pill-count";
      countSpan.textContent = " (" + (counts[cat] || 0) + ")";
      btn.appendChild(countSpan);

      btn.addEventListener("click", function () {
        pills.forEach(function (p) { p.classList.remove("is-active"); });
        btn.classList.add("is-active");

        const currentItems = Array.from(root.querySelectorAll("ul.cc-press-list > li"));
        currentItems.forEach(function (li) {
          const match = cat === "all" || li.dataset.cat === cat;
          li.classList.toggle("cc-filter-hidden", !match);
        });

        root.querySelectorAll("h2").forEach(function (h2) {
          const ul = h2.nextElementSibling;
          if (!ul || !ul.matches("ul.cc-press-list")) return;
          const anyVisible = Array.from(ul.children).some(function (li) {
            return !li.classList.contains("cc-filter-hidden");
          });
          h2.classList.toggle("cc-filter-hidden", !anyVisible);
          ul.classList.toggle("cc-filter-hidden", !anyVisible);
        });
      });
    });
  });
</script>
<script defer src="{{ '/assets/js/site-admin.js' | relative_url }}"></script>
