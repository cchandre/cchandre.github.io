---
layout: page
permalink: /research/
title: Research
description: Core research themes, selected highlights, and international collaborations.
nav: true
nav_order: 2
---

## Research Themes

<div class="cc-grid-2">
  <div class="cc-card">
    <div class="cc-card-fig">
      <img src="{{ '/assets/img/research_plasma.svg' | relative_url }}" alt="Hamiltonian phase-space contours and magnetic island separatrix" loading="lazy">
    </div>
    <h3>Hamiltonian Reductions in Plasma Physics</h3>
    <p>First-principles fluid and kinetic reductions of Vlasov–Poisson and Vlasov–Maxwell systems using Poisson algebras, Dirac constraints, and Casimir invariants to inform magnetic fusion modeling and plasma confinement.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">Plasma Physics</span>
      <span><a href="https://doi.org/10.1063/5.0323571">JMP 2026</a> · <a href="https://doi.org/10.1063/5.0102418">PoP 2022</a></span>
    </div>
    <div class="cc-theme-foot">
      <a href="{{ '/publications/?q=plasma' | relative_url }}">Related publications →</a>
    </div>
  </div>

  <div class="cc-card">
    <div class="cc-card-fig">
      <img src="{{ '/assets/img/research_laser.svg' | relative_url }}" alt="Intense laser pulse envelope and recolliding electron trajectory" loading="lazy">
    </div>
    <h3>Strong-Field Atomic &amp; Molecular Dynamics</h3>
    <p>Nonlinear phase-space analysis of recollision, high-harmonic generation, and nonsequential multiple ionization in atoms and molecules driven by intense, ultrashort laser pulses.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">Attosecond Physics</span>
      <span><a href="https://doi.org/10.1140/epjd/s10053-024-00942-3">EPJD 2024</a> · <a href="https://doi.org/10.1103/PhysRevLett.124.253202">PRL 2020</a></span>
    </div>
    <div class="cc-theme-foot">
      <a href="{{ '/publications/?q=laser' | relative_url }}">Related publications →</a>
    </div>
  </div>

  <div class="cc-card">
    <div class="cc-card-fig">
      <img src="{{ '/assets/img/research_kam.svg' | relative_url }}" alt="Standard map Poincare section with golden-mean KAM invariant torus" loading="lazy">
    </div>
    <h3>Renormalization for Hamiltonian Flows</h3>
    <p>Canonical renormalization-group transformations establishing universal mechanisms for the break-up of invariant tori and the transition to chaos in two- and three-degree-of-freedom Hamiltonian systems.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">KAM &amp; Chaos</span>
      <span><a href="https://doi.org/10.1016/S0370-1573(01)00094-1">Phys. Rep. 2002</a> · <a href="https://doi.org/10.1137/21M1448501">SIADS 2023</a></span>
    </div>
    <div class="cc-theme-foot">
      <a href="{{ '/publications/?q=renormalization' | relative_url }}">Related publications →</a>
    </div>
  </div>

  <div class="cc-card">
    <div class="cc-card-fig">
      <img src="{{ '/assets/img/research_control.svg' | relative_url }}" alt="Controlled transport barrier and wavelet instantaneous frequency ridge" loading="lazy">
    </div>
    <h3>Control of Chaos &amp; Time-Frequency Analysis</h3>
    <p>Localized phase-space perturbations to build transport barriers in turbulent magnetized plasmas, paired with wavelet ridge time-frequency analysis of resonance trappings and weak/strong chaos.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">Chaos Control</span>
      <span><a href="https://doi.org/10.1103/PhysRevLett.94.074101">PRL 2005</a> · <a href="https://doi.org/10.1016/S0167-2789(03)00117-9">Physica D 2003</a></span>
    </div>
    <div class="cc-theme-foot">
      <a href="{{ '/publications/?q=control' | relative_url }}">Related publications →</a>
    </div>
  </div>
</div>

<div class="cc-section-head">
  <h2>Selected Highlights</h2>
  <div class="cc-admin-btns">
    <button type="button" class="cc-admin-trigger" data-admin-open="research" title="Add research highlight (Shift+A)" aria-label="Add research highlight">
      <i class="fa-solid fa-plus"></i> Add
    </button>
    <button type="button" class="cc-admin-trigger" data-admin-manage="research" title="Select and remove research highlights" aria-label="Manage research highlights">
      <i class="fa-solid fa-sliders"></i> Manage
    </button>
  </div>
</div>

