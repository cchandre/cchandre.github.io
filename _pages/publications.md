---
layout: page
permalink: /publications/
title: Publications
description: Peer-reviewed articles, books, and conference proceedings synchronized from HAL (1997–present).
nav: true
nav_order: 3
---

<div class="cc-intro-links">
  <span>External profiles:</span>
  <a href="https://cv.hal.science/cristel-chandre" target="_blank" rel="noopener noreferrer">HAL Archive</a>
  <a href="https://scholar.google.com/citations?user=jdiogqUAAAAJ" target="_blank" rel="noopener noreferrer">Google Scholar</a>
  <a href="https://orcid.org/0000-0003-3667-259X" target="_blank" rel="noopener noreferrer">ORCID</a>
</div>

<div class="cc-pub-toolbar">
  <div class="cc-filter-bar" role="group" aria-label="Filter publications by type">
    <button type="button" class="cc-pill is-active" data-pub-filter="all">All</button>
    <button type="button" class="cc-pill" data-pub-filter="articles">Journal Articles</button>
    <button type="button" class="cc-pill" data-pub-filter="books">Books &amp; Chapters</button>
    <button type="button" class="cc-pill" data-pub-filter="proceedings">Proceedings</button>
    <button type="button" class="cc-pill" data-pub-filter="preprints">Preprints</button>
  </div>
  <div class="cc-decade-jump" aria-label="Jump to decade">
    <button type="button" class="cc-decade-btn" data-decade="202">2020s</button>
    <button type="button" class="cc-decade-btn" data-decade="201">2010s</button>
    <button type="button" class="cc-decade-btn" data-decade="200">2000s</button>
    <button type="button" class="cc-decade-btn" data-decade="199">1990s</button>
  </div>
</div>

{% include bib_search.liquid %}

<div class="publications">

{% bibliography %}

</div>

<script>
  document.addEventListener("DOMContentLoaded", function () {
    const pubContainer = document.querySelector(".publications");
    if (!pubContainer) return;

    const items = Array.from(pubContainer.querySelectorAll("ol.bibliography > li"));
    const pills = Array.from(document.querySelectorAll("[data-pub-filter]"));
    const decadeBtns = Array.from(document.querySelectorAll("[data-decade]"));

    function classifyItem(li) {
      const abbrEl = li.querySelector(".abbr abbr");
      const abbr = abbrEl ? abbrEl.textContent.trim().toLowerCase() : "";
      if (abbr === "book") return "books";
      if (abbr === "proc.") return "proceedings";
      if (abbr === "preprint") return "preprints";
      return "articles";
    }

    const counts = { all: items.length, articles: 0, books: 0, proceedings: 0, preprints: 0 };
    items.forEach(function (li) {
      const cat = classifyItem(li);
      li.dataset.pubCat = cat;
      counts[cat] = (counts[cat] || 0) + 1;
    });

    pills.forEach(function (btn) {
      const cat = btn.dataset.pubFilter;
      const n = counts[cat] || 0;
      btn.textContent = btn.textContent + " (" + n + ")";
      btn.addEventListener("click", function () {
        pills.forEach(function (p) { p.classList.remove("is-active"); });
        btn.classList.add("is-active");

        items.forEach(function (li) {
          const match = cat === "all" || li.dataset.pubCat === cat;
          li.classList.toggle("cc-filter-hidden", !match);
        });

        pubContainer.querySelectorAll("h2.bibliography").forEach(function (h2) {
          const ol = h2.nextElementSibling;
          if (!ol || !ol.matches("ol.bibliography")) return;
          const visible = Array.from(ol.children).some(function (li) {
            return !li.classList.contains("cc-filter-hidden") && !li.classList.contains("unloaded");
          });
          h2.classList.toggle("cc-filter-hidden", !visible);
          ol.classList.toggle("cc-filter-hidden", !visible);
        });
      });
    });

    decadeBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const prefix = btn.dataset.decade;
        const headers = Array.from(pubContainer.querySelectorAll("h2.bibliography"));
        const target = headers.find(function (h) {
          return !h.classList.contains("cc-filter-hidden") && h.textContent.trim().startsWith(prefix);
        });
        if (target) {
          const top = target.getBoundingClientRect().top + window.scrollY - 82;
          window.scrollTo({ top: top, behavior: "smooth" });
        }
      });
    });
  });
</script>
