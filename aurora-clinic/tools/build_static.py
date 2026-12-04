"""Gerador estático alternativo.

Por que existe: este ambiente bloqueia binários nativos (esbuild/rolldown/satteri/
sharp), então `npm run build` (Astro) não roda aqui. Em qualquer máquina normal,
use `npm run build` — é o caminho canônico. Aqui este script produz o mesmo site
em dist/ a partir dos MESMOS content.json, CSS e main.js, sem bundler.

Uso: python tools/build_static.py
"""
from pathlib import Path
from html import escape as esc
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)

clinic, hero, theme = C["clinic"], C["hero"], C["theme"]
card = C["stats"]["heroCard"]


def wa(message=None):
    text = message or clinic["whatsappMessage"]
    from urllib.parse import quote
    return f'https://wa.me/{clinic["whatsapp"]}?text={quote(text)}'


def track(el="a", extra=""):
    return f'data-track="whatsapp_click" {extra}'


def seal(text, href, label, cls=""):
    sid = "seal-a" if "final" not in cls else "seal-b"
    visible = " ".join(text.split())
    return f'''<a class="seal {cls}" href="{href}" aria-label="{esc(visible)}" title="{esc(label)}" data-seal data-magnetic data-cursor>
      <svg class="seal-ring" viewBox="0 0 200 200" aria-hidden="true">
        <defs><path id="{sid}" d="M100,100 m-76,0 a76,76 0 1,1 152,0 a76,76 0 1,1 -152,0"/></defs>
        <text><textPath href="#{sid}">{esc(text)}</textPath></text>
      </svg>
      <span class="seal-arrow" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12h13M12 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
    </a>'''


def header():
    nav = "".join(f'<a href="{i["href"]}">{esc(i["label"])}</a>' for i in C["nav"])
    return f'''<header class="site-header" id="site-header">
      <a class="logo" href="#inicio" aria-label="{esc(clinic["name"])} — voltar ao início">
        <svg viewBox="0 0 32 32" aria-hidden="true">
          <path d="M4 22c2-10 24-10 24 0" fill="none" stroke="var(--primary)" stroke-width="2.6" stroke-linecap="round"/>
          <path d="M16 5c-4 0-6 3-6 7 0 3 1 5 2 7 .7 1.6 1 3 1 5 0 1.4 1 2 3 2s3-.6 3-2c0-2 .3-3.4 1-5 1-2 2-4 2-7 0-4-2-7-6-7z" fill="var(--primary)" opacity=".92"/>
          <circle cx="16" cy="11" r="2.4" fill="var(--lime)"/>
        </svg><span>{esc(clinic["shortName"])}</span>
      </a>
      <nav class="nav" aria-label="Navegação principal">{nav}</nav>
      <a class="btn btn--cta header-cta" href="{wa()}" data-track="whatsapp_click" data-magnetic data-cursor>
        {esc(C["headerCta"])}<span class="header-arrow" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M3 8h9M8 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      </a>
    </header>'''


