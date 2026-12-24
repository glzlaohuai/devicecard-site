# DeviceCard website

Static site for [DeviceCard](https://devicecard.hiimobapps.cn/), the iPhone app that shows what the phone is
made of as machined plates on a desk: landing page, privacy policy and support, in the app's nineteen
languages (English at `/`, the others at `/zh/`, `/zh-hant/`, `/ja/`, `/ko/`, `/de/`, `/fr/`, `/es/`, `/it/`,
`/pt-br/`, `/ru/`, `/ar/` (right-to-left), `/th/`, `/vi/`, `/id/`, `/tr/`, `/nl/`, `/pl/`, `/hi/`). Served by
GitHub Pages from `main`; custom domain via `CNAME` (Alibaba Cloud DNS: `devicecard` CNAME
`glzlaohuai.github.io`).

The site is dressed like the app: the graphite desk under one lamp, brushed-aluminum plates held by screws,
engraved letter-spaced captions, the app's own textures and screenshots.

Everything the site says about the app comes from the app repository, so the two cannot drift apart:

```sh
python3 tools/sync.py ../DeviceCard   # listing, screenshots (as WebP), icon, textures
python3 tools/build.py                # regenerate every page, the sitemap and robots.txt
python3 tools/check_i18n.py           # check the translations against en.json
```

- `tools/listing/` is the App Store listing as last synced; the landing page is laid out from its description
  (its shape is checked by `store-listing/check_locale.py` in the app repository). Change it there, not here.
- `tools/i18n/` holds the site-only copy: navigation, image descriptions, privacy policy, support. Edit these here.
- `tools/build.py` has the settings: the App Store ID, and `UPDATED` for the privacy policy date.

No analytics, cookies or third-party requests. Translations other than English and Simplified Chinese were
made by translation agents from the app's own strings and Apple's terminology, and have not been reviewed by
native speakers.
