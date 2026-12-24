#!/usr/bin/env python3
"""Social preview image (assets/og.jpg, 1200×630): the nameplate from the app's own screenshot on the desk.

Usage: python3 tools/og.py ../DeviceCard
"""
import pathlib, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H = 1200, 630


def main():
    app = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../DeviceCard").resolve()
    shot = Image.open(app / "store-listing/screenshots/raw/en-US/IPHONE_69/01-nameplate.png").convert("RGB")
    # The nameplate sits under the title: find it as the brightest wide band near the top.
    plate = shot.crop((52, 196, shot.width - 52, 606))  # the nameplate, edge to edge
    tex = Image.open(ROOT / "assets/tex/concrete.png").convert("L").resize((420, 420))
    bg = Image.new("RGB", (W, H), (24, 25, 28))
    grain = Image.new("L", (W, H))
    for x in range(0, W, 420):
        for y in range(0, H, 420):
            grain.paste(tex, (x, y))
    bg = Image.composite(Image.new("RGB", (W, H), (36, 37, 41)), bg, grain.point(lambda v: v // 3))
    light = Image.new("L", (W, H))
    ImageDraw.Draw(light).ellipse((-200, -420, 900, 420), fill=70)
    bg = Image.composite(Image.new("RGB", (W, H), (255, 248, 236)), bg, light.filter(ImageFilter.GaussianBlur(160)))
    scale = 560 / plate.width
    plate = plate.resize((560, round(plate.height * scale)), Image.LANCZOS)
    shadow = Image.new("L", (W, H))
    x0, y0 = W - plate.width - 70, (H - plate.height) // 2
    ImageDraw.Draw(shadow).rounded_rectangle((x0 + 6, y0 + 26, x0 + plate.width - 6, y0 + plate.height + 18), 30, fill=170)
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, shadow.filter(ImageFilter.GaussianBlur(26)))
    mask = Image.new("L", plate.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, plate.width - 1, plate.height - 1), 26, fill=255)
    bg.paste(plate, (x0, y0), mask)
    d = ImageDraw.Draw(bg)
    font = "/System/Library/Fonts/SFNS.ttf"
    title = ImageFont.truetype(font, 68)
    try:
        title.set_variation_by_name("Bold")
    except (OSError, ValueError):
        pass
    d.text((72, 214), "DeviceCard", font=title, fill=(241, 242, 244))
    sub = ImageFont.truetype(font, 32)
    d.text((76, 312), "What your iPhone is made of,", font=sub, fill=(196, 200, 207))
    d.text((76, 356), "machined into metal plates.", font=sub, fill=(196, 200, 207))
    small = ImageFont.truetype(font, 20)
    d.text((78, 160), "D E V I C E C A R D", font=small, fill=(150, 155, 163))
    bg.save(ROOT / "assets/og.jpg", quality=88, optimize=True, progressive=True)
    print("wrote assets/og.jpg")


if __name__ == "__main__":
    main()