def render_hero():
    lines = "".join(
        f'<span class="line-mask"><span class="{"hero-line hero-line--accent" if i == hero["accentLine"] else "hero-line"}" data-hero-line>{esc(line)}</span></span>'
        for i, line in enumerate(hero["lines"])
    )
    avatars = "".join(
        f'<img src="/images/avatars/avatar-{n}.svg" alt="" aria-hidden="true" width="48" height="48" loading="eager" decoding="sync" fetchpriority="high">'
        for n in (1, 2, 3)
    )
    layers_spec = [
        ("shadow", "", ""), ("scaffold", "", ""),
        ("tooth", "Dente-monumento sendo restaurado por uma mini-equipe", "tooth-img"),
        ("worker-1", "", ""), ("worker-2", "", ""), ("worker-3", "", ""),
        ("tools", "", "tools-img"), ("particles", "", ""),
    ]
    layers = "".join(
        f'<div class="scene-layer layer-{name}" data-layer="{name}"><img src="/images/hero/{name}.svg" alt="{esc(alt)}" aria-hidden="{"false" if alt else "true"}" width="700" height="700" class="{cls}" loading="{"eager" if name == "tooth" else "lazy"}" decoding="async" {"fetchpriority=\"high\"" if name == "tooth" else ""}></div>'
        for name, alt, cls in layers_spec
    )
    particles = [
        (22, 24, 7, 0.2, 6.2, "#E6F55A"), (68, 18, 5, 1.4, 5.4, "#6BA3DC"),
        (81, 42, 6, 2.1, 7.1, "#E6F55A"), (16, 56, 5, 0.9, 6.6, "#6BA3DC"),
        (59, 68, 8, 1.8, 5.8, "#E6F55A"), (35, 79, 5, 3.2, 6.9, "#FFFFFF"),
        (91, 72, 6, 2.6, 5.2, "#6BA3DC"), (47, 12, 4, 4.1, 7.4, "#E6F55A"),
        (9, 38, 4, 3.7, 5.6, "#6BA3DC"), (74, 88, 5, 0.5, 6.1, "#E6F55A"),
    ]
    dots = "".join(
        f'<span class="particle" style="--x:{x}%;--y:{y}%;--size:{s}px;--delay:{d}s;--dur:{u}s;--particle-color:{col};--drift:{s}px"></span>'
        for x, y, s, d, u, col in particles
    )
    show = card["verified"]
    number = f'data-count="{card["value"]}" data-suffix="{esc(card["suffix"])}">0{esc(card["suffix"])}' if show else f'>{esc(card["fallbackValue"])}'
    label = card["label"] if show else card["fallbackLabel"]

    if theme == "bold":
        scene = f'''<div class="hero-scene" data-scene data-tooth-parallax>
          <div class="scene-inner" data-scene-inner>
            {layers}
            <div class="layer-particles" data-layer="particles" aria-hidden="true">{dots}</div>
            <div class="stat-blob" data-blob>
              <svg viewBox="0 0 200 200" aria-hidden="true"><path d="M100 8c30-2 46 18 62 38 17 21 32 46 27 72-5 25-29 49-55 62-25 13-55 15-77 1C35 166 17 137 14 108 11 79 24 48 45 29 61 15 78 9 100 8Z"/></svg>
              <div class="stat-content"><span class="stat-number" {number}</span><span class="stat-label">{esc(label)}</span></div>
            </div>
            {seal(hero["sealText"], wa(), f'{clinic["name"]} — {hero["cta"]}')}
          </div>
          <div class="hero-fold-extra"><img class="happy-person" src="{hero["happyPerson"]}" alt="Pessoa sorrindo — imagem ilustrativa" width="300" height="360" loading="eager" decoding="sync" fetchpriority="high" data-happy></div>
        </div>'''
    else:
        scene = f'''<div class="hero-scene" data-scene>
          <div class="hero-calm-media" data-calm-media><img src="/images/hero/clinic-interior.svg" alt="Interior da clínica — imagem ilustrativa" width="1200" height="800" loading="eager" decoding="sync" fetchpriority="high"></div>
          <span class="hero-calm-caption">{esc(hero["note"])}</span>
        </div>'''

    return f'''<section class="hero" id="inicio" aria-labelledby="hero-title">
      <div class="wrap"><div class="grid-12 hero-grid" data-hero-root>
        <div class="hero-copy">
          <p class="eyebrow hero-eyebrow" data-hero="eyebrow">{esc(hero["eyebrow"])}</p>
          <h1 class="hero-title" id="hero-title">{lines}</h1>
          <p class="hero-sub" data-hero="sub">{esc(hero["subtitle"])}</p>
          <div class="hero-actions" data-hero="actions">
            <a class="btn btn--cta btn--lg" href="{wa()}" data-magnetic data-track="whatsapp_click" data-cursor>{esc(hero["cta"])}
              <svg class="btn__icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
            <div class="social-proof"><div class="avatars" aria-hidden="true">{avatars}</div><span class="badge">{esc(hero["badge"])}</span></div>
          </div>
        </div>
        {scene}
      </div></div>
    </section>'''


def trust():
    items = [i for i in C["trust"]["items"] if i["verified"]]
    def run(hidden=False):
        row = f'<span class="trust-band__label">{esc(clinic["name"])}</span>' + "".join(
            f'<span class="trust-item">{esc(i["text"])}</span>' for i in items
        )
        return f'<div class="trust-track" data-marquee {"aria-hidden=\"true\"" if hidden else ""}>{row}</div>'
    return f'<section class="trust" aria-label="Sinais de confiança"><div class="trust-band">{run()}{run(True)}</div></section>'


