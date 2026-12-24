"""Draws the images of the profile page: banner, contact buttons, projects and stack.

Usage: python brand/profile.py OUTPUT_DIR   (needs Google Chrome and Pillow)
"""
import base64
import csv
import io
import json
import math
import pathlib
import sys
from html import escape

from PIL import Image

from build import screenshot

HERE = pathlib.Path(__file__).parent
DATA, LOGOS = HERE / "data", HERE / "logos"
AMBER, WHITE, SOFT, FAINT = "#f7b733", "#f4f7f8", "#a9bac2", "#5b727d"
PANEL = "background:linear-gradient(135deg,#0f2029 0%,#0a141a 70%);box-sizing:border-box;border:1px solid #1d333e;overflow:hidden;position:relative"
BASE = "font-family:Archivo,sans-serif;"

# label, logo file (None draws the letters instead)
STACK = {
    "ml": [("PyTorch", "pytorch"), ("TensorFlow", "tensorflow"), ("scikit-learn", "scikit-learn"), ("XGBoost", None),
           ("Hugging Face", "hugging-face"), ("YOLO", "yolo"), ("DINOv2", "meta"), ("CLIP", "openai"), ("OpenCV", "opencv"),
           ("ONNX", "onnx"), ("SHAP", None)],
    "llm": [("LangGraph", "langgraph"), ("LangChain", "langchain"), ("Gemini", "gemini"), ("Claude", "claude"), ("RAG", None),
            ("pgvector", "postgresql"), ("Whisper", "openai")],
    "mlops": [("AWS", "aws"), ("SageMaker", "aws"), ("Google Cloud", "gcp"), ("Azure", "azure"), ("Docker", "docker"),
              ("Terraform", "terraform"), ("Airflow", "airflow"), ("MLflow", "mlflow"), ("CI/CD", "ci-cd"),
              ("Prometheus", "prometheus"), ("Grafana", "grafana")],
    "data": [("PostgreSQL", "postgresql"), ("SQL Server", "sql-server"), ("BigQuery", "bigquery"), ("Databricks", "databricks"),
             ("Spark", "spark"), ("Delta Lake", None), ("Snowflake", "snowflake"), ("DuckDB", "duckdb"), ("pandas", "pandas"),
             ("xarray", None), ("Metabase", "metabase")],
    "code": [("Python", "python"), ("SQL", None), ("TypeScript", "typescript"), ("C#", "csharp"), (".NET", "dotnet"),
             ("FastAPI", "fastapi"), ("Flask", "flask"), ("React", "react"), ("Svelte", "svelte"), ("Tailwind", "tailwind"),
             ("Streamlit", "streamlit")],
}


def logo(name, size):
    data = base64.b64encode((LOGOS / f"{name}.svg").read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" style="width:{size}px;height:{size}px;object-fit:contain">'


def slug(label):
    names = {"C#": "csharp", ".NET": "dotnet"}
    return names.get(label) or "".join(ch if ch.isalnum() else "-" for ch in label.lower())


def brazil(height):
    """State borders and one light per weather station, brighter where there was more sun."""
    west, east, south, north = -74.0, -34.6, -33.9, 5.4
    scale = height / (north - south)
    width = (east - west) * scale * 0.985

    def point(lon, lat):
        return f"{(lon - west) * scale * 0.985:.1f},{(north - lat) * scale:.1f}"

    borders = []
    for feature in json.loads((DATA / "state_outlines.geojson").read_text())["features"]:
        geometry = feature["geometry"]
        for polygon in geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]:
            borders.append("M" + "L".join(point(*p[:2]) for p in polygon[0][::3]) + "Z")
    lights = []
    for lon, lat, sun in json.loads((DATA / "stations_2024.json").read_text()):
        strength = min(max((sun - 3.6) / 2.6, 0), 1)
        x, y = point(lon, lat).split(",")
        lights.append(f'<circle cx="{x}" cy="{y}" r="{3.5 + 5 * strength:.1f}" fill="{AMBER}" opacity="{0.05 + 0.13 * strength:.2f}"/>'
                      f'<circle cx="{x}" cy="{y}" r="{0.9 + 1.2 * strength:.1f}" fill="{"#ffe7b0" if strength > .6 else AMBER}" opacity="{0.45 + 0.55 * strength:.2f}"/>')
    return (f'<svg width="{width:.0f}" height="{height}" style="display:block"><path d="{" ".join(borders)}" fill="#122731" '
            f'stroke="#274653" stroke-width=".7"/>{"".join(lights)}</svg>')


