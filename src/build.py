#!/usr/bin/env python3
"""Builds the Reality File Transfer website: index.html (中文) and en/index.html.

    python3 src/build.py .

Text lives in src/content.py, styles in src/site.css, behaviour in src/site.js (copied to assets/ with a ?v= hash; images get one too).
"""
import hashlib
import html
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import FILES, RELEASE, REPO, SERIES, T, VERSION  # noqa: E402

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
SRC = os.path.join(ROOT, "src")
SITE_URL = f"https://{REPO.split('/')[0]}.github.io/{REPO.split('/')[1]}/"

ICONS = {
    "cloud": '<path d="M7 18h10a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.2 9.1 4.5 4.5 0 0 0 7 18Z"/><path d="m4 4 16 16"/>',
    "user": '<circle cx="12" cy="8" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/><path d="m4 4 16 16"/>',
    "devices": '<rect x="2.5" y="5" width="11" height="8" rx="1.5"/><path d="M1.5 16h13"/><path d="M15.5 10.5h4.2a2.3 2.3 0 0 1 2.3 2.3v1.4a2.3 2.3 0 0 1-2.3 2.3h-.9l-1.1-1.2-1.1 1.2h-1.1"/>',
    "usb": '<path d="M12 3v14"/><path d="m9 6 3-3 3 3"/><path d="M12 14 7.5 11V8.5"/><circle cx="7.5" cy="7.5" r="1.2"/><path d="m12 12 4.5-2.5V7"/><rect x="15.3" y="5" width="2.4" height="2.4" rx=".4"/><circle cx="12" cy="19" r="2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3Z"/>',
    "gift": '<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3 9h18M12 9v11"/><path d="M12 9c-1.5-3.5-5.5-4-5.5-1.5S10 9 12 9Zm0 0c1.5-3.5 5.5-4 5.5-1.5S14 9 12 9Z"/>',
    "mac": '<rect x="3.5" y="5" width="17" height="11" rx="1.5"/><path d="M1.5 19h21"/>',
    "win": '<rect x="2.5" y="4" width="19" height="13" rx="1.5"/><path d="M9 21h6M12 17v4"/>',
    "pico": '<path d="M4.5 8.5h15a2.5 2.5 0 0 1 2.5 2.5v2.5a2.5 2.5 0 0 1-2.5 2.5h-3.2l-1.6-1.6a2.4 2.4 0 0 0-3.4 0L9.7 16H4.5A2.5 2.5 0 0 1 2 13.5V11a2.5 2.5 0 0 1 2.5-2.5Z"/>',
    "down": '<path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
}


def svg(name, size=20, stroke=1.7):
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def ver(path):
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


IMAGE = re.compile(r"assets/([\w./-]+?\.(?:webp|png|jpg))(?!\?)")
CSS_IMAGE = re.compile(r"url\(([\w./-]+?\.(?:webp|png|jpg))\)")


def stamp(text, css=False):
    """Add ?v=<hash> to every image URL so a changed screenshot is fetched at once, not served from cache."""
    if css:
        return CSS_IMAGE.sub(lambda m: f"url({m[1]}?v={ver(os.path.join(ROOT, 'assets', m[1]))})", text)
    return IMAGE.sub(lambda m: f"assets/{m[1]}?v={ver(os.path.join(ROOT, 'assets', m[1]))}", text)


def mb(n):
    return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") if n < 10_000_000 else f"{round(n / 1_000_000)}"


def shot(name, lang, alt, cls, up, sizes, eager=False):
    """<img> with three widths; the full-size file opens on click (site.js)."""
    base = f"{up}assets/shots/{name}-{lang}"
    return (f'<img class="{cls}" src="{base}-md.webp" srcset="{base}-sm.webp 960w, {base}-md.webp 1600w, {base}.webp 2560w" '
            f'sizes="{sizes}" alt="{html.escape(alt)}" data-full="{base}.webp" {"fetchpriority=\"high\"" if eager else "loading=\"lazy\""} decoding="async">')