def treatments():
    t = C["treatments"]
    cards = []
    for i, item in enumerate(t["items"], 1):
        msg = f'Olá! Tenho interesse em {item["name"]} na {clinic["name"]}. Podem me ajudar a agendar?'
        cards.append(f'''<article class="treat-card" data-treat-card style="z-index:{i}">
          <div><span class="treat-index">{item["number"]} / {len(t["items"]):02d}</span>
            <h3 class="treat-name">{esc(item["name"])}</h3><p class="treat-text">{esc(item["text"])}</p>
            <a class="treat-link" href="{wa(msg)}" data-track="whatsapp_click" data-cursor>Agendar este tratamento
              <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
          </div>
          <div class="treat-visual"><img src="{item["object"]}" alt="{esc(item["alt"])}" width="300" height="300" loading="lazy" decoding="async"></div>
        </article>''')
    return f'''<section class="treatments section" id="tratamentos" aria-labelledby="treatments-title" data-section="treatments">
      <div class="wrap"><div class="section-head" data-reveal><span class="eyebrow">{esc(t["eyebrow"])}</span>
        <h2 class="section-title" id="treatments-title">{esc(t["title"])}</h2><p class="section-lead">{esc(t["description"])}</p></div>
        <div class="treat-stack" data-treat-stack>{"".join(cards)}</div>
      </div></section>'''


def before_after():
    b = C["beforeAfter"]
    return f'''<section class="section" id="antes-depois" aria-labelledby="ba-title">
      <div class="wrap"><div class="section-head" data-reveal><span class="eyebrow">{esc(b["eyebrow"])}</span>
        <h2 class="section-title" id="ba-title">{esc(b["title"])}</h2></div>
        <div class="ba-frame" data-ba>
          <img src="{b["before"]}" alt="{esc(b["beforeAlt"])}" width="1200" height="675" loading="lazy" decoding="async">
          <img class="ba-after" src="{b["after"]}" alt="{esc(b["afterAlt"])}" width="1200" height="675" loading="lazy" decoding="async">
          <span class="ba-tag ba-tag--before" aria-hidden="true">Antes</span><span class="ba-tag ba-tag--after" aria-hidden="true">Depois</span>
          <span class="ba-line" aria-hidden="true"></span>
          <span class="ba-handle" aria-hidden="true"><svg viewBox="0 0 26 26"><path d="M10 8L5 13l5 5M16 8l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
          <label class="sr-only" for="ba-range">{esc(b["handleLabel"])}</label>
          <input class="ba-range" id="ba-range" type="range" min="0" max="100" value="50" aria-label="{esc(b["handleLabel"])}">
        </div><p class="ba-note">{esc(b["disclaimer"])}</p>
      </div></section>'''


def first_visit():
    f = C["firstVisit"]
    items = "".join(
        f'<article class="fv-item" data-fv-item data-index="{i}" aria-label="Passo {s["number"]}: {esc(s["title"])}">'
        f'<div class="fv-number" aria-hidden="true">{s["number"]}</div><div class="fv-copy"><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></div></article>'
        for i, s in enumerate(f["steps"])
    )
    dots = "".join(f'<span class="{"is-active" if i == 0 else ""}"></span>' for i in range(len(f["steps"])))
    return f'''<section class="first-visit" id="primeira-consulta" aria-labelledby="fv-title" data-first-visit>
      <div class="wrap"><div class="section-head" data-reveal><span class="eyebrow">{esc(f["eyebrow"])}</span>
        <h2 class="section-title" id="fv-title">{esc(f["title"])}</h2><p class="section-lead">{esc(f["description"])}</p></div>
        <div class="fv-stage" data-fv-stage>{items}</div><div class="fv-progress" aria-hidden="true" data-fv-progress>{dots}</div>
      </div></section>'''


