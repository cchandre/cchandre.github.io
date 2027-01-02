---
layout: page
permalink: /curriculum/
title: CV
nav: true
nav_order: 1
---

{% assign cv = site.data.cv.cv %}

<div class="cc-cv-topbar">
  <div class="cc-intro-links">
    <span><strong>{{ cv.name }}</strong> · {{ cv.label }}</span>
    <span>{{ cv.address.street }}, {{ cv.address.postalCode }} {{ cv.address.city }}, France</span>
    <span>{% al_email_protect_link cv.email %}</span>
  </div>
  <button type="button" class="cc-btn cc-btn-outline cc-no-print" onclick="window.print()">
    <i class="fa-solid fa-print"></i> Print / Save PDF
  </button>
</div>

## Academic Positions

<div class="cc-list cc-list-cv">
  {% for item in cv.sections.Experience %}
  <div class="cc-row">
    <div class="cc-date">
      {% if item.start_date == item.end_date %}
        {{ item.start_date }}
      {% else %}
        {{ item.start_date }}–{{ item.end_date }}
      {% endif %}
    </div>
    <div class="cc-row-body">
      <h3>{{ item.position }}</h3>
      <p><strong>{{ item.company }}</strong>{% if item.location %} · {{ item.location }}{% endif %}</p>
      {% if item.summary %}<p>{{ item.summary }}</p>{% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Education & Diplomas

<div class="cc-list cc-list-cv">
  {% for item in cv.sections.Education %}
  <div class="cc-row">
    <div class="cc-date">{{ item.start_date }}</div>
    <div class="cc-row-body">
      <h3>{{ item.studyType }}</h3>
      {% if item.studyType contains 'Normale Supérieure' %}
        <p>{% if item.area %}<strong>{{ item.area }}</strong>{% endif %}{% if item.location %} · {{ item.location }}{% endif %}</p>
      {% else %}
        <p><strong>{{ item.institution }}</strong>{% if item.location %} · {{ item.location }}{% endif %}</p>
        {% if item.area %}<p>{{ item.area }}</p>{% endif %}
      {% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Editorial & Institutional Service

<div class="cc-list cc-list-cv">
  {% for item in cv.sections['Editorial and Institutional Service'] %}
  <div class="cc-row">
    <div class="cc-date">
      {% if item.end_date == 'present' %}
        since {{ item.start_date }}
      {% else %}
        {{ item.start_date }}–{{ item.end_date }}
      {% endif %}
    </div>
    <div class="cc-row-body">
      <h3>{{ item.company }}</h3>
      <p><strong>{{ item.position }}</strong></p>
      {% if item.summary %}<p>{{ item.summary }}</p>{% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Research Interests

<div class="cc-grid-3">
  {% for item in cv.sections.Interests %}
  <div class="cc-card cc-card-subtle">
    <div class="cc-sw-head">
      {% if item.icon %}
      <img class="cc-sw-logo" src="{{ item.icon | relative_url }}" alt="" aria-hidden="true" width="40" height="40" loading="lazy">
      {% endif %}
      <h3>{{ item.name }}</h3>
    </div>
    <p>{{ item.keywords }}</p>
  </div>
  {% endfor %}
</div>
