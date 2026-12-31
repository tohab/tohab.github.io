---
layout: resume
permalink: /resume/
title: Résumé
description: A focused snapshot of my recent experience and projects.
nav: false
---

{% comment %}Content lives in _includes/resume_content.md. After changing it, run bin/resume-pdf.{% endcomment %}
{% capture resume %}{% include resume_content.md %}{% endcapture %}
{{ resume | markdownify }}