def page(key):
    t = T[key]
    lang = key
    up = "../" if t["path"] else ""
    privacy = f"{up}privacy.html#{'zh' if key == 'zh' else 'en'}"
    releases = f"https://github.com/{REPO}/releases"
    css_v, js_v = ver(os.path.join(ROOT, "assets", "site.css")), ver(os.path.join(ROOT, "assets", "site.js"))
    url = lambda k: RELEASE + FILES[k][0]  # noqa: E731
    fill = lambda s: s.format(privacy=privacy, releases=releases, series=SERIES[key], url=url("mac-x64"))  # noqa: E731

    nav = "".join(f'<a href="{h}">{html.escape(n)}</a>' for h, n in t["nav"])
    steps = "".join(
        f'<li class="step"><span class="num">{i + 1}</span><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></li>'
        for i, (a, b) in enumerate(t["steps"]))

    feats = []
    for n, f in enumerate(t["features"]):
        sizes = "(max-width: 900px) 92vw, 620px"
        pts = "".join(f"<li>{svg('check', 16, 2.2)}<span>{html.escape(p)}</span></li>" for p in f["points"])
        feats.append(f"""
      <section class="feature {'flip' if n % 2 else ''}" id="{f['id']}">
        <div class="feature-text">
          <p class="kicker">{html.escape(f['kicker'])}</p>
          <h2>{html.escape(f['title'])}</h2>
          <p class="body">{html.escape(f['body'])}</p>
          <ul class="points">{pts}</ul>
        </div>
        <figure class="feature-shot {f['kind']}">
          <button class="zoom" type="button" aria-label="{html.escape(f['alt'])}">{shot(f['shot'], lang, f['alt'], 'win', up, sizes)}</button>
        </figure>
      </section>""")

    facts = "".join(
        f'<li><span class="fact-icon">{svg(i, 22)}</span><h3>{html.escape(a)}</h3><p>{html.escape(b)}</p></li>'
        for i, a, b in t["facts"])

    cards = []
    for p in t["platforms"]:
        btns = []
        for i, (k, label) in enumerate(p["buttons"]):
            fname, size = FILES[k]
            btns.append(f'<a class="dl-btn {"primary" if i == 0 else ""}" href="{url(k)}" data-file="{k}">'
                        f'{svg("down", 18, 2)}<span class="dl-label">{html.escape(label)}</span>'
                        f'<span class="dl-size">{mb(size)} {t["size_unit"]}</span></a>')
        cards.append(f"""
        <article class="dl-card" id="dl-{p['key']}" data-platform="{p['key']}">
          <div class="dl-head"><span class="dl-icon">{svg(p['key'], 26, 1.6)}</span><div><h3>{p['name']}</h3><p class="req">{html.escape(p['req'])}</p></div></div>
          <div class="dl-btns">{''.join(btns)}</div>
          <p class="dl-note">{p['note']}</p>
        </article>""")

    hdl = []
    for os_, main, title, label, alt, alt_label in t["hero_dl"]:
        size = f'{mb(FILES[main][1])} {t["size_unit"]}'
        alt_href = alt if alt.startswith("#") else url(alt)
        alt_text = alt_label if alt.startswith("#") else f'{alt_label} · {mb(FILES[alt][1])} {t["size_unit"]}'
        extra = ""
        if os_ == "mac":  # site.js swaps the two Mac builds when the GPU says Intel
            extra = (f' data-intel-href="{url(alt)}" data-intel-small="{html.escape(t["hero_dl_intel"])} · {mb(FILES[alt][1])} {t["size_unit"]}"'
                     f' data-intel-alt-href="{url(main)}" data-intel-alt="{html.escape(t["hero_dl_alt_arm"])} · {size}"')
        hdl.append(f"""
        <div class="hdl" data-os="{os_}"{extra}>
          <a class="hdl-main" href="{url(main)}"><span class="hdl-icon">{svg(os_, 22, 1.7)}</span><span class="hdl-text"><b>{html.escape(title)}</b><small>{html.escape(label)} · {size}</small></span>{svg('down', 18, 2)}</a>
          <a class="hdl-alt" href="{alt_href}">{html.escape(alt_text)}</a>
        </div>""")
    hero_dl = "".join(hdl) + "\n      "

    faq = "".join(
        f'<details><summary><span>{html.escape(q)}</span>{svg("plus", 18, 2)}</summary><p>{fill(a)}</p></details>'
        for q, a in t["faq"])
    foot_links = "".join(f'<a href="{fill(h)}">{html.escape(n)}</a>' for h, n in t["foot_links"])
    alt_lang = "en" if key == "zh" else "zh-CN"
    alt_href = SITE_URL + ("en/" if key == "zh" else "")

    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(t['title'])}</title>
<meta name="description" content="{html.escape(t['description'])}">
<link rel="canonical" href="{SITE_URL}{t['path']}">
<link rel="alternate" hreflang="{t['lang']}" href="{SITE_URL}{t['path']}">
<link rel="alternate" hreflang="{alt_lang}" href="{alt_href}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(t['title'])}">
<meta property="og:description" content="{html.escape(t['description'])}">
<meta property="og:image" content="{SITE_URL}assets/og-{lang}.jpg">
<meta property="og:url" content="{SITE_URL}{t['path']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#EEF2F9">
<link rel="icon" type="image/png" href="{up}assets/icon/favicon.png">
<link rel="apple-touch-icon" href="{up}assets/icon/touch.png">
<link rel="preload" as="image" href="{up}assets/shots/pico-select-{lang}-md.webp" imagesrcset="{up}assets/shots/pico-select-{lang}-sm.webp 960w, {up}assets/shots/pico-select-{lang}-md.webp 1600w" imagesizes="(max-width: 900px) 92vw, 900px">
<link rel="stylesheet" href="{up}assets/site.css?v={css_v}">
<script src="{up}assets/site.js?v={js_v}" defer></script>
</head>
<body data-release="{RELEASE}">
<a class="skip" href="#main">{'跳到正文' if key == 'zh' else 'Skip to content'}</a>
<header class="nav" id="top">
  <div class="nav-in">
    <a class="brand" href="#top" aria-label="Reality File Transfer">
      <span class="icon sm" aria-hidden="true"><img class="l0" src="{up}assets/icon/bg.webp" alt=""><img class="l1" src="{up}assets/icon/fg2.webp" alt=""><img class="l2" src="{up}assets/icon/fg3.webp" alt=""></span>
      <span class="brand-name">Reality File Transfer</span>
    </a>
    <nav class="nav-links" aria-label="{'页面导航' if key == 'zh' else 'Sections'}">{nav}</nav>
    <a class="lang" href="{up}{t['other'] if not t['path'] else ''}" hreflang="{alt_lang}" lang="{alt_lang}">{t['other_label']}</a>
    <a class="btn small grad" href="#download">{html.escape(t['nav_cta'])}</a>
  </div>
