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
    <button type="button" class="cc-pill" data-press-filter="{{ cat.id }}">{% if cat.svg_icon %}<img class="cc-cat-svg" src="{{ cat.svg_icon | relative_url }}" alt="" aria-hidden="true" width="16" height="12">{% else %}<i class="{{ cat.icon }}"></i>{% endif %} {{ cat.short }}</button>
    {% endfor %}
  </div>
  <div class="cc-admin-btns">
    <button type="button" class="cc-admin-trigger" data-admin-open="press" title="Add press item (Shift+A)" aria-label="Add press item">
      <i class="fa-solid fa-plus"></i> Add
    </button>
    <button type="button" class="cc-admin-trigger" data-admin-manage="press" title="Select and remove press items" aria-label="Manage press items">
      <i class="fa-solid fa-sliders"></i> Manage
    </button>
  </div>
</div>

<div class="cc-manage-bar" id="cc-manage-bar" aria-hidden="true">
  <span class="cc-mono" id="cc-manage-count">0 selected</span>
  <div class="cc-manage-actions">
    <button type="button" class="cc-decade-btn" id="cc-manage-select-all">Select all visible</button>
    <button type="button" class="cc-decade-btn" id="cc-manage-clear">Clear</button>
    <button type="button" class="cc-btn cc-btn-danger" id="cc-manage-remove" disabled>
      <i class="fa-solid fa-trash-can"></i> Remove selected
    </button>
    <button type="button" class="cc-decade-btn" id="cc-manage-done">Done</button>
  </div>
</div>

<div class="cc-press-sections" id="cc-manage-root" data-manage-type="press">
{% for section in grouped %}
  <h2>{{ section.name }}</h2>
  <ul class="cc-press-list" data-group="{{ section.name }}">
    {% for item in section.items %}
      {% assign cat_meta = press.categories | where: "id", item.category | first %}
      <li data-group="{{ section.name | escape }}" data-cat="{{ item.category | escape }}" data-title="{{ item.title | escape }}" data-url="{{ item.url | escape }}" data-source="{{ item.source | escape }}" data-note="{{ item.note | escape }}">
        <input type="checkbox" class="cc-admin-check" aria-label="Select {{ item.title | escape }}">
        <span class="cc-cat-icon" title="{{ cat_meta.label | default: item.category }}">{% if cat_meta.svg_icon %}<img class="cc-cat-svg" src="{{ cat_meta.svg_icon | relative_url }}" alt="" aria-hidden="true" width="16" height="12">{% else %}<i class="{{ cat_meta.icon | default: 'fa-solid fa-bookmark' }}"></i>{% endif %}</span>
        <a href="{{ item.url }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a>
        {% if item.source and item.source != "" %}<span class="cc-source">{{ item.source }}</span>{% endif %}
        <button type="button" class="cc-edit-btn" title="Edit press item" aria-label="Edit {{ item.title | escape }}">
          <i class="fa-solid fa-pen"></i>
        </button>
        {% if item.note and item.note != "" %}<div class="cc-note">{{ item.note }}</div>{% endif %}
      </li>
    {% endfor %}
  </ul>
{% endfor %}
</div>

<div class="cc-admin-foot">
  <button type="button" class="cc-lock-btn" data-admin-unlock title="Owner admin sign-in (Shift+A)" aria-label="Owner admin sign-in">
    <i class="fa-solid fa-lock"></i>
  </button>
</div>

<div class="cc-modal-backdrop" id="cc-auth-modal" aria-hidden="true">
  <div class="cc-modal cc-modal-sm" role="dialog" aria-modal="true" aria-labelledby="cc-auth-title">
    <div class="cc-modal-head">
      <h3 id="cc-auth-title"><i class="fa-solid fa-lock"></i> Owner Sign-In</h3>
      <button type="button" class="cc-modal-close" data-auth-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-auth-form">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">
      <p class="cc-remove-desc">Enter your GitHub access token with write permission on <code>cchandre/cchandre.github.io</code> to unlock admin controls.</p>
      <div class="cc-field">
        <label for="auth-token">Access Password (GitHub Token)</label>
        <input id="auth-token" name="password" type="password" autocomplete="current-password" required placeholder="Keychain / Touch ID autofills">
      </div>
      <div class="cc-modal-status" id="cc-auth-status" role="status" aria-live="polite"></div>
      <div class="cc-modal-actions">
        <button type="button" class="cc-btn cc-btn-outline" data-auth-close>Cancel</button>
        <button type="submit" class="cc-btn" id="cc-auth-submit">Verify &amp; Unlock</button>
      </div>
    </form>
  </div>