def banner():
    return f'''<div style="{BASE}{PANEL};width:846px;height:310px;border-radius:14px">
      <div style="position:absolute;right:26px;top:14px">{brazil(258)}</div>
      <div style="position:absolute;left:40px;top:74px">
        <div style="font-size:47px;font-weight:760;font-stretch:122%;letter-spacing:-1px;color:{WHITE};line-height:1.04">Paulo César<br>Moraes</div>
        <div style="font-size:24px;font-weight:620;font-stretch:108%;color:{AMBER};margin-top:16px">Machine Learning Engineer</div>
        <div style="font-size:15.5px;font-weight:450;color:{SOFT};margin-top:7px">Computer vision, MLOps, LLM agents and data</div>
      </div>
      <div style="position:absolute;right:26px;bottom:13px;font-size:10.5px;color:{FAINT}">391 weather stations, lit by the sunlight each one measured in 2024</div>
    </div>'''


def button(label, icon, strong=False):
    colors = f"background:{AMBER};color:#14100a;border:1px solid {AMBER}" if strong else f"background:#10212a;color:{WHITE};border:1px solid #27434f"
    return (f'<div style="{BASE}{colors};display:inline-flex;align-items:center;gap:9px;height:40px;box-sizing:border-box;padding:0 18px;'
            f'border-radius:9px;font-size:15px;font-weight:620;font-stretch:104%;white-space:nowrap">{icon}{label}</div>')


ICON = '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor"><path d="{}"/></svg>'
LINKEDIN = ICON.format("M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.4V9h3.4v1.6h.1c.5-.9 1.6-1.9 3.4-1.9 3.6 0 4.3 2.4 4.3 5.5v6.3zM5.3 7.4a2.1 2.1 0 1 1 0-4.1 2.1 2.1 0 0 1 0 4.1zM7.1 20.5H3.6V9h3.5v11.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z")
MAIL = ICON.format("M2 4h20c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H2c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2zm20 4.2-10 6-10-6V18h20V8.200zM22 6H2l10 6 10-6z")
PLAY = ICON.format("M8 5v14l11-7z")


def tile(title, line, picture):
    return f'''<div style="{BASE}{PANEL};width:416px;height:268px;border-radius:12px">
      <div style="height:190px;position:relative;overflow:hidden">{picture}</div>
      <div style="position:absolute;left:22px;right:22px;bottom:18px">
        <div style="font-size:18px;font-weight:680;font-stretch:108%;color:{WHITE}">{title}</div>
        <div style="font-size:13.5px;color:{SOFT};margin-top:3px">{line}</div>
      </div></div>'''


def number(before, after, style=""):
    return (f'<div style="font-family:\'IBM Plex Mono\',monospace;font-weight:600;{style}"><span style="font-size:19px;color:{SOFT}">{before}</span>'
            f'<span style="font-size:19px;color:{FAINT};margin:0 9px">to</span><span style="font-size:38px;color:{AMBER}">{after}</span></div>')


def tile_dinov2():
    """The nuclei found by the served model in one slide, colored by class."""
    mask = Image.open(DATA / "dinov2_nuclei_mask.png").convert("L").crop((0, 150, 1024, 618)).resize((832, 380))
    colors = {0: (13, 27, 35), 1: (247, 183, 51), 2: (64, 156, 189)}
    picture = Image.new("RGB", mask.size)
    picture.putdata([colors.get(value, colors[2]) for value in mask.point(lambda v: min(v, 2)).getdata()])
    buffer = io.BytesIO()
    picture.save(buffer, "PNG")
    data = base64.b64encode(buffer.getvalue()).decode()
    return tile("puma-dinov2-segmenter", "Finds cells in cancer slides with DINOv2, with no GPU",
                f'<img src="data:image/png;base64,{data}" style="width:416px;height:190px;opacity:.62">'
                f'<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0c1920 18%,#0c1920c4 62%,#0c192030)"></div>'
                + number("5.27 s", "0.62 s", "position:absolute;left:22px;top:66px"))


def tile_lakehouse():
    rows = "".join(
        f'<div style="display:flex;align-items:center;margin-top:{gap}px"><div style="width:{width}px;height:{height}px;border-radius:3px;background:{color}"></div>'
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-weight:600;font-size:{size}px;color:{ink};margin-left:13px">{value}</div></div>'
        for width, height, color, value, size, ink, gap in [
            (270, 26, "#33505c", "60.6 s", 19, SOFT, 0), (98, 26, "#33505c", "21.9 s", 19, SOFT, 12), (9, 38, AMBER, "1.8 s", 38, AMBER, 12)])
    return tile("inmet-lakehouse", "Ten years of Brazilian weather on Databricks",
                f'<div style="position:absolute;left:22px;top:28px">{rows}</div>')