def team():
    t = C["team"]
    cards = "".join(
        f'''<article class="team-card" data-reveal><div class="team-photo" data-team-photo>
        <img src="{p["photo"]}" alt="{esc(p["alt"])}" width="400" height="500" loading="lazy" decoding="async"></div>
        <h3 class="team-name">{esc(p["name"])}</h3><p class="team-role">{esc(p["role"])}</p><span class="team-cro">{esc(p["cro"])}</span></article>'''
        for p in t["items"]
    )
    return f'''<section class="section" id="equipe" aria-labelledby="team-title"><div class="wrap">
      <div class="section-head" data-reveal><span class="eyebrow">{esc(t["eyebrow"])}</span><h2 class="section-title" id="team-title">{esc(t["title"])}</h2></div>
      <div class="team-grid">{cards}</div><p class="ba-note">{esc(t["note"])}</p>
    </div></section>'''


def testimonials():
    t = C["testimonials"]
    cards = "".join(
        f'<blockquote class="ts-card"><p class="ts-quote">“{esc(i["quote"])}”</p><footer class="ts-person">{esc(i["name"])}<span class="ts-detail">{esc(i["detail"])}</span></footer></blockquote>'
        for i in t["items"]
    )
    return f'''<section class="section" id="depoimentos" aria-labelledby="ts-title"><div class="wrap">
      <div class="ts-head" data-reveal><div><span class="eyebrow">{esc(t["eyebrow"])}</span><h2 class="section-title" id="ts-title">{esc(t["title"])}</h2></div>
        <div class="ts-controls">
          <button class="ts-arrow" type="button" data-ts-prev aria-label="Depoimento anterior"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <button class="ts-arrow" type="button" data-ts-next aria-label="Próximo depoimento"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M8 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
        </div></div>
      <div class="ts-track" data-ts-track role="region" aria-label="Carrossel de depoimentos" tabindex="0">{cards}</div>
      <p class="ts-note">{esc(t["note"])}</p>
    </div></section>'''


def location():
    l, c = C["location"], clinic
    maps = "https://www.google.com/maps/search/?api=1&query=" + l["address"].replace(" ", "+")
    hours = "".join(f'<div class="loc-hour-row"><span>{esc(r["day"])}</span><span>{r["open"]} — {r["close"]}</span></div>' for r in c["hours"])
    payload = esc(json.dumps({"hours": c["hours"], "timezone": c["timezone"], "labels": l}, ensure_ascii=False))
    return f'''<section class="location" id="localizacao" aria-labelledby="loc-title"><div class="wrap"><div class="loc-grid">
      <div data-reveal><span class="eyebrow">{esc(l["eyebrow"])}</span><h2 class="section-title" id="loc-title">{esc(l["title"])}</h2>
        <p class="loc-address">{esc(l["address"])}</p>
        <a class="btn" href="{maps}" target="_blank" rel="noopener" data-track="map_open" data-cursor>{esc(l["howToGetThere"])}
          <svg class="btn__icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 16L16 4M7 4h9v9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <div class="loc-hours"><strong class="loc-status" data-open-status aria-live="polite">{esc(l["closedLabel"])}</strong>
          <p class="ba-note" data-open-detail></p><h3 class="sr-only">{esc(l["hoursTitle"])}</h3>{hours}</div>
      </div>
      <div class="map" data-reveal-left>
        <svg viewBox="0 0 600 480" role="img" aria-label="{esc(l["mapPinLabel"])}" preserveAspectRatio="xMidYMid slice">
          <rect width="600" height="480" fill="var(--surface)"/>
          <path d="M-20 120H620 M-20 260H620 M-20 390H620 M110 -20V500 M300 -20V500 M470 -20V500" stroke="var(--card)" stroke-width="26"/>
          <path d="M-20 120H620 M-20 260H620 M-20 390H620 M110 -20V500 M300 -20V500 M470 -20V500" stroke="var(--line)" stroke-width="2"/>
          <path d="M-30 470L200 300 360 350 640 180" stroke="var(--blue)" stroke-width="14" fill="none" opacity=".45"/>
          <rect x="120" y="140" width="150" height="94" rx="10" fill="var(--blue)" opacity=".16"/>
          <rect x="330" y="280" width="110" height="80" rx="10" fill="var(--lime)" opacity=".35"/>
          <circle cx="520" cy="90" r="46" fill="var(--blue)" opacity=".15"/>
          <text x="28" y="52" font-size="18" font-family="sans-serif" font-weight="700" fill="var(--muted)" opacity=".65">{esc(c["city"])}</text>
        </svg>
        <span class="map-pin" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z"/></svg></span>
      </div>
    </div></div>
    <script type="application/json" id="hours-data">{payload}</script>
  </section>'''


