#!/usr/bin/env python3
"""Generate the static DeviceCard site in every app language.

Usage: python3 tools/build.py   (run tools/sync.py first to refresh data from the app)

- The landing page is laid out from the App Store listing (tools/listing/<locale>.json), so the
  site and the store say the same thing; the screenshots are the app's own, in each language.
- Site-only copy (navigation, image descriptions, privacy policy, support) lives in
  tools/i18n/<lang>.json.
English is served at /, other languages at /<folder>/. No cookies, analytics or third-party requests.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
HOST = "devicecard.hiimobapps.cn"
BASE = f"https://{HOST}/"
EMAIL = "494763134@qq.com"
UPDATED = "2026-12-24"  # privacy policy date, also used in the sitemap
APP_ID = "6850628419"
APP_STORE_URL = f"https://apps.apple.com/app/id{APP_ID}"
# i18n file → (URL folder, App Store locale). The same languages as the app.
LANGS = {"en": ("", "en-US"), "zh-Hans": ("zh", "zh-Hans"), "zh-Hant": ("zh-hant", "zh-Hant"), "ja": ("ja", "ja"),
         "ko": ("ko", "ko"), "de": ("de", "de-DE"), "fr": ("fr", "fr-FR"), "es": ("es", "es-ES"), "it": ("it", "it"),
         "pt-BR": ("pt-br", "pt-BR"), "ru": ("ru", "ru"), "ar": ("ar", "ar-SA"), "th": ("th", "th"), "vi": ("vi", "vi"),
         "id": ("id", "id"), "tr": ("tr", "tr"), "nl": ("nl", "nl-NL"), "pl": ("pl", "pl"), "hi": ("hi", "hi")}
PAGES = {"index": "", "privacy": "privacy.html", "support": "support.html"}
# Lines per block of the store description; see store-listing/check_locale.py in the app repo.
SHAPE = [1, 3, 7, 6, 5, 3, 3, 2, 6, 2]
SHOTS = {"hero": (624, 1356), "materials": (624, 1356), "storage": (624, 1356), "checkup": (624, 1356),
         "share": (624, 1356), "widgets": (624, 1356), "cover": (700, 1018), "book": (1048, 736), "tabletop": (700, 994)}
e = html.escape
CURRENT, PAGE_CURRENT = ' aria-current="true"', ' aria-current="page"'


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def section(lines):
    return {"title": lines[0], "text": [l for l in lines[1:] if not l.startswith("• ")],
            "bullets": [l[2:] for l in lines[1:] if l.startswith("• ")]}


def listing(locale):
    d = read(TOOLS / "listing" / f"{locale}.json")
    blocks = [b.split("\n") for b in d["description"].split("\n\n")]
    if [len(b) for b in blocks] != SHAPE:
        raise SystemExit(f"{locale}: description shape {[len(b) for b in blocks]} ≠ {SHAPE}")
    links = [re.fullmatch(r"(.*?)\s*[:：]\s*(https://\S+)", line.strip()) for line in blocks[9]]
    if not all(links):
        raise SystemExit(f"{locale}: the description must end with the Terms of Use and Privacy Policy links")
    pro = section(blocks[8])
    return {"name": d["name"], "subtitle": d["subtitle"], "promo": d["promotionalText"], "intro": blocks[0][0],
            "nameplate": section(blocks[1]), "plates": section(blocks[2]), "checkup": section(blocks[3]),
            "trends": section(blocks[4]), "share": section(blocks[5]), "duo": section(blocks[6]),
            "private": section(blocks[7]), "pro": {"title": pro["title"], "lead": pro["text"][0], "collections": pro["bullets"],
                                                    "terms": pro["text"][1]},
            "eula": (links[0].group(1), links[0].group(2))}


def load():
    out = {}
    for code, (slug, locale) in LANGS.items():
        if not (TOOLS / "i18n" / f"{code}.json").exists() or not (TOOLS / "listing" / f"{locale}.json").exists():
            print(f"skipped {code}: missing tools/i18n/{code}.json or tools/listing/{locale}.json")
            continue
        t = read(TOOLS / "i18n" / f"{code}.json")
        t.update(code=code, slug=slug, store=listing(locale))
        t["prefix"] = "../" if slug else ""
        out[code] = t
    return out


def url(t, page):
    return BASE + (t["slug"] + "/" if t["slug"] else "") + PAGES[page]


def shot(t, key, alt, cls="shot", lazy=True):
    w, h = SHOTS[key]
    lang = t["code"] if (ROOT / f"assets/shots/{t['code']}/{key}.webp").exists() else "en"
    if not (ROOT / f"assets/shots/{lang}/{key}.webp").exists():
        raise SystemExit(f"missing screenshot assets/shots/en/{key}.webp — run tools/sync.py after capturing")
    loading = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return (f'<img class="{cls}" src="{t["prefix"]}assets/shots/{lang}/{key}.webp" alt="{e(alt)}" width="{w}" height="{h}"'
            f'{loading}>')


def phone(t, key, alt, lazy=True):
    return f'<div class="phone">{shot(t, key, alt, lazy=lazy)}</div>'


def head(t, all_t, page, title, desc):
    p = t["prefix"]
    alternates = "".join(f'<link rel="alternate" hreflang="{o["meta"]["lang"]}" href="{url(o, page)}">\n' for o in all_t.values())
    graph = [{"@type": "WebSite", "@id": BASE + "#website", "name": "DeviceCard", "url": BASE,
              "inLanguage": [o["meta"]["lang"] for o in all_t.values()]},
             {"@type": "WebPage", "@id": url(t, page) + "#webpage", "url": url(t, page), "name": title, "description": desc,
              "inLanguage": t["meta"]["lang"], "isPartOf": {"@id": BASE + "#website"}}]
    if page == "index":
        graph.append({"@type": "MobileApplication", "name": t["store"]["name"], "operatingSystem": "iOS 18.0",
                      "applicationCategory": "UtilitiesApplication", "url": APP_STORE_URL,
                      "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                      "publisher": {"@type": "Organization", "name": "hiimobapps"}})
    return f'''<!doctype html>
<html lang="{t["meta"]["lang"]}" dir="{t["meta"]["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url(t, page)}">
{alternates}<link rel="alternate" hreflang="x-default" href="{url(all_t["en"], page)}">
<link rel="icon" href="{p}assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">
<meta name="theme-color" content="#17181b">
<meta name="color-scheme" content="dark">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="DeviceCard">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url(t, page)}">
<meta property="og:locale" content="{t["meta"]["locale"]}">
<meta property="og:image" content="{BASE}assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{p}assets/styles.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
</head>
<body class="page-{page}">
<a class="skip" href="#main">{e(t["skip"])}</a>
{header(t, all_t, page)}
'''


def header(t, all_t, page):
    """The header is a brushed-aluminum plate held by two screws, like the app's nameplate."""
    langs = "".join(
        f'<li><a href="{t["prefix"]}{o["slug"] + "/" if o["slug"] else ""}{PAGES[page]}" hreflang="{o["meta"]["lang"]}" '
        f'lang="{o["meta"]["lang"]}"{CURRENT if o is t else ""}>{e(o["meta"]["label"])}</a></li>'
        for o in all_t.values())
    n = t["nav"]
    home = "./"
    anchors = "" if page != "index" else (
        f'<a href="#plates">{e(n["plates"])}</a><a href="#checkup">{e(n["checkup"])}</a><a href="#share">{e(n["share"])}</a>'
        f'<a href="#duo">{e(n["duo"])}</a><a href="#pro">{e(n["pro"])}</a>')
    return f'''<header class="bar">
<div class="wrap bar-in">
<a class="logo" href="{home}" aria-label="DeviceCard"><img src="{t["prefix"]}assets/icon.png" width="36" height="36" alt=""><span>DeviceCard</span></a>
<nav class="nav" aria-label="DeviceCard">
{anchors}<a href="support.html"{PAGE_CURRENT if page == "support" else ""}>{e(n["support"])}</a>
<details class="langs"><summary aria-label="{e(t["language_label"])}"><span class="globe" aria-hidden="true"></span>{e(t["meta"]["label"])}</summary><ul>{langs}</ul></details>
</nav>
</div>
</header>
'''


