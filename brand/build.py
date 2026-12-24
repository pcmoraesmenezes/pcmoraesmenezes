"""Draws the header figures of the profile and of each repository, in a light and a dark version.

Every header is a result of the project it opens: gray is what came before, amber is what the project achieved.
Usage: python brand/build.py OUTPUT_DIR [name ...]   (needs Google Chrome and Pillow)
"""
import csv
import json
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile
from html import escape

from PIL import Image

WIDTH = 846
THEMES = {
    "light": dict(text="#1f2328", muted="#59636e", line="#d1d9e0", base="#afb8c1", accent="#d98a00", accent_text="#935900"),
    "dark": dict(text="#f0f6fc", muted="#9198a1", line="#30363d", base="#4d5662", accent="#f2b135", accent_text="#f2b135"),
}
FONTS = ("https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800"
         "&family=IBM+Plex+Mono:wght@500;600&display=block")
STYLE = """
body{margin:0;width:%dpx;font-family:Archivo,sans-serif}
svg{display:block}
.t{font-weight:600;font-size:15px;font-stretch:104%%}
.s{font-weight:450;font-size:13px}
.n{font-family:'IBM Plex Mono',monospace;font-weight:600}
""" % WIDTH


def text(x, y, content, color, cls="s", size=None, anchor="start", extra=""):
    style = f' style="font-size:{size}px"' if size else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" class="{cls}" text-anchor="{anchor}"{style} {extra}>{escape(content)}</text>'


def rect(x, y, w, h, color, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}" {extra}/>'


def bars(c, title, rows, note=""):
    """rows: (label, value, shown value, detail, is the result of the project)."""
    left, scale = 196, 420 / max(row[1] for row in rows)
    out, y = [text(0, 18, title, c["text"], "t")], 42
    for label, value, shown, detail, is_result in rows:
        height = 30 if is_result else 20
        color = c["accent"] if is_result else c["base"]
        middle = y + height / 2
        out.append(text(0, middle + 5, label, c["text"] if is_result else c["muted"], "t" if is_result else "s"))
        out.append(rect(left, y, max(value * scale, 2), height, color))
        end = left + value * scale + 12
        size = 30 if is_result else 17
        out.append(text(end, middle + size * 0.35, shown, c["accent_text"] if is_result else c["muted"], "n", size))
        if detail:
            out.append(text(end + len(shown) * size * 0.6 + 12, middle + 5, detail, c["muted"]))
        y += height + 14
    if note:
        out.append(text(0, y + 14, note, c["muted"]))
        y += 22
    return "".join(out), y + 2


def lakehouse(c):
    return bars(c, "Heaviest of eight business queries, over 39.7 million hourly readings", [
        ("PostgreSQL, rigid", 60.6, "60.6 s", "", False),
        ("PostgreSQL, tuned", 21.9, "21.9 s", "", False),
        ("Delta lakehouse", 1.8, "1.8 s", "", True),
    ])


def dinov2(c):
    return bars(c, "Segmenting one 1024 x 1024 slide region on CPU", [
        ("DINOv2 ViT-S/14", 5.27, "5.27 s", "nuclei F1 0.401", False),
        ("ONNX Runtime", 4.94, "4.94 s", "nuclei F1 0.401", False),
        ("Input at 266 px", 0.54, "0.54 s", "nuclei F1 0.245", False),
        ("Distilled student", 0.62, "0.62 s", "nuclei F1 0.304, 76% of the original", True),
    ])


def encoding_cells(c, x0, y0, width, height, dimensions, positions, step):
    """Cells of the sinusoidal positional encoding, the pattern used across the identity."""
    w, h = width / dimensions, height / positions
    for column in range(dimensions):
        frequency = math.exp(-(4 * column * 128 / dimensions) * math.log(10000.0) / 512)
        for row in range(positions):
            value = math.sin(step * row * frequency)
            color = c["accent"] if value > 0 else c["base"]
            yield rect(x0 + column * w, y0 + row * h, w - 1.2, h - 1.2, color,
                       f'opacity="{max(abs(value) ** 1.3, 0.06):.2f}"')


