---
layout: page
permalink: /curriculum/
title: CV
nav: true
nav_order: 3
description: Academic positions, education, editorial leadership, and European Commission evaluation activities.
---

{% assign cv = site.data.cv.cv %}

<div class="cc-intro-links">
  <span><strong>{{ cv.name }}</strong> · {{ cv.label }}</span>
  <span>{{ cv.location }}</span>
  <span>{% al_email_protect_link cv.email %}</span>
</div>

## Academic Positions

<div class="cc-list">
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

<div class="cc-list">
  {% for item in cv.sections.Education %}
  <div class="cc-row">
    <div class="cc-date">{{ item.start_date }}</div>
    <div class="cc-row-body">
      <h3>{{ item.studyType }}</h3>
      <p><strong>{{ item.institution }}</strong>{% if item.location %} · {{ item.location }}{% endif %}</p>
      {% if item.area %}<p>{{ item.area }}</p>{% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Editorial & Institutional Service

<div class="cc-list">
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
      <h3>{{ item.position }}</h3>
      <p><strong>{{ item.company }}</strong></p>
      {% if item.summary %}<p>{{ item.summary }}</p>{% endif %}
    </div>
  </div>
  {% endfor %}
</div>

## Research Interests & Languages

<div class="cc-grid-2">
  <div class="cc-card cc-card-subtle">
    <h3>Research Areas</h3>
    {% for item in cv.sections.Interests %}
    <p><strong>{{ item.name }}:</strong> {{ item.keywords }}</p>
    {% endfor %}
  </div>
  <div class="cc-card cc-card-subtle">
    <h3>Languages & Affiliation</h3>
    {% for lang in cv.sections.Languages %}
    <p><strong>{{ lang.name }}:</strong> {{ lang.summary }}</p>
    {% endfor %}
    <p class="mt-2">{{ cv.address.street }}, {{ cv.address.postalCode }} {{ cv.address.city }}, France</p>
  </div>
</div>
