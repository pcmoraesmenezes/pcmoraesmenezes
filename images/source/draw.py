"""Draws the pictures of the profile from the results of each project.

pip install pillow playwright, with Google Chrome installed. Usage: python draw.py <output folder>
"""
import base64, csv, io, json, math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright

DATA = Path(__file__).parent / "data"
W, H, SCALE = 330, 220, 3
GAP = 18  # empty strip below each picture, which separates one project from the next
THEMES = {
    "light": dict(ink="#1f2328", soft="#818b98", line="#b8c1cc", back="#f6f8fa", sun=("#fbd38a", "#e8770e", "#8f2d04"), blue="#0969da", mine="#0969da", theirs="#e4e8ed"),
    "dark": dict(ink="#f0f6fc", soft="#7d8590", line="#5b6673", back="#151b23", sun=("#7a3206", "#ef7d1a", "#ffe0a3"), blue="#4493f8", mine="#1f6feb", theirs="#2b323c"),
}


def cells():
    """The slide sent to the API. On the right half, the outline of the cells the model returned."""
    x, y, w = 300, 330, 510
    h = round(w * H / W)
    box, size = (x, y, x + w, y + h), (W * SCALE, H * SCALE)
    slide = Image.open(DATA / "slide.png").convert("RGB").crop(box).resize(size, Image.LANCZOS)
    mask = Image.open(DATA / "dinov2_nuclei_mask.png").point(lambda v: 255 if v else 0).crop(box)
    mask = mask.resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
    edge = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(5)), mask.filter(ImageFilter.MinFilter(3)))
    half = size[0] // 2
    edge.paste(0, (0, 0, half, size[1]))
    slide.paste((255, 255, 255), (0, 0), edge.filter(ImageFilter.GaussianBlur(0.7)))
    slide.paste((255, 255, 255), (half - 1, 0, half + 2, size[1]))
    buffer = io.BytesIO()
    slide.save(buffer, "PNG")
    return f'<img src="data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}" style="width:{W}px;height:{H}px;display:block">'


def mix(stops, t):
    a, b, u = (stops[0], stops[1], t * 2) if t < 0.5 else (stops[1], stops[2], t * 2 - 1)
    return "#" + "".join(f"{round(int(a[i:i+2], 16) * (1 - u) + int(b[i:i+2], 16) * u):02x}" for i in (1, 3, 5))


def sun(c):
    """Average sunlight of 2024 in each INMET station."""
    shapes = json.loads((DATA / "state_outlines.geojson").read_text())["features"]
    side, west, north = 196, -74.0, 5.4
    k = side / 39.6
    point = lambda lon, lat: ((lon - west) * k + (W - side) / 2, (north - lat) * k + 12)
    path = ""
    for shape in shapes:
        g = shape["geometry"]
        for polygon in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            for ring in polygon:
                if min(p[0] for p in ring) > -34:  # oceanic islands
                    continue
                path += "M" + "L".join("%.1f %.1f" % point(*p[:2]) for p in ring) + "Z"
    stations = sorted(json.loads((DATA / "stations_2024.json").read_text()), key=lambda s: s[2])
    values = [s[2] for s in stations]
    low, high = values[len(values) // 50], values[-len(values) // 50]
    dots = ""
    for lon, lat, value in stations:
        x, y = point(lon, lat)
        dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="{mix(c["sun"], min(1, max(0, (value - low) / (high - low))))}"/>'
    return f'<svg width="{W}" height="{H}" style="display:block"><path d="{path}" fill="none" stroke="{c["line"]}" stroke-width=".6"/>{dots}</svg>'


def power(c):
    """Load of the last 52 weeks and what the model said one week before."""
    rows = list(csv.DictReader((DATA / "energy_backtest.csv").open()))
    series = [[float(r[k]) for r in rows] for k in ("load_gwh", "forecast_gwh")]
    low, high = min(map(min, series)), max(map(max, series))
    line = lambda v: "M" + "L".join(f"{26 + i * (W - 52) / (len(v) - 1):.1f} {H - 42 - (x - low) / (high - low) * (H - 84):.1f}" for i, x in enumerate(v))
    return (f'<svg width="{W}" height="{H}" style="display:block" fill="none" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="{line(series[0])}" stroke="{c["line"]}" stroke-width="5"/><path d="{line(series[1])}" stroke="{c["blue"]}" stroke-width="2"/></svg>')


def chat(c):
    """Illustration of a conversation with the agent."""
    bubble = "font-size:14.5px;line-height:1.35;padding:9px 14px;border-radius:16px;width:fit-content"
    return (f'<div style="width:{W}px;height:{H}px;box-sizing:border-box;padding:0 26px;display:flex;flex-direction:column;justify-content:center;gap:10px">'
            f'<div style="{bubble};align-self:flex-end;max-width:210px;border-bottom-right-radius:5px;background:{c["mine"]};color:#fff">Tell me when these headphones drop to $80</div>'
            f'<div style="{bubble};border-bottom-left-radius:5px;background:{c["theirs"]};color:{c["ink"]}">They\'re at $79 now.</div></div>')


ICONS = {
    "linkedin": '<path fill="{ink}" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45z"/>',
    "email": '<g fill="none" stroke="{ink}" stroke-width="1.9" stroke-linejoin="round"><rect x="2.6" y="4.6" width="18.8" height="14.8" rx="2.4"/><path d="m3.4 6.6 8.6 6.6 8.6-6.6"/></g>',
}


def main():
    output = Path(sys.argv[1])
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        page = p.chromium.launch(channel="chrome").new_page(viewport={"width": W, "height": H + GAP}, device_scale_factor=SCALE)
        jobs = {"cells": (None, cells())}
        for theme, c in THEMES.items():
            jobs |= {f"{f.__name__}-{theme}": (c, f(c)) for f in (sun, power, chat)}
        for name, (c, body) in jobs.items():
            back = c["back"] if c else "none"
            page.set_content(f'<body style="margin:0;background:none;font-family:system-ui,\'Noto Sans\',sans-serif"><div id="x" style="padding-bottom:{GAP}px"><div style="width:{W}px;height:{H}px;overflow:hidden;border-radius:10px;background:{back}">{body}</div></div>')
            page.locator("#x").screenshot(path=output / f"{name}.png", omit_background=True)
            with Image.open(output / f"{name}.png") as image:
                small = image.convert("RGBA")
            if name == "cells":  # a photo is much smaller in WebP
                (output / "cells.png").unlink()
                small.save(output / "cells.webp", quality=86, method=6)
            else:
                small.quantize(256, method=Image.Quantize.FASTOCTREE).save(output / f"{name}.png", optimize=True)
        for name, path in ICONS.items():
            for theme, c in THEMES.items():
                (output / f"{name}-{theme}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{path.format(ink=c["ink"])}</svg>\n')


if __name__ == "__main__":
    main()