def final_cta():
    f, form = C["finalCta"], C["form"]
    options = "".join(f'<option value="{esc(i["name"])}">{esc(i["name"])}</option>' for i in C["treatments"]["items"])
    seal_html = seal(f["sealText"], wa(), f'{clinic["name"]} — {f["button"]}', "final-seal") if theme == "bold" else ""
    form_html = ""
    if form["active"]:
        form_html = f'''<form class="final-form" data-final-form data-reveal>
          <div><label for="ff-name">{esc(form["fields"][0])}</label><input id="ff-name" name="nome" type="text" placeholder="Seu nome" autocomplete="name" required></div>
          <div><label for="ff-phone">{esc(form["fields"][1])}</label><input id="ff-phone" name="telefone" type="tel" placeholder="(62) 9xxxx-xxxx" autocomplete="tel" required></div>
          <div><label for="ff-treatment">{esc(form["fields"][2])}</label><select id="ff-treatment" name="tratamento">{options}</select></div>
          <button class="btn btn--cta" type="submit" data-track="whatsapp_click" data-cursor>{esc(form["button"])}</button>
        </form>'''
    return f'''<section class="final-cta" id="agendar" aria-labelledby="final-title" data-final-cta>
      {seal_html}
      <div class="wrap" data-final-content>
        <span class="eyebrow" data-reveal>{esc(f["eyebrow"])}</span>
        <h2 class="final-title" id="final-title" data-reveal>{esc(f["title"])}</h2>
        <p class="final-text" data-reveal>{esc(f["text"])}</p>
        <a class="btn btn--cta btn--lg" href="{wa()}" data-track="whatsapp_click" data-magnetic data-cursor data-reveal>{esc(f["button"])}
          <svg class="btn__icon" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        {form_html}
      </div></section>'''


def footer():
    ft = C["footer"]
    nav = "".join(f'<a href="{i["href"]}">{esc(i["label"])}</a>' for i in C["nav"])
    return f'''<footer class="footer"><div class="wrap">
      <div class="footer-top"><div><a class="logo" href="#inicio" aria-label="{esc(clinic["name"])} — início">
        <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 22c2-10 24-10 24 0" fill="none" stroke="var(--primary)" stroke-width="2.6" stroke-linecap="round"/>
        <path d="M16 5c-4 0-6 3-6 7 0 3 1 5 2 7 .7 1.6 1 3 1 5 0 1.4 1 2 3 2s3-.6 3-2c0-2 .3-3.4 1-5 1-2 2-4 2-7 0-4-2-7-6-7z" fill="var(--primary)" opacity=".92"/>
        <circle cx="16" cy="11" r="2.4" fill="var(--lime)"/></svg><span>{esc(clinic["shortName"])}</span></a>
        <p class="ba-note">{esc(ft["legal"])}</p></div>
        <nav class="footer-links" aria-label="Links do rodapé">{nav}<a href="{clinic["instagram"]}" target="_blank" rel="noopener">Instagram</a><a href="{clinic["facebook"]}" target="_blank" rel="noopener">Facebook</a></nav>
      </div>
      <div class="footer-bottom"><span>{esc(ft["responsible"])}</span><span>{esc(ft["cnpj"])}</span><span>© 2026 {esc(ft["rights"])}</span></div>
    </div></footer>'''