def attention(c):
    """Sine half of the positional encoding of a 512-dimension model, for positions 0 to 100."""
    height = 182
    caption = text(0, height + 24, "Sinusoidal positional encoding: each row is a position, each column a dimension", c["muted"])
    return "".join(encoding_cells(c, 0, 0, WIDTH, height, 128, 26, 4)) + caption, height + 32


def callseg(c):
    return bars(c, "Calls classified wrong, out of 2,027 in the test set", [
        ("Fine-tuned DistilBERT", 68, "68", "", False),
        ("Frozen MiniLM", 47, "47", "", False),
        ("Calibrated linear SVM", 16, "16", "the simplest model, in production", True),
    ])


def energy(c):
    """Real load and forecast of the last 52 weeks."""
    with open(pathlib.Path(__file__).parent / "data" / "energy_backtest.csv") as file:
        data = list(csv.DictReader(file))
    real = [float(row["load_gwh"]) for row in data]
    forecast = [float(row["forecast_gwh"]) for row in data]
    top, height, right = 44, 150, 716
    low, high = min(real + forecast), max(real + forecast)

    def path(values):
        points = (f"{index * right / (len(values) - 1):.1f},{top + height * (1 - (value - low) / (high - low)):.1f}"
                  for index, value in enumerate(values))
        return "M" + " L".join(points)

    def y_of(value):
        return top + height * (1 - (value - low) / (high - low))

    line = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    out = [
        text(0, 18, "Weekly power load of Brazil over 52 weeks, forecast with the data available at the time", c["text"], "t"),
        f'<path d="{path(real)}" stroke="{c["base"]}" stroke-width="7" {line}/>',
        f'<path d="{path(forecast)}" stroke="{c["accent"]}" stroke-width="2.6" {line}/>',
        text(right + 14, y_of(real[-1]) - 12, "actual load", c["muted"]),
        text(right + 14, y_of(forecast[-1]) + 20, "forecast", c["accent_text"], "t"),
    ]
    y = top + height + 40
    out.append(text(0, y, "2.24%", c["accent_text"], "n", 30))
    out.append(text(106, y - 3, "mean error of the model", c["text"]))
    out.append(text(330, y, "2.80%", c["muted"], "n", 17))
    out.append(text(396, y - 1, "error of repeating the last complete week", c["muted"]))
    return "".join(out), y + 12


def thanatos(c):
    """How an alert fires. The line is an illustration, not a measured price."""
    price = [92, 92, 88, 88, 90, 90, 90, 84, 84, 86, 86, 79, 79, 79, 82, 82, 76, 76, 76, 60]
    top, height, right, target = 40, 110, 640, 66
    step = right / (len(price) - 1)

    def y_of(value):
        return top + height * (92 - value) / (92 - 56)

    d = f"M0,{y_of(price[0]):.1f}"
    for index, value in enumerate(price[1:], start=1):
        d += f" H{index * step:.1f} V{y_of(value):.1f}"
    out = [
        text(0, 18, "Reads the price every 30 minutes and writes to you once it reaches your target", c["text"], "t"),
        f'<path d="{d}" fill="none" stroke="{c["base"]}" stroke-width="5" stroke-linejoin="round"/>',
        f'<path d="M0,{y_of(target):.1f} H{right + 30}" stroke="{c["accent"]}" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>',
        f'<circle cx="{right}" cy="{y_of(price[-1]):.1f}" r="9" fill="{c["accent"]}"/>',
        text(right + 40, y_of(target) + 4, "your target", c["muted"]),
        text(right + 20, y_of(price[-1]) + 6, "message sent", c["accent_text"], "t"),
    ]
    return "".join(out), top + height + 14