</header>

<main id="main">
  <section class="hero">
    <div class="hero-bg" aria-hidden="true"></div>
    <div class="hero-in">
      <span class="icon xl hero-icon" aria-hidden="true"><img class="l0" src="{up}assets/icon/bg.webp" alt=""><img class="l1" src="{up}assets/icon/fg2.webp" alt=""><img class="l2" src="{up}assets/icon/fg3.webp" alt=""></span>
      {f'<p class="eyebrow">{t["eyebrow"]}</p>' if t['eyebrow'] else ''}
      <h1>{t['h1']}</h1>
      <p class="lede">{html.escape(t['lede'])}</p>
      <div class="hdl-row">{hero_dl}</div>
      <p class="meta">{' · '.join(f'<span>{html.escape(x)}</span>' for x in t['meta'].split(' · '))}</p>
    </div>
    <div class="stage">
      <button class="zoom stage-pico" type="button" aria-label="{html.escape(t['hero_alt_pico'])}">{shot('pico-select', lang, t['hero_alt_pico'], 'win', up, '(max-width: 900px) 92vw, 900px', eager=True)}</button>
      <button class="zoom stage-mac" type="button" aria-label="{html.escape(t['hero_alt_mac'])}">{shot('mac-incoming', lang, t['hero_alt_mac'], 'win', up, '(max-width: 900px) 60vw, 520px', eager=True)}</button>
    </div>
  </section>

  <section class="how" id="how">
    <div class="wrap">
      <p class="kicker">{html.escape(t['how_kicker'])}</p>
      <h2>{html.escape(t['how_title'])}</h2>
      <ol class="steps">{steps}</ol>
    </div>
  </section>

  <div class="features wrap" id="features">{''.join(feats)}
  </div>

  <section class="facts">
    <div class="wrap">
      <h2>{html.escape(t['facts_title'])}</h2>
      <ul class="fact-grid">{facts}</ul>
    </div>
  </section>

  <section class="download" id="download">
    <div class="wrap">
      <p class="kicker">{html.escape(t['dl_kicker'])}</p>
      <h2>{html.escape(t['dl_title'])}</h2>
      <p class="sub">{html.escape(t['dl_sub'])}</p>
      <div class="dl-grid">{''.join(cards)}
      </div>
      <p class="dl-links"><a href="{RELEASE}SHA256SUMS.txt">{html.escape(t['dl_checksums'])}</a><a href="{releases}/tag/v{VERSION}">{html.escape(t['dl_notes'])}</a><a href="{releases}">{html.escape(t['dl_all'])}</a></p>
      <p class="dl-upgrade">{html.escape(t['dl_upgrade'])}</p>
    </div>
  </section>

  <section class="faq" id="faq">
    <div class="wrap narrow">
      <p class="kicker">{html.escape(t['faq_kicker'])}</p>
      <h2>{html.escape(t['faq_title'])}</h2>
      <div class="faq-list">{faq}</div>
    </div>
  </section>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <span class="icon md" aria-hidden="true"><img class="l0" src="{up}assets/icon/bg.webp" alt=""><img class="l1" src="{up}assets/icon/fg2.webp" alt=""><img class="l2" src="{up}assets/icon/fg3.webp" alt=""></span>
    <div>
      <p>{fill(t['foot_series'])}</p>
      <p class="foot-links">{foot_links}<a href="{up}{t['other'] if not t['path'] else ''}" hreflang="{alt_lang}" lang="{alt_lang}">{t['other_label']}</a></p>
      <p class="copy">{t['foot_copy']}</p>
    </div>
  </div>
</footer>

<dialog class="lightbox" aria-label="{'放大查看' if key == 'zh' else 'Enlarged screenshot'}"><button class="lb-close" type="button" aria-label="{'关闭' if key == 'zh' else 'Close'}">×</button><img alt=""></dialog>
</body>
</html>
"""


os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
with open(os.path.join(SRC, "site.css")) as f, open(os.path.join(ROOT, "assets", "site.css"), "w") as g:
    g.write(stamp(f.read(), css=True))
shutil.copyfile(os.path.join(SRC, "site.js"), os.path.join(ROOT, "assets", "site.js"))
for key in T:
    out_dir = os.path.join(ROOT, T[key]["path"])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w") as f:
        f.write(stamp(page(key)))
print("built", ", ".join(os.path.join(T[k]["path"], "index.html") for k in T))