</div>

<div class="cc-modal-backdrop" id="cc-admin-modal" aria-hidden="true">
  <div class="cc-modal" role="dialog" aria-modal="true" aria-labelledby="cc-modal-title">
    <div class="cc-modal-head">
      <h3 id="cc-modal-title">Add Press Item</h3>
      <button type="button" class="cc-modal-close" data-admin-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-admin-form" data-admin-type="press" data-repo="cchandre/cchandre.github.io" data-file="_data/press.yml">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">

      <div class="cc-doi-bar">
        <input id="doi-autofill-input" type="text" placeholder="Optional: paste DOI (e.g. 10.1038/...) to auto-fill">
        <button type="button" class="cc-btn cc-btn-outline" id="doi-autofill-btn">
          <i class="fa-solid fa-wand-magic-sparkles"></i> Auto-fill
        </button>
      </div>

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

<div class="cc-modal-backdrop" id="cc-remove-modal" aria-hidden="true">
  <div class="cc-modal" role="dialog" aria-modal="true" aria-labelledby="cc-remove-title">
    <div class="cc-modal-head">
      <h3 id="cc-remove-title">Remove Selected Press Items</h3>
      <button type="button" class="cc-modal-close" data-remove-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-remove-form" data-admin-type="press" data-repo="cchandre/cchandre.github.io" data-file="_data/press.yml">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">

      <p class="cc-remove-desc">The following items will be removed from <code>_data/press.yml</code>:</p>
      <ul class="cc-remove-preview" id="cc-remove-preview"></ul>

      <div class="cc-auth-box">
        <div class="cc-form-grid">
          <div class="cc-field">
            <label for="remove-token"><i class="fa-solid fa-lock"></i> Access Password (GitHub Token)</label>
            <input id="remove-token" name="password" type="password" autocomplete="current-password" required placeholder="Keychain / Touch ID autofills">
          </div>
          <div class="cc-field">
            <label for="remove-branch">Branch</label>
            <select id="remove-branch" name="branch">
              <option value="al-folio" selected>al-folio</option>
              <option value="main">main</option>
            </select>
          </div>
        </div>
        <label class="cc-check">
          <input type="checkbox" id="remove-session-remember" checked>
          Keep unlocked for this browser tab only (clears when tab closes)
        </label>
      </div>

      <div class="cc-modal-status" id="cc-remove-status" role="status" aria-live="polite"></div>

      <div class="cc-modal-actions">
        <button type="button" class="cc-btn cc-btn-outline" data-remove-close>Cancel</button>
        <button type="submit" class="cc-btn cc-btn-danger" id="cc-remove-submit">Confirm Removal</button>
      </div>
    </form>
  </div>
</div>

<script>
  document.addEventListener("DOMContentLoaded", function () {
    const root = document.querySelector(".cc-press-sections");
    if (!root) return;
    const pills = Array.from(document.querySelectorAll("[data-press-filter]"));

    function refreshCounts() {
      const items = Array.from(root.querySelectorAll("ul.cc-press-list > li"));
      const counts = { all: items.length };
      items.forEach(function (li) {
        const c = li.dataset.cat;
        counts[c] = (counts[c] || 0) + 1;
      });
      pills.forEach(function (btn) {
        const cat = btn.dataset.pressFilter;
        let countSpan = btn.querySelector(".cc-pill-count");
        if (!countSpan) {
          countSpan = document.createElement("span");
          countSpan.className = "cc-pill-count";
          btn.appendChild(countSpan);
        }
        countSpan.textContent = " (" + (counts[cat] || 0) + ")";
      });
    }

    window.ccRefreshPressCounts = refreshCounts;
    refreshCounts();

    pills.forEach(function (btn) {
      const cat = btn.dataset.pressFilter;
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
