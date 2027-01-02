---
layout: page
permalink: /notebook-articles/
title: Notebooks
description: Interactive, reproducible scientific publishing through computational notebook articles.
nav: true
nav_order: 5
---

> *"Scientific methods evolve now at the speed of software (...). And yet the basic means of communicating scientific results hasn't changed for 400 years."*
> — James Somers, *The Atlantic*, April 2018

## Viewpoint on Notebook Articles

Open Science, Reproducible Research, and FAIR data principles invite us to rethink how scientific results are communicated. A **notebook article** combines three cell types inside a single executable document:

<div class="cc-grid-3">
  <div class="cc-card cc-card-subtle">
    <h3>1. Markdown</h3>
    <p>Formatted narrative text and $\LaTeX$ equations presenting the theory, motivation, and conclusions.</p>
  </div>
  <div class="cc-card cc-card-subtle">
    <h3>2. Code</h3>
    <p>Transparent, reusable scripts implementing the exact numerical experiments behind the paper.</p>
  </div>
  <div class="cc-card cc-card-subtle">
    <h3>3. Output</h3>
    <p>Figures and numerical tables reproduced directly by the reader in the browser via cloud computing.</p>
  </div>
</div>

At first glance, a notebook article reads like a standard journal paper—title, abstract, equations, figures, and references—while letting any reader execute, verify, and adapt the underlying methods without local installation.

<p>
  <a class="cc-btn" href="https://doi.org/10.1016/j.cnsns.2021.105753" target="_blank" rel="noopener noreferrer">Read Viewpoint (CNSNS 2021)</a>
  <a class="cc-btn cc-btn-outline" href="https://github.com/cchandre/Notebook-Article/discussions" target="_blank" rel="noopener noreferrer">Share Your Views</a>
</p>

## Interactive Demo: Transition to Hamiltonian Chaos

In the spirit of interactive publishing, adjust the perturbation parameter $K$ below to compute the **Chirikov standard map** Poincaré section live in your browser:

$$p_{n+1} = p_n + \frac{K}{2\pi}\sin(2\pi x_n) \pmod 1, \qquad x_{n+1} = x_n + p_{n+1} \pmod 1$$

The trajectory highlighted in **PyPOLAR orange** tracks the orbit starting at the golden-mean frequency, whose invariant KAM torus breaks up at $K_c \approx 0.9716$.

<div class="cc-interactive-box">
  <div class="cc-interactive-controls">
    <label for="kam-k-slider" class="cc-mono">K = <span id="kam-k-val">0.85</span></label>
    <input type="range" id="kam-k-slider" class="cc-slider" min="0" max="1.6" step="0.01" value="0.85">
    <div class="cc-preset-row">
      <button type="button" class="cc-decade-btn" data-k="0.00">Integrable (0.00)</button>
      <button type="button" class="cc-decade-btn" data-k="0.60">Mixed (0.60)</button>
      <button type="button" class="cc-decade-btn" data-k="0.97">Critical (0.97)</button>
      <button type="button" class="cc-decade-btn" data-k="1.40">Chaos (1.40)</button>
    </div>
  </div>
  <canvas id="kam-canvas" width="760" height="360" aria-label="Interactive Chirikov standard map phase space"></canvas>
</div>

<script>
  (function () {
    const canvas = document.getElementById("kam-canvas");
    const slider = document.getElementById("kam-k-slider");
    const valEl = document.getElementById("kam-k-val");
    if (!canvas || !slider) return;
    const ctx = canvas.getContext("2d");

    const TWO_PI = 2 * Math.PI;
    const seeds = [];
    for (let i = 1; i <= 18; i++) {
      seeds.push([0.0, i / 19]);
      seeds.push([0.5, i / 19]);
    }

    function draw(K) {
      const w = canvas.width;
      const h = canvas.height;
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      const bg = dark ? "#17171b" : "#fafafa";
      const border = dark ? "#27272c" : "#e4e4e7";
      const dotColor = dark ? "rgba(212, 212, 216, 0.55)" : "rgba(39, 39, 42, 0.52)";
      const orange = "#ff7f4f";

      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, w, h);

      ctx.strokeStyle = border;
      ctx.lineWidth = 1;
      ctx.strokeRect(0.5, 0.5, w - 1, h - 1);

      ctx.fillStyle = dotColor;
      const kScale = K / TWO_PI;
      for (let s = 0; s < seeds.length; s++) {
        let x = seeds[s][0];
        let p = seeds[s][1];
        for (let n = 0; n < 360; n++) {
          p = (p + kScale * Math.sin(TWO_PI * x)) % 1;
          if (p < 0) p += 1;
          x = (x + p) % 1;
          if (x < 0) x += 1;
          ctx.fillRect(x * w, (1 - p) * h, 1.5, 1.5);
        }
      }

      // Highlight golden-mean orbit in PyPOLAR orange
      ctx.fillStyle = orange;
      let gx = 0.0;
      let gp = 0.61803398875;
      for (let n = 0; n < 1200; n++) {
        gp = (gp + kScale * Math.sin(TWO_PI * gx)) % 1;
        if (gp < 0) gp += 1;
        gx = (gx + gp) % 1;
        if (gx < 0) gx += 1;
        ctx.fillRect(gx * w - 0.9, (1 - gp) * h - 0.9, 2.2, 2.2);
      }
    }

    function update(val) {
      const K = parseFloat(val);
      valEl.textContent = K.toFixed(2);
      slider.value = K.toFixed(2);
      draw(K);
    }

    slider.addEventListener("input", function (e) { update(e.target.value); });
    document.querySelectorAll("[data-k]").forEach(function (btn) {
      btn.addEventListener("click", function () { update(btn.dataset.k); });
    });

    const obs = new MutationObserver(function () { draw(parseFloat(slider.value)); });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

    update(slider.value);
  })();
</script>

## Example Notebook Article

<div class="cc-card">
  <h3>Strong field double ionization: The phase space perspective</h3>
  <p>Executable companion notebook by C. Chandre and J. Dubois reproducing the original article by F. Mauger, C. Chandre, and T. Uzer, <a href="https://doi.org/10.1103/PhysRevLett.102.173002"><em>Physical Review Letters</em> <strong>102</strong>, 173002 (2009)</a>.</p>
  <div class="cc-card-meta">
    <a class="cc-btn" href="https://colab.research.google.com/github/cchandre/Notebook-Article/blob/master/Notebook_Article.ipynb" target="_blank" rel="noopener noreferrer">Run in Google Colab</a>
    <a href="https://github.com/cchandre/Notebook-Article" target="_blank" rel="noopener noreferrer">github.com/cchandre/Notebook-Article →</a>
  </div>
</div>

## Ecosystem Links

<div class="cc-intro-links">
  <a href="https://jupyter.org/" target="_blank" rel="noopener noreferrer">Jupyter</a>
  <a href="https://colab.research.google.com/" target="_blank" rel="noopener noreferrer">Google Colab</a>
  <a href="https://mybinder.org/" target="_blank" rel="noopener noreferrer">mybinder.org</a>
  <a href="https://binderhub.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">BinderHub</a>
  <a href="https://github.com/" target="_blank" rel="noopener noreferrer">GitHub</a>
  <a href="https://cloud.google.com/" target="_blank" rel="noopener noreferrer">Google Cloud</a>
</div>