def floating():
    wa_icon = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.15 1.6 5.95L0 24l6.3-1.66a11.86 11.86 0 0 0 5.75 1.46h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.43-8.43ZM12.05 21.56a9.9 9.9 0 0 1-5.04-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.88 9.88 0 0 1-1.52-5.27c0-5.47 4.45-9.92 9.92-9.92 2.65 0 5.14 1.03 7.01 2.9a9.86 9.86 0 0 1 2.9 7.01c0 5.47-4.45 9.91-9.93 9.91Zm5.44-7.42c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.34.22-.64.07-.3-.15-1.27-.47-2.42-1.49-.9-.8-1.5-1.78-1.67-2.08-.17-.3-.02-.46.13-.61.13-.13.3-.34.44-.51.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.48-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.01-1.04 2.47s1.06 2.86 1.21 3.06c.15.2 2.08 3.17 5.04 4.45.7.3 1.25.48 1.68.62.7.22 1.34.19 1.85.12.56-.08 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.25-.2-.55-.35Z"/></svg>'
    return f'<a class="floating-wa" id="floating-wa" href="{wa()}" aria-label="{esc(clinic["name"])}: agendar pelo WhatsApp" data-track="whatsapp_click" data-cursor>{wa_icon}</a>'


def token_overrides():
    values = C.get("tokens", {}).get(theme, {})
    if not values:
        return ""
    decls = "".join(
        f'{k if k.startswith("--") else "--" + k}:{v};' for k, v in values.items()
    )
    return f':root[data-theme="{theme}"]{{{decls}}}'


def css_bundle():
    parts = []
    for name in ("tokens.css", "base.css", "sections.css", "motion.css"):
        text = (ROOT / "src" / "styles" / name).read_text(encoding="utf-8")
        text = text.replace('@import "tailwindcss";', "")
        text = re.sub(r"@theme inline \{[\s\S]*?\n\}", "", text)
        parts.append(text)
    return "\n".join(parts) + "\n" + token_overrides()


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for folder in ("images", "fonts"):
        shutil.copytree(ROOT / "public" / folder, DIST / folder)
    shutil.copy2(ROOT / "public" / "favicon.svg", DIST / "favicon.svg")

    vendor = DIST / "vendor"
    vendor.mkdir()
    nm = ROOT / "node_modules"
    for src, dst in [
        (nm / "gsap" / "dist" / "gsap.min.js", "gsap.min.js"),
        (nm / "gsap" / "dist" / "ScrollTrigger.min.js", "ScrollTrigger.min.js"),
        (nm / "lenis" / "dist" / "lenis.min.js", "lenis.min.js"),
    ]:
        if src.exists():
            shutil.copy2(src, vendor / dst)

    assets = DIST / "assets"
    assets.mkdir()
    shutil.copy2(ROOT / "src" / "scripts" / "main.js", assets / "main.js")

    seo = C["seo"]
    canonical = "https://aurora.example/"
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "Dentist", "name": clinic["name"],
        "address": {"@type": "PostalAddress", "streetAddress": clinic["address"],
                    "addressLocality": clinic["city"], "addressRegion": clinic["uf"]},
        "telephone": clinic["phone"], "url": canonical,
    }, ensure_ascii=False)
    banner = f'<div class="demo-banner">{esc(C["demo"]["banner"])}</div>' if C["demo"]["active"] else ""

    html = f'''<!doctype html>
<html lang="pt-BR" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(seo["title"])}</title>
<meta name="description" content="{esc(seo["description"])}">
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(seo["title"])}">
<meta property="og:description" content="{esc(seo["description"])}"><meta property="og:image" content="{seo["ogImage"]}">
<meta name="theme-color" content="{"#2F6DB8" if theme == "bold" else "#0E3B3A"}">
<link rel="preload" href="/fonts/inter-tight-latin.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.classList.add('js');</script>
<script type="application/ld+json">{ld}</script>
<style>{css_bundle()}</style>
</head>
<body>
{banner}
<div class="site-shell">
{header()}
<main id="conteudo">
{render_hero()}
{trust()}
{treatments()}
{before_after()}
{first_visit()}
{team()}
{testimonials()}
{location()}
{final_cta()}
</main>
{footer()}
</div>
{floating()}
<div class="cursor" id="cursor" aria-hidden="true"><span class="cursor__dot"></span></div>
<script src="/vendor/gsap.min.js"></script>
<script src="/vendor/ScrollTrigger.min.js"></script>
<script src="/vendor/lenis.min.js"></script>
<script type="module" src="/assets/main.js"></script>
</body>
</html>'''
    (DIST / "index.html").write_text(html, encoding="utf-8")
    print(f"dist/ pronto: {DIST}")


if __name__ == "__main__":
    build()
