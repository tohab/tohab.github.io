---
# Unpublished after the January 1, 2027 room was filled. Keep this file as the
# reusable listing template. To republish a future search: remove `published: false`
# here and on `_pages/rcg-apply.html`, and drop the `assets/rcg/` exclude in
# `_config.yml`. Preview locally with `bin/serve --unpublished`.
published: false
layout: default
permalink: /rcg/
title: "Red Cedar Grove: room for rent in Berkeley"
description: "A private upstairs room in a 5 bed / 2 bath Berkeley house near University Ave. $940/month, available January 1, 2027."
# Preview image when the link is shared (texts, Facebook, Slack).
og_image: /assets/rcg/room/share.jpg
nav: false
sitemap: false
# Apply button target; /rcg-apply/ redirects to the Google Form (_pages/rcg-apply.html).
apply_url: "/rcg-apply/"
# Link to the Google Drive folder of house photos. Leave empty to hide the "More photos" button.
photos_url: "https://drive.google.com/drive/folders/1lWA5JBDwKB7LRrNTJVRGm15khwRJGwsE"
full_width: true
---
<style>
.rcg-house-page{--rcg-ink:#2e2723;--rcg-muted:#6a5d52;--rcg-paper:#fffaf2;--rcg-line:#e8d7bd;--rcg-accent:#b4532a;--rcg-bg:#fffaf2;--rcg-stage:#f6e3cf;color:var(--rcg-ink);max-width:1320px;margin:0 auto 3rem;line-height:1.5}
.rcg-house-page *{box-sizing:border-box}.rcg-house-page [hidden]{display:none!important}
/* Buttons match the page: warm paper, softly rounded corners, terracotta when active. */
.bk-model button,.bk-model select,.bk-model input{font:inherit}.bk-model button,.bk-model select{color:var(--rcg-ink);border:1px solid var(--rcg-line);background:var(--rcg-paper);border-radius:6px;padding:8px 13px;cursor:pointer;min-height:40px}.bk-model button:hover{background:#f6e7d3}.bk-model button:focus-visible,.bk-model select:focus-visible,.bk-model input:focus-visible{outline:2px solid var(--rcg-accent);outline-offset:2px}.bk-model button:disabled{opacity:.6;cursor:wait}
.rcg-house-page .house-tour{background:var(--rcg-accent);color:#fffaf2;border-color:var(--rcg-accent)}.rcg-house-page .house-tour:hover{background:#93401d}
.house-header{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:0 0 14px;border-bottom:1px solid var(--rcg-line)}.house-eyebrow{font-size:.85rem!important;color:var(--rcg-accent);margin:0 0 4px;text-transform:uppercase;letter-spacing:.16em}.house-header h2{font-size:clamp(1.5rem,3vw,2rem);font-weight:400;color:var(--rcg-ink);margin:0}.house-subtitle{font-size:.95rem;margin:6px 0 0;color:var(--rcg-muted)}
.house-tools{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;padding:12px 0;border-bottom:1px solid var(--rcg-line)}.house-modes{display:flex;gap:6px;flex-wrap:wrap}.house-modes button{font-size:.95rem;padding:6px 11px;min-height:36px}.house-modes button[aria-pressed=true]{background:var(--rcg-accent);color:#fffaf2;border-color:var(--rcg-accent)}.house-filters{display:flex;align-items:center;gap:12px;flex-wrap:wrap;font-size:.95rem}.house-filters label{display:flex;gap:6px;align-items:center;margin:0}.house-filters select{font-size:.95rem;padding:6px 8px;min-height:36px}.house-filters input{accent-color:var(--rcg-accent);width:15px;height:15px}
.house-layout{display:grid;grid-template-columns:minmax(0,1fr) 285px;border-bottom:1px solid var(--rcg-line)}.house-stage{position:relative;min-width:0;height:590px;overflow:hidden;background:var(--rcg-stage);border:1px solid var(--rcg-line);border-radius:8px;margin:14px 0}.house-canvas{width:100%;height:100%}.house-canvas canvas{display:block;width:100%;height:100%;touch-action:none}.house-canvas>img{width:100%;height:100%;object-fit:contain}.house-info{padding:14px 0 20px 22px;min-width:0}.house-info>label{font-size:.95rem;display:block;margin-bottom:6px;color:var(--rcg-muted)}.house-info>select{width:100%;font-size:.95rem;padding:8px 7px}.house-info h3{font-size:1.4rem;font-weight:400;color:var(--rcg-ink);margin:22px 0 10px}.house-room-note{font-size:.95rem;color:var(--rcg-muted);margin:0}.house-route{margin:20px 0}.house-tour{width:100%;font-size:.95rem!important}.house-tour-nav{display:flex;align-items:center;justify-content:space-between;gap:5px}.house-tour-nav button{font-size:.95rem;padding:6px 10px}.house-tour-position{font-size:.95rem;color:var(--rcg-muted);white-space:nowrap}.house-reference-grid{display:flex;flex-wrap:wrap;gap:8px}.house-reference-grid button{width:calc(50% - 4px);padding:0;position:relative;border:0;overflow:hidden;border-radius:6px;min-height:60px}.house-reference-grid button:hover{background:none;opacity:.85}.house-reference-grid img{width:100%;height:78px;object-fit:cover;display:block}.house-reference-grid span{position:absolute;left:0;bottom:0;color:#fff;background:#000000a8;font-size:.7rem;padding:1px 5px}.house-notes{margin-top:24px;border-top:1px solid var(--rcg-line);padding-top:15px;font-size:.95rem;color:var(--rcg-muted)}.house-notes summary{cursor:pointer;color:var(--rcg-accent)}.house-notes p{margin:10px 0}.house-notes button{font-size:.95rem;padding:6px 9px}.house-performance{display:block;margin-top:12px;font-size:.7rem}.house-assumption{font-size:.95rem;color:var(--rcg-muted);font-style:italic}.house-gesture{position:absolute;bottom:12px;left:15px;right:15px;font-size:.85rem;color:#000;background:#fffaf2e6;border:1px solid #e8d7bd;border-radius:5px;padding:5px 9px;margin:0;pointer-events:none;max-width:355px}.house-view-badge{position:absolute;left:15px;top:15px;background:#fffaf2;color:#b4532a;font-size:.85rem;text-transform:uppercase;letter-spacing:.08em;padding:3px 9px;border:1px solid #e8d7bd;border-radius:5px}.house-loading{position:absolute;inset:0;display:grid;place-items:center;color:var(--rcg-ink);background:var(--rcg-stage);font-size:.95rem;padding:24px;text-align:center}.house-loading.house-fallback{inset:auto 15px 55px;background:#fffaf2e6;border:1px solid #e8d7bd;border-radius:6px;font-size:.95rem}.house-labels{position:absolute;inset:0;pointer-events:none}.house-room-label{position:absolute;transform:translate(-50%,-50%);pointer-events:auto;font-size:.7rem!important;padding:3px 7px!important;min-height:26px!important;border-radius:5px!important;border-color:#e8d7bd!important;color:#2e2723!important;background:#fffaf2f0!important;max-width:160px}.house-room-label:hover{background:#f6e7d3!important}.house-room-label.is-selected{border-color:#b4532a!important;color:#b4532a!important;font-weight:600}
.rcg-dialog{box-sizing:border-box;width:min(1080px,calc(100% - 20px));max-width:calc(100% - 20px);max-height:95dvh;margin:auto;padding:16px;border:0;border-radius:8px;background:#fbf3e6;color:#2e2723;font-family:"EB Garamond",Georgia,serif}.rcg-dialog::backdrop{background:#2a1608e0}
.rcg-dialog[open]{animation:rcg-pop .45s cubic-bezier(.22,.61,.36,1)}.rcg-dialog[open]::backdrop{animation:rcg-dim .45s ease}
@keyframes rcg-pop{from{opacity:0;transform:translateY(12px) scale(.98)}to{opacity:1;transform:none}}@keyframes rcg-dim{from{opacity:0}to{opacity:1}}
#rcg-large{transition:opacity .3s ease}.rcg-dialog:not([open]){display:none}.rcg-dialog header,.rcg-dialog footer{display:flex;gap:12px;align-items:center;justify-content:space-between}.rcg-dialog header p{margin:0;font-size:.95rem;min-width:0;overflow-wrap:anywhere}.rcg-dialog header button{flex-shrink:0}.rcg-dialog img{display:block;max-width:100%;height:auto;max-height:72dvh;object-fit:contain;margin:14px auto}.rcg-dialog button{border:1px solid #e8d7bd;background:#fffaf2;color:inherit;border-radius:6px;padding:7px 13px;font:inherit;cursor:pointer}.rcg-dialog button:hover{background:#f6e7d3}.rcg-dialog footer span{font-size:.95rem;color:#6a5d52}
@media(max-width:900px){.house-layout{grid-template-columns:minmax(0,1fr) 245px}.house-info{padding:14px 0 20px 16px}.house-stage{height:540px}.house-photo-refs img{height:65px}}
@media(max-width:650px){.house-header{gap:10px}.house-header h2{font-size:1.45rem}.house-reset{font-size:.85rem!important;padding:6px!important;white-space:nowrap}.house-layout{grid-template-columns:1fr}.house-stage{height:min(62vh,500px);min-height:340px}.house-info{padding:4px 0 18px}.house-info h3{margin-top:16px}.house-modes{width:100%}.house-modes button{flex:1;padding:6px 9px;font-size:.95rem}.house-filters{gap:14px}.house-tools{gap:10px}.house-reference-grid button{width:84px}.house-reference-grid img{height:65px}.house-notes{margin-top:18px}.house-gesture{font-size:.65rem;max-width:290px;left:10px;bottom:10px}.house-room-label{font-size:.6rem!important;max-width:120px;padding:3px 5px!important;min-height:24px!important}.rcg-dialog{padding:10px}.rcg-dialog header p{font-size:.95rem}.rcg-dialog button{font-size:.95rem}}
@media(prefers-reduced-motion:reduce){.rcg-house-page *{scroll-behavior:auto}.rcg-dialog[open],.rcg-dialog[open]::backdrop{animation:none}}
</style>
<div class="rcg-house-page">
  {% include rcg_recruitment.html %}
</div>
<script type="module">
// Fade sections in as they arrive, and highlight the current section in the contents bar.
{const reveal=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('is-in');reveal.unobserve(e.target);}}),{rootMargin:'0px 0px -8% 0px'});document.querySelectorAll('.bk-reveal').forEach(el=>reveal.observe(el));
 const links=[...document.querySelectorAll('.bk-nav a')],spy=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle('is-here',a.hash==='#'+e.target.id));}),{rootMargin:'-45% 0px -50% 0px'});links.forEach(a=>{const s=document.querySelector(a.hash);if(s)spy.observe(s);});}
</script>
{% comment %}
3D tour, switched off along with its section in _includes/rcg_recruitment.html (see the note there).
<script type="module">
const VIEWER='/assets/rcg/viewer.min.js?v=peach1',PUBLIC_MODEL='/assets/rcg/house-plan.json';
const $=id=>document.getElementById(id),bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const pngUrls=obj=>Object.fromEntries(Object.entries(obj||{}).map(([level,b64])=>[level,URL.createObjectURL(new Blob([bytes(b64)],{type:'image/png'}))]));
new IntersectionObserver(async(entries,observer)=>{if(!entries.some(e=>e.isIntersecting))return;observer.disconnect();
 try{const r=await fetch(PUBLIC_MODEL);if(!r.ok)throw new Error('No public house plan');const d=await r.json();const module=await import(VIEWER);
  module.mountHouse($('rcg-house'),d.house,[],{fallbackUrls:pngUrls(d.fallbackPlans)});$('rcg-model-wait').hidden=true;}
 catch(e){$('rcg-model-msg').textContent='The 3D model could not load in this browser.';console.error('RCG viewer:',e.message);}
},{rootMargin:'600px 0px'}).observe($('model'));
</script>
{% endcomment %}