<div class="cc-manage-bar" id="cc-manage-bar" aria-hidden="true">
  <span class="cc-mono" id="cc-manage-count">0 selected</span>
  <div class="cc-manage-actions">
    <button type="button" class="cc-decade-btn" id="cc-manage-select-all">Select all</button>
    <button type="button" class="cc-decade-btn" id="cc-manage-clear">Clear</button>
    <button type="button" class="cc-btn cc-btn-danger" id="cc-manage-remove" disabled>
      <i class="fa-solid fa-trash-can"></i> Remove selected
    </button>
    <button type="button" class="cc-decade-btn" id="cc-manage-done">Done</button>
  </div>
</div>

<div class="cc-list cc-list-highlights" id="cc-manage-root" data-manage-type="research">
  {% for item in site.data.research_highlights %}
  <div class="cc-row" data-date="{{ item.date | escape }}" data-title="{{ item.title | escape }}" data-summary="{{ item.summary | escape }}" data-image="{{ item.image | escape }}" data-icon="{{ item.icon | escape }}" data-link1-label="{{ item.links[0].label | escape }}" data-link1-url="{{ item.links[0].url | escape }}" data-link2-label="{{ item.links[1].label | escape }}" data-link2-url="{{ item.links[1].url | escape }}">
    <div class="cc-date">
      <input type="checkbox" class="cc-admin-check" aria-label="Select {{ item.title | escape }}">
      <span>{{ item.date }}</span>
    </div>
    <div class="cc-hl-media">
      {% if item.image and item.image != "" %}
        {% if item.image contains "://" %}
          <img src="{{ item.image }}" alt="{{ item.title | escape }}" width="60" height="60" loading="lazy">
        {% else %}
          <img src="{{ item.image | relative_url }}" alt="{{ item.title | escape }}" width="60" height="60" loading="lazy">
        {% endif %}
      {% else %}
        <i class="{{ item.icon | default: 'fa-solid fa-atom' }}" aria-hidden="true"></i>
      {% endif %}
    </div>
    <div class="cc-row-body">
      <div class="cc-row-head">
        <h3>{{ item.title }}</h3>
        <button type="button" class="cc-edit-btn" title="Edit highlight" aria-label="Edit {{ item.title | escape }}">
          <i class="fa-solid fa-pen"></i>
        </button>
      </div>
      <p>{{ item.summary | markdownify | remove: '<p>' | remove: '</p>' }}</p>
      {% if item.links and item.links.size > 0 %}
      <p>
        {% for lnk in item.links %}<a href="{{ lnk.url }}" target="_blank" rel="noopener noreferrer">{{ lnk.label }}</a>{% unless forloop.last %} · {% endunless %}{% endfor %}
      </p>
      {% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Programs & Networks

<div class="cc-grid-2">
  <div class="cc-card cc-card-subtle">
    <h3>MSRI Semester on Hamiltonian Systems</h3>
    <p>Research Professor at the Mathematical Sciences Research Institute (Berkeley, CA) for the thematic program <em>Hamiltonian Systems, from Topology to Applications through Analysis</em>.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">Aug–Dec 2018</span>
      <a href="https://www.msri.org/programs/305">Program page →</a>
    </div>
  </div>

  <div class="cc-card cc-card-subtle">
    <h3>TraX — Horizon 2020 MSCA-RISE</h3>
    <p>European network on <em>Stability and Transitions in Physical Processes</em> across celestial mechanics, chemical physics, and atomic physics.</p>
    <div class="cc-card-meta">
      <span class="cc-tag">2017–2021</span>
      <a href="https://www.traxnetwork.eu/">traxnetwork.eu →</a>
    </div>
  </div>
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
      <h3 id="cc-modal-title">Add Research Highlight</h3>
      <button type="button" class="cc-modal-close" data-admin-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-admin-form" data-admin-type="research" data-repo="cchandre/cchandre.github.io" data-file="_data/research_highlights.yml">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">

      <div class="cc-doi-bar">
        <input id="doi-autofill-input" type="text" placeholder="Optional: paste DOI (e.g. 10.1063/5.0323571) to auto-fill">
        <button type="button" class="cc-btn cc-btn-outline" id="doi-autofill-btn">
          <i class="fa-solid fa-wand-magic-sparkles"></i> Auto-fill
        </button>
      </div>

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="res-date">Date</label>
          <input id="res-date" name="date" type="text" required placeholder="e.g. Jan 2027">
        </div>
        <div class="cc-field">
          <label for="res-title">Highlight Title</label>
          <input id="res-title" name="title" type="text" required placeholder="Short title">
        </div>
      </div>

      <div class="cc-field">
        <label for="res-summary">Summary</label>
        <textarea id="res-summary" name="summary" rows="3" required placeholder="Concise 1–2 sentence description"></textarea>
      </div>

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="res-image">Illustration / Image Path (optional)</label>
          <input id="res-image" name="image" type="text" placeholder="e.g. /assets/img/highlights/fig.svg">
        </div>
        <div class="cc-field">
          <label for="res-icon">Or Icon Class (optional)</label>
          <input id="res-icon" name="icon" type="text" placeholder="e.g. fa-solid fa-atom">
        </div>
      </div>

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="res-link1-label">Link 1 Label (optional)</label>
          <input id="res-link1-label" name="link1_label" type="text" placeholder="e.g. Phys. Rev. E (2027)">
        </div>
        <div class="cc-field">
          <label for="res-link1-url">Link 1 URL</label>
          <input id="res-link1-url" name="link1_url" type="url" placeholder="https://doi.org/...">
        </div>
      </div>

      <div class="cc-form-grid">
        <div class="cc-field">
          <label for="res-link2-label">Link 2 Label (optional)</label>
          <input id="res-link2-label" name="link2_label" type="text" placeholder="e.g. GitHub / Code">
        </div>
        <div class="cc-field">
          <label for="res-link2-url">Link 2 URL</label>
          <input id="res-link2-url" name="link2_url" type="url" placeholder="https://github.com/cchandre/...">
        </div>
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
      <h3 id="cc-remove-title">Remove Selected Highlights</h3>
      <button type="button" class="cc-modal-close" data-remove-close aria-label="Close">&times;</button>
    </div>
    <form id="cc-remove-form" data-admin-type="research" data-repo="cchandre/cchandre.github.io" data-file="_data/research_highlights.yml">
      <input type="text" name="username" value="cchandre" autocomplete="username" class="cc-sr-only" tabindex="-1" aria-hidden="true">

      <p class="cc-remove-desc">The following highlights will be removed from <code>_data/research_highlights.yml</code>:</p>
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

<div class="cc-lightbox" id="cc-lightbox" aria-hidden="true" role="dialog" aria-modal="true" aria-label="Figure preview">
  <button type="button" class="cc-lightbox-close" id="cc-lightbox-close" aria-label="Close preview">&times;</button>
  <figure class="cc-lightbox-frame">
    <img id="cc-lightbox-img" src="" alt="">
    <figcaption id="cc-lightbox-cap"></figcaption>
  </figure>
</div>

<script>
  (function () {
    function initLightbox() {
      const box = document.getElementById("cc-lightbox");
      const imgEl = document.getElementById("cc-lightbox-img");
      const capEl = document.getElementById("cc-lightbox-cap");
      const closeBtn = document.getElementById("cc-lightbox-close");
      if (!box || !imgEl) return;

      function openBox(srcImg) {
        const src = srcImg.currentSrc || srcImg.getAttribute("src") || "";
        if (!src) return;
        imgEl.style.width = "";
        imgEl.style.height = "";
        imgEl.src = src;
        imgEl.alt = srcImg.alt || "";
        if (capEl) capEl.textContent = srcImg.alt || "";
        // Scale small vector SVGs cleanly while preserving exact original aspect ratio
        if (/\.svg(\?|$)/i.test(src)) {
          const nw = srcImg.naturalWidth || 0;
          const nh = srcImg.naturalHeight || 0;
          if (nw > 0 && nh > 0 && nw < 200) {
            imgEl.style.width = "220px";
            imgEl.style.height = "auto";
          } else if (nw > 0 && nh > 0) {
            imgEl.style.width = "min(760px, 88vw)";
            imgEl.style.height = "auto";
          }
        }
        box.classList.add("is-open");
        box.setAttribute("aria-hidden", "false");
      }

      function closeBox() {
        box.classList.remove("is-open");
        box.setAttribute("aria-hidden", "true");
        imgEl.removeAttribute("src");
      }

      document.addEventListener("click", function (e) {
        const hlBox = e.target && e.target.closest(".cc-hl-media");
        const target = (hlBox && hlBox.querySelector("img")) || (e.target && e.target.closest(".cc-card-fig img"));
        if (target) {
          e.preventDefault();
          openBox(target);
        }
      });

      if (closeBtn) closeBtn.addEventListener("click", closeBox);
      box.addEventListener("click", function (e) {
        if (e.target === box) closeBox();
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && box.classList.contains("is-open")) closeBox();
      });
    }

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", initLightbox);
    } else {
      initLightbox();
    }
  })();
</script>
<script defer src="{{ '/assets/js/site-admin.js' | relative_url }}"></script>
