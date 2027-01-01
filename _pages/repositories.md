---
layout: page
permalink: /repositories/
title: software
description: Open-source scientific packages, computational tools, and reproducible research repositories.
nav: true
nav_order: 6
---

## Featured Software

- **[pyHamSys](https://github.com/cchandre/pyhamsys)** ([PyPI](https://pypi.org/project/pyhamsys/)) — Python library for modeling, analyzing, and simulating Hamiltonian systems with symplectic-split integrators (`pip install pyhamsys`).
- **[PyPOLAR](https://github.com/cchandre/Polarimetry)** ([Website](https://www.fresnel.fr/polarimetry/)) — Python desktop application for analyzing polarization-resolved microscopy data (1PF, 2PF, SHG, CARS, SRS, 4POLAR 3D) to measure molecular orientation and order in biological samples.
- **[QMol-grid](https://doi.org/10.1016/j.softx.2024.101968)** — MATLAB package (with François Mauger) for quantum-mechanical simulations in atomic and molecular systems (*SoftwareX* **28**, 101968, 2024).

---

{% if site.data.repositories.github_users %}

## GitHub Profile

<div class="repositories d-flex flex-wrap flex-md-row flex-column justify-content-between align-items-center">
  {% for user in site.data.repositories.github_users %}
    {% include repository/repo_user.liquid username=user %}
  {% endfor %}
</div>

---

{% endif %}

{% if site.data.repositories.github_repos %}

## GitHub Repositories

<div class="repositories d-flex flex-wrap flex-md-row flex-column justify-content-between align-items-center">
  {% for repo in site.data.repositories.github_repos %}
    {% include repository/repo.liquid repository=repo %}
  {% endfor %}
</div>
{% endif %}