def tile_energy():
    with open(DATA / "energy_backtest.csv") as file:
        data = list(csv.DictReader(file))
    series = [[float(row[key]) for row in data] for key in ("load_gwh", "forecast_gwh")]
    low, high = min(map(min, series)), max(map(max, series))

    def path(values):
        return "M" + "L".join(f"{i * 416 / (len(values) - 1):.1f},{34 + 118 * (1 - (v - low) / (high - low)):.1f}" for i, v in enumerate(values))

    real, forecast = map(path, series)
    return tile("energy-demand-forecast", "Next week's power load of Brazil, 2.24% off on average",
                f'<svg width="416" height="190"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{AMBER}" stop-opacity=".22"/>'
                f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></linearGradient></defs><path d="{forecast}L416,190L0,190Z" fill="url(#g)"/>'
                f'<path d="{real}" fill="none" stroke="#4a6b79" stroke-width="6" stroke-linejoin="round"/>'
                f'<path d="{forecast}" fill="none" stroke="{AMBER}" stroke-width="2.6" stroke-linejoin="round"/></svg>')


def tile_thanatos():
    def bubble(content, style):
        return f'<div style="position:absolute;border-radius:13px;padding:10px 14px;font-size:13.5px;line-height:1.4;{style}">{content}</div>'
    return tile("ThanatosAgent", "A Telegram agent that finds and watches prices",
                bubble("Watch this shoe and tell me<br>if it hits R$ 400", f"right:22px;top:24px;background:#1d4a5c;color:{WHITE};border-bottom-right-radius:4px")
                + bubble(f'<b style="color:{AMBER}">Price alert</b><br>Target: R$ 400,00<br><b>Now: R$ 389,90</b>',
                         f"left:22px;top:92px;background:#182c36;color:{WHITE};border-bottom-left-radius:4px"))


def stack_tile(label, name):
    """Logo and name. Technologies without a public logo show only the name."""
    if name:
        face = f'{logo(name, 30)}<div style="font-size:10px;font-weight:520;color:#c6d3d9;white-space:nowrap">{escape(label)}</div>'
    else:
        face = f'<div style="font-size:{17 if len(label) <= 4 else 13}px;font-weight:760;font-stretch:110%;color:{WHITE};text-align:center;line-height:1.15">{escape(label)}</div>'
    return (f'<div style="{BASE}width:70px;height:74px;box-sizing:border-box;border-radius:11px;background:#10212a;border:1px solid #1f3843;display:flex;'
            f'flex-direction:column;align-items:center;justify-content:center;gap:8px">{face}</div>')


def save(body, width, height, target):
    screenshot(body, width, height, target)
    with Image.open(target) as image:
        image.crop(image.getchannel("A").getbbox()).save(target, optimize=True)


def with_margin(target, pixels):
    """Adds an empty strip at the bottom, which separates the lines when the images wrap."""
    with Image.open(target) as image:
        spaced = Image.new("RGBA", (image.width, image.height + pixels * 2))
        spaced.paste(image)
    spaced.save(target, optimize=True)


def main():
    output = pathlib.Path(sys.argv[1]).resolve()
    (output / "stack").mkdir(parents=True, exist_ok=True)
    save(banner(), 846, 310, output / "banner.png")
    for name, body in {"linkedin": button("LinkedIn", LINKEDIN, True), "email": button("Email", MAIL),
                       "video": button("Watch DINOv2 run on a CPU", PLAY)}.items():
        save(body, 420, 60, output / f"button-{name}.png")
    for name, draw in {"dinov2": tile_dinov2, "lakehouse": tile_lakehouse, "thanatos": tile_thanatos, "energy": tile_energy}.items():
        target = output / f"project-{name}.png"
        save(draw(), 416, 268, target)
        with_margin(target, 8)

    items = [item for group in STACK.values() for item in group]
    sheet, row = output / "stack" / "sheet.png", 90
    screenshot("".join(f'<div style="position:absolute;left:0;top:{index * row}px">{stack_tile(*item)}</div>' for index, item in enumerate(items)),
               80, len(items) * row, sheet)
    with Image.open(sheet) as image:
        for index, (label, _) in enumerate(items):
            cell = image.crop((0, index * row * 2, 160, (index + 1) * row * 2))
            target = output / "stack" / f"{slug(label)}.png"
            cell.crop(cell.getchannel("A").getbbox()).save(target)
            with_margin(target, 4)
    sheet.unlink()


if __name__ == "__main__":
    main()
