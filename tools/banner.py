#!/usr/bin/env python3
"""Genera assets/banner.svg, el encabezado del perfil, con la paleta del portafolio.

    pip install fonttools brotli
    python3 tools/banner.py

La fuente Barlow se baja de Google Fonts a tools/.fuentes/ y se incrusta solo con las letras
usadas, porque GitHub muestra los SVG como imagen y no deja cargar fuentes externas.
tools/proton.svg.txt es el dibujo del brazo que está al inicio del portafolio.
"""
import base64, html, io, re, urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

TOOLS = Path(__file__).resolve().parent
CACHE = TOOLS / ".fuentes"
NAME = "Adán López Lozano"
SUB = "Ingeniería Mecatrónica y Sistemas Ciberfísicos, Ibero"
AWARDS = [("Global Award", "Intel AI Global Impact Festival 2026"),
          ("First Prize", "Huawei ICT Competition 2025–2026"),
          ("Paper presentado", "COMRob 2026")]


def font(weight, text):
    p = CACHE / f"Barlow-{weight}.ttf"
    if not p.exists():
        CACHE.mkdir(exist_ok=True)
        css = urllib.request.urlopen(f"https://fonts.googleapis.com/css2?family=Barlow:wght@{weight}").read().decode()
        p.write_bytes(urllib.request.urlopen(re.search(r"url\((https://[^)]+\.ttf)\)", css).group(1)).read())
    f = TTFont(p, recalcTimestamp=False)
    o = subset.Options()
    o.flavor = "woff2"
    s = subset.Subsetter(o)
    s.populate(text=text)
    s.subset(f)
    f.flavor = "woff2"
    buf = io.BytesIO()
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:B;font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


text = NAME + SUB + "J235" + "".join(a + b for a, b in AWARDS) + ", "
rows = "".join(f'<text class="r" x="64" y="{228 + i * 38}"><tspan class="t">{html.escape(a)}</tspan>, {html.escape(b)}</text>'
               for i, (a, b) in enumerate(AWARDS))
css = """text{font-family:B,'Segoe UI',Helvetica,Arial,sans-serif;fill:#ECEDEC}
.n{font-weight:600;font-size:72px;letter-spacing:-1px}.s{font-size:26px;fill:#A9AEB0}.r{font-size:24px}.t{font-weight:600;fill:#E8B23A}
.red{fill:#CF3B36;stroke:#7A1D1B;stroke-width:2;stroke-linejoin:round}.alu{fill:none;stroke:#AEB4B8;stroke-width:14}.acr{fill:#fff;fill-opacity:.05}.in{fill:#3A3F42}
.tire{fill:#0F1011;stroke:#3A3F42;stroke-width:2}.hub{fill:#5C6266}.gnd{stroke:#5C6266;stroke-width:2}.stem{fill:none;stroke:#56714F;stroke-linecap:round}.lf{fill:#56714F}.lf.t{fill:#7C9B6C}
.face{fill:none}.leaf.on .face.u{stroke:#E8B23A;stroke-width:7;stroke-linecap:round}.fov{fill:#E8B23A;opacity:.2}.ray{stroke:#E8B23A;stroke-width:2;fill:none;opacity:.55}.lens{fill:#E8B23A}
#arm-tags circle{fill:#1B1D1F;stroke:#7A1D1B;stroke-width:2}#arm-tags text{font-weight:600;font-size:19px}"""
label = html.escape(f"{NAME}. {SUB}. " + ". ".join(f"{a}, {b}" for a, b in AWARDS))
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 360" role="img" aria-label="{label}"><title>{label}</title>'
       f"<style>{font(400, text)}{font(600, text)}{css}</style>"
       f'<rect width="1200" height="360" rx="6" fill="#1B1D1F"/>'
       f'<text class="n" x="61" y="112">{NAME}</text><text class="s" x="64" y="158">{SUB}</text>{rows}'
       f'<svg x="826" y="14" width="310" height="332" viewBox="-255 -822 745 830">{(TOOLS / "proton.svg.txt").read_text(encoding="utf-8")}</svg></svg>')
(TOOLS.parent / "assets" / "banner.svg").write_text(svg, encoding="utf-8")
print(len(svg) // 1024, "KB")