def flora(c):
    """One square per test photo, amber when the tree was recognized."""
    with open(pathlib.Path(__file__).parent / "data" / "flora_evaluation.json") as file:
        report = json.load(file)
    names = {"araucaria": "Araucária", "ipe_amarelo": "Ipê-amarelo", "manaca_da_serra": "Manacá-da-serra",
             "quaresmeira": "Quaresmeira", "sibipiruna": "Sibipiruna", "not_a_tree": "Not a tree"}
    out = [text(0, 18, "Photos recognized without any training, one square per photo", c["text"], "t")]
    for index, (label, name) in enumerate(names.items()):
        x, y = (index % 3) * 220, 48 + (index // 3) * 66
        row = report["confusion"][label]
        total, correct = sum(row.values()), row.get(label, 0)
        out.append(text(x, y, name, c["muted"]))
        for photo in range(total):
            out.append(rect(x + photo * 24, y + 12, 19, 19, c["accent"] if photo < correct else c["base"]))
    out.append(text(WIDTH, 92, f'{report["correct"]}/{report["total"]}', c["accent_text"], "n", 40, "end"))
    out.append(text(WIDTH, 114, "correct", c["muted"], anchor="end"))
    return "".join(out), 162


def profile(c):
    name = "font-family:Archivo;font-weight:750;font-stretch:122%;font-size:49px;letter-spacing:-.8px"
    role = "font-family:Archivo;font-weight:500;font-stretch:106%;font-size:20px"
    return "".join([
        f'<text x="-2" y="48" fill="{c["text"]}" style="{name}">Paulo César Moraes</text>',
        f'<text x="0" y="86" fill="{c["muted"]}" style="{role}">I build machine learning systems and measure what they cost.</text>',
        *encoding_cells(c, 0, 112, WIDTH, 98, 128, 14, 7),
    ]), 214


CARD_WIDTH, CARD_HEIGHT = 416, 214


def card(c, title, lines, stack, picture):
    out = [
        f'<rect x="1" y="1" width="{CARD_WIDTH - 2}" height="{CARD_HEIGHT - 2}" rx="6" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>',
        f'<text x="22" y="36" fill="{c["text"]}" style="font-family:Archivo;font-weight:680;font-stretch:108%;font-size:18px">{escape(title)}</text>',
    ]
    out += [text(22, 58 + 18 * index, line, c["muted"], size=13.5) for index, line in enumerate(lines)]
    out.append(picture)
    out.append(f'<text x="22" y="{CARD_HEIGHT - 18}" fill="{c["muted"]}" class="n" style="font-weight:500;font-size:11.5px">{escape(stack)}</text>')
    return "".join(out), CARD_HEIGHT


def before_after(c, before, after, ratio, unit_note):
    """Two bars: gray for what came before, amber for the result."""
    y, full = 106, 236
    return "".join([
        rect(22, y, full, 12, c["base"]), text(22 + full + 12, y + 11, before, c["muted"], "n", 15),
        rect(22, y + 22, max(full * ratio, 3), 24, c["accent"]),
        text(22 + full * ratio + 12, y + 43, after, c["accent_text"], "n", 26),
        text(CARD_WIDTH - 22, y + 41, unit_note, c["muted"], size=12.5, anchor="end"),
    ])


def card_lakehouse(c):
    return card(c, "inmet-lakehouse", ["Ten years of Brazilian weather data, in a rigid", "warehouse and in a lakehouse"],
                "Databricks · Delta · PostgreSQL · Snowflake", before_after(c, "60.6 s", "1.8 s", 1.8 / 60.6, "heaviest query"))


def card_dinov2(c):
    return card(c, "puma-dinov2-segmenter", ["Tissue and nuclei in melanoma slides, distilled", "to run without a GPU"],
                "PyTorch · DINOv2 · FastAPI · Grafana", before_after(c, "5.27 s", "0.62 s", 0.62 / 5.27, "per image, on CPU"))


def card_energy(c):
    return card(c, "energy-demand-forecast", ["Next week's power load of Brazil, checked", "against the simplest rule there is"],
                "Airflow · Prophet · MLflow · Streamlit", before_after(c, "2.80%", "2.24%", 2.24 / 2.80, "error"))


def card_thanatos(c):
    price, target, right = [100, 100, 82, 82, 90, 90, 64, 64, 70, 70, 46, 46, 14], 30, 250
    step = right / (len(price) - 1)
    d = f"M22,{166 - price[0] * .6:.1f}" + "".join(f" H{22 + i * step:.1f} V{166 - v * .6:.1f}" for i, v in enumerate(price[1:], 1))
    picture = "".join([
        f'<path d="{d}" fill="none" stroke="{c["base"]}" stroke-width="4" stroke-linejoin="round"/>',
        f'<path d="M22,{166 - target * .6} H{right + 44}" stroke="{c["accent"]}" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>',
        f'<circle cx="{right + 22}" cy="{166 - price[-1] * .6}" r="7" fill="{c["accent"]}"/>',
        text(right + 38, 166 - price[-1] * .6 + 5, "message sent", c["accent_text"], "t", 14),
    ])
    return card(c, "ThanatosAgent", ["A Telegram agent that watches prices and", "writes when one reaches your target"],
                "LangGraph · pgvector · PostgreSQL", picture)


def card_attention(c):
    return card(c, "attention-from-scratch", ["Transformer attention without the ready-made", "layer, tested until it matches PyTorch"],
                "PyTorch · pytest", "".join(encoding_cells(c, 22, 94, CARD_WIDTH - 44, 76, 64, 12, 8)))


def card_flora(c):
    with open(pathlib.Path(__file__).parent / "data" / "flora_evaluation.json") as file:
        report = json.load(file)
    squares = "".join(
        rect(22 + (index % 14) * 18, 112 + (index // 14) * 20, 14, 14, c["accent"] if index < report["correct"] else c["base"])
        for index in range(report["total"]))
    return card(c, "Minas-Flora-Classifier", ["Trees of Minas Gerais recognized from a text", "description, with no training"],
                "CLIP · FastAPI · PyTorch",
                squares + text(CARD_WIDTH - 22, 142, f'{report["correct"]}/{report["total"]}', c["accent_text"], "n", 30, "end"))


FIGURES = {
    "inmet-lakehouse": lakehouse,
    "puma-dinov2-segmenter": dinov2,
    "attention-from-scratch": attention,
    "callseg": callseg,
    "energy-demand-forecast-pipeline": energy,
    "ThanatosAgent": thanatos,
    "Minas-Flora-Classifier": flora,
    "profile": profile,
    "card-inmet-lakehouse": card_lakehouse,
    "card-puma-dinov2-segmenter": card_dinov2,
    "card-energy-demand-forecast-pipeline": card_energy,
    "card-ThanatosAgent": card_thanatos,
    "card-attention-from-scratch": card_attention,
    "card-Minas-Flora-Classifier": card_flora,
}


def render(name, theme, target):
    body, height = FIGURES[name](THEMES[theme])
    height, width = math.ceil(height), CARD_WIDTH if name.startswith("card-") else WIDTH
    page = (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{escape(FONTS)}"><style>{STYLE}</style>'
            f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">{body}</svg>')
    with tempfile.TemporaryDirectory() as folder:
        source = pathlib.Path(folder, "page.html")
        source.write_text(page, encoding="utf-8")
        subprocess.run([
            shutil.which("google-chrome") or "chromium", "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--force-device-scale-factor=2", "--default-background-color=00000000", f"--user-data-dir={folder}/profile",
            f"--window-size={width},{height + 200}", "--virtual-time-budget=6000", f"--screenshot={target}", source.as_uri(),
        ], check=True, capture_output=True, timeout=60)
    # Headless Chrome reserves part of the window, so the page is captured taller and cropped.
    with Image.open(target) as image:
        image.crop((0, 0, width * 2, height * 2)).save(target, optimize=True)


if __name__ == "__main__":
    output = pathlib.Path(sys.argv[1]).resolve()
    output.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or FIGURES:
        for theme in THEMES:
            render(name, theme, output / f"{name}-{theme}.png")
            print(name, theme)