def foot(t):
    n = t["nav"]
    return f'''<footer class="foot">
<div class="wrap foot-in">
<p class="engraved" aria-hidden="true">DEVICECARD · MADE FOR IPHONE</p>
<p><a href="support.html">{e(n["support"])}</a> · <a href="privacy.html">{e(n["privacy"])}</a> · {e(t["foot"]["contact"])}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p class="fine">{e(t["foot"]["rights"])} {e(t["foot"]["apple"])}</p>
</div>
</footer>
</body>
</html>
'''


def cta(t):
    return f'<a class="key" href="{APP_STORE_URL}"><span>{e(t["hero"]["cta"])}</span></a>'


def bullets(items, cls="ticks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def paras(items):
    return "".join(f"<p>{e(i)}</p>" for i in items)


def screws():
    return '<span class="screw tl"></span><span class="screw tr"></span><span class="screw bl"></span><span class="screw br"></span>'


def index_page(t, all_t):
    s, x, sh = t["store"], t["hero"], t["shots"]
    np, pl, ck, tr, share, duo, pv, pro = (s[k] for k in ("nameplate", "plates", "checkup", "trends", "share", "duo", "private", "pro"))
    free = t["pro"]
    body = f'''<main id="main">
<section class="hero wrap">
<div class="nameplate">{screws()}
<div class="frame">
<p class="engraved">DEVICECARD</p>
<h1>{e(s["name"])}</h1>
<p class="tagline">{e(s["subtitle"])}</p>
<p class="promo">{e(s["promo"])}</p>
{cta(t)}
<p class="note">{e(x["note"])}</p>
</div>
</div>
{phone(t, "hero", x["shot_alt"], lazy=False)}
</section>

<section class="intro wrap"><p>{e(s["intro"])}</p></section>

<section class="row wrap" id="nameplate">
<div class="copy plate-card"><h2 class="engraved">{e(np["title"])}</h2>{paras(np["text"])}</div>
{phone(t, "materials", sh["materials_alt"])}
</section>

<section class="row wrap flip" id="plates">
<div class="copy plate-card"><h2 class="engraved">{e(pl["title"])}</h2>{bullets(pl["bullets"])}{paras(pl["text"])}</div>
{phone(t, "storage", sh["storage_alt"])}
</section>

<section class="row wrap" id="checkup">
<div class="copy plate-card dark"><h2 class="engraved">{e(ck["title"])}</h2>{bullets(ck["bullets"])}{paras(ck["text"])}</div>
{phone(t, "checkup", sh["checkup_alt"])}
</section>

<section class="row wrap flip" id="trends">
<div class="copy plate-card"><h2 class="engraved">{e(tr["title"])}</h2>{bullets(tr["bullets"])}</div>
{phone(t, "widgets", sh["widgets_alt"])}
</section>

<section class="row wrap" id="share">
<div class="copy plate-card"><h2 class="engraved">{e(share["title"])}</h2>{paras(share["text"])}</div>
{phone(t, "share", sh["share_alt"])}
</section>

<section class="duo wrap" id="duo">
<div class="copy plate-card dark wide"><h2 class="engraved">{e(duo["title"])}</h2>{paras(duo["text"])}</div>
<div class="duo-shots">
<figure class="duo-cover">{shot(t, "cover", sh["cover_alt"])}</figure>
<figure class="duo-book">{shot(t, "book", sh["book_alt"])}</figure>
<figure class="duo-tabletop">{shot(t, "tabletop", sh["tabletop_alt"])}</figure>
</div>
</section>

<section class="private wrap" id="private">
<div class="copy plate-card wide center"><h2 class="engraved">{e(pv["title"])}</h2>{paras(pv["text"])}
<p class="links"><a href="privacy.html">{e(t["privacy"]["title"])}</a></p></div>
</section>

<section class="pro wrap" id="pro">
<div class="nameplate gold">{screws()}
<div class="frame">
<h2 class="engraved">{e(pro["title"])}</h2>
<p>{e(pro["lead"])}</p>
{bullets(pro["collections"], "collections")}
<p class="fine">{e(pro["terms"])}</p>
</div>
</div>
<div class="free plate-card">
<h3 class="engraved">{e(free["free_title"])}</h3>
{bullets(free["free"])}
{cta(t)}
</div>
</section>
</main>
'''
    title = f'{s["name"]}'
    return head(t, all_t, "index", title, s["promo"]) + body + foot(t)


def privacy_page(t, all_t):
    pv = t["privacy"]
    sections = "".join(f'<section><h2>{e(sec["title"])}</h2>{paras(sec["text"])}</section>' for sec in pv["sections"])
    body = f'''<main id="main" class="doc wrap">
<article class="plate-card doc-card">
<p class="engraved">DEVICECARD</p>
<h1>{e(pv["title"])}</h1>
<p class="updated">{e(pv["updated"].format(date=UPDATED))}</p>
<p class="lead">{e(pv["intro"])}</p>
{sections}
<p class="contact">{e(pv["contact"])} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</article>
</main>
'''
    return head(t, all_t, "privacy", f'{pv["title"]} · DeviceCard', pv["description"]) + body + foot(t)


def support_page(t, all_t):
    sp = t["support"]
    faq = "".join(f'<details class="qa"><summary>{e(item["q"])}</summary><p>{e(item["a"])}</p></details>' for item in sp["faq"])
    body = f'''<main id="main" class="doc wrap">
<article class="plate-card doc-card">
<p class="engraved">DEVICECARD</p>
<h1>{e(sp["title"])}</h1>
<p class="lead">{e(sp["intro"])}</p>
<div class="faq">{faq}</div>
<section class="contact-box"><h2>{e(sp["contact_title"])}</h2>
<p>{e(sp["contact"]).replace(e("{email}"), f'<a href="mailto:{EMAIL}">{EMAIL}</a>')}</p></section>
</article>
</main>
'''
    return head(t, all_t, "support", f'{sp["title"]} · DeviceCard', sp["description"]) + body + foot(t)


def notfound_page(all_t):
    t = dict(all_t["en"])
    t["prefix"] = "/"
    nf = t["notfound"]
    body = f'''<main id="main" class="doc wrap">
<article class="plate-card doc-card center">
<p class="engraved">DEVICECARD · 404</p>
<h1>{e(nf["title"])}</h1>
<p class="lead">{e(nf["text"])}</p>
<p><a class="key small" href="/"><span>{e(nf["back"])}</span></a></p>
</article>
</main>
'''
    page = head(t, all_t, "index", f'{nf["title"]} · DeviceCard', nf["text"]) + body + foot(t)
    # Absolute paths: GitHub Pages serves 404.html for any missing URL.
    return page.replace('href="support.html"', 'href="/support.html"').replace('href="privacy.html"', 'href="/privacy.html"') \
               .replace('<link rel="canonical" href="https://devicecard.hiimobapps.cn/">', '<meta name="robots" content="noindex">')


def sitemap(all_t):
    urls = []
    for page in PAGES:
        for t in all_t.values():
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{o["meta"]["lang"]}" href="{url(o, page)}"/>' for o in all_t.values())
            urls.append(f"<url><loc>{url(t, page)}</loc><lastmod>{UPDATED}</lastmod>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")


def main():
    all_t = load()
    if "en" not in all_t:
        raise SystemExit("English is required")
    for t in all_t.values():
        folder = ROOT / t["slug"] if t["slug"] else ROOT
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(index_page(t, all_t), encoding="utf-8")
        (folder / "privacy.html").write_text(privacy_page(t, all_t), encoding="utf-8")
        (folder / "support.html").write_text(support_page(t, all_t), encoding="utf-8")
    (ROOT / "404.html").write_text(notfound_page(all_t), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(all_t), encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(f"built {len(all_t)} languages: {', '.join(all_t)}")


if __name__ == "__main__":
    main()
