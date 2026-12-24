#!/usr/bin/env python3
"""Copies what the site shows from the DeviceCard app repository: the App Store listing, the app's
screenshots in every language, the icon and the desk textures.

Usage: python3 tools/sync.py ../DeviceCard
"""
import json, pathlib, shutil, sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
# Site language → App Store locale whose listing and screenshots it uses.
LANGS = {"en": "en-US", "zh-Hans": "zh-Hans", "zh-Hant": "zh-Hant", "ja": "ja", "ko": "ko", "de": "de-DE", "fr": "fr-FR",
         "es": "es-ES", "it": "it", "pt-BR": "pt-BR", "ru": "ru", "ar": "ar-SA", "th": "th", "vi": "vi", "id": "id",
         "tr": "tr", "nl": "nl-NL", "pl": "pl", "hi": "hi"}
# Raw captures (store-listing/screenshots/raw/<locale>/<DEVICE>/<id>.png) → site image, width in px.
SHOTS = {"hero": ("IPHONE_69/01-nameplate", 624), "materials": ("IPHONE_69/02-materials", 624),
         "storage": ("IPHONE_69/03-storage", 624), "checkup": ("IPHONE_69/04-checkup", 624),
         "share": ("IPHONE_69/05-share", 624), "widgets": ("IPHONE_69/06-widgets", 624),
         "cover": ("IPHONE_DUO/01-cover", 700), "book": ("IPHONE_DUO/02-book", 1048),
         "tabletop": ("IPHONE_DUO/03-tabletop", 700)}
TEXTURES = ["TexConcrete", "TexBrushed", "TexStudio", "TexGrain"]


def main():
    app = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../DeviceCard").resolve()
    listing_dir = TOOLS / "listing"
    listing_dir.mkdir(exist_ok=True)
    for lang, locale in LANGS.items():
        src = app / "store-listing/locales" / f"{locale}.json"
        if not src.exists():
            print(f"skipped {lang}: no {src.name} yet")
            continue
        d = json.loads(src.read_text(encoding="utf-8"))
        keep = {k: d[k] for k in ("name", "subtitle", "promotionalText", "description")}
        (listing_dir / f"{locale}.json").write_text(json.dumps(keep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        raw = app / "store-listing/screenshots/raw" / locale
        out = ROOT / "assets/shots" / lang
        out.mkdir(parents=True, exist_ok=True)
        for key, (path, width) in SHOTS.items():
            png = raw / f"{path}.png"
            if not png.exists():
                continue
            img = Image.open(png).convert("RGB")
            img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
            img.save(out / f"{key}.webp", "WEBP", quality=82, method=6)
    icon = app / "DeviceCard/Resources/Assets.xcassets/AppIcon.appiconset/AppIcon.png"  # the light icon
    if icon.exists():
        img = Image.open(icon).convert("RGB")
        (ROOT / "assets").mkdir(exist_ok=True)
        img.resize((512, 512), Image.LANCZOS).save(ROOT / "assets/icon.png", optimize=True)
        img.resize((180, 180), Image.LANCZOS).save(ROOT / "assets/apple-touch-icon.png", optimize=True)
        img.resize((64, 64), Image.LANCZOS).save(ROOT / "assets/favicon.png", optimize=True)
    tex = ROOT / "assets/tex"
    tex.mkdir(parents=True, exist_ok=True)
    for name in TEXTURES:
        src = app / f"DeviceCard/Resources/Assets.xcassets/Textures/{name}.imageset/{name}@2x.png"
        if src.exists():
            img = Image.open(src).convert("L")
            img.save(tex / f"{name.removeprefix('Tex').lower()}.png", optimize=True)
            if name == "TexBrushed":
                # For multiplying over the light plates: streaks, not shade (216…255).
                img.point(lambda v: 216 + v * 39 // 255).save(tex / "brushed-light.png", optimize=True)
    print("synced", ", ".join(lang for lang, locale in LANGS.items() if (listing_dir / f"{locale}.json").exists()))


if __name__ == "__main__":
    main()
