"""Letra, estrella y marco que comparten las piezas del perfil.
Todo texto se convierte en trazo: GitHub no carga fuentes dentro de un SVG."""
import base64, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont

F = Path(__file__).parent / "fuentes"; OUT = Path(__file__).parent / "assets"; OUT.mkdir(exist_ok=True)
def letra(f): return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
CAL = letra(TTFont(F / "cal-sans.woff2"))   # lo que se lee
ANCHA = letra(instantiateVariableFont(TTFont(F / "anybody.woff2"), {"wdth": 140}))   # lo que se grita; acompaña al logotipo AGL
N, B, V = "#000", "#fff", "#5b1117"   # negro, blanco y vino del ojo de AGL
ROJO = "#ee0a12"
EASE = "cubic-bezier(.22,1,.36,1)"
# La estrella de los ojos de AGL
ESTRELLA = ("M-13-232Q-10-243 0-243Q10-243 13-232L39-83Q44-58 60-52L166-16Q175-12 175 0Q175 12 166 16L60 52Q44 58 39 83"
            "L13 232Q10 243 0 243Q-10 243-13 232L-39 83Q-44 58-60 52L-166 16Q-175 12-175 0Q-175-12-166-16L-60-52Q-44-58-39-83Z")

def ancho(t, s, f=CAL): return sum(f[0][f[1][ord(c)]].width for c in t) * s / f[2]

def texto(t, x, y, s, color=B, ancla="i", extra="", f=CAL, letras=""):
    gl, cm, upm = f; e = s / upm; x -= {"i": 0, "c": .5, "f": 1}[ancla] * ancho(t, s, f); d = []
    for i, c in enumerate(t):
        g = gl[cm[ord(c)]]; p = SVGPathPen(gl, ntos=lambda n: str(round(n))); g.draw(p)
        if p.getCommands(): d.append(f'<g transform="translate({round(x/e)} 0)"><path {letras.format(i=i)} d="{p.getCommands()}"/></g>')
        x += g.width * e
    return f'<g {extra}><g transform="translate(0 {y}) scale({e:.5f} {-e:.5f})" fill="{color}">{"".join(d)}</g></g>'

def estrella(x, y, r, color=B, extra=""):
    return f'<g transform="translate({x} {y}) scale({r/243:.4f})"><path {extra} fill="{color}" d="{ESTRELLA}"/></g>'

def guardar(nombre, w, h, titulo, css, cuerpo):
    base = "[class]{transform-box:fill-box;transform-origin:center}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{titulo}"><title>{titulo}</title>'
           f'<style>{css}{base}</style><clipPath id="m"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
           f'<g clip-path="url(#m)"><rect width="{w}" height="{h}" fill="{N}"/>{cuerpo}</g></svg>')
    (OUT / nombre).write_text(svg, encoding="utf8"); print(nombre, len(svg) // 1024, "KB")

# Dibujos con grano de espinas.py: tres cuadros que se turnan para que vibre como impreso
VIBRA = ".q{animation:q .48s step-end infinite}@keyframes q{0%{opacity:1}33.4%,100%{opacity:0}}"
def grabado(cuadros, w, h):
    return "".join(f'<image class="q" style="animation-delay:-{i*.16:.2f}s" {"" if i == 0 else 'opacity="0"'} width="{w}" height="{h}" href="data:image/png;base64,{base64.b64encode(c).decode()}"/>' for i, c in enumerate(cuadros))

def logos(L):
    """Logotipos originales de AGL y REBRANND, sin redibujar."""
    trazos = re.findall(r'<path d="([^"]+)"', (L / "agl-texto.svg").read_text(encoding="utf8"))
    def agl(x, y, w, extra=""):
        p = "".join(f'<path {extra.format(i=i)} d="{d}"/>' for i, d in enumerate(trazos))
        return f'<g fill="{B}" transform="translate({x} {y}) scale({w/1416:.4f}) translate(-11580.06 -3436.8)">{p}</g>'
    return agl, re.sub(r"^.*?<svg", "<svg", (L / "rebrannd-wordmark.svg").read_text(encoding="utf8"), flags=re.S)
