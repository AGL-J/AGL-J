"""Tarjetas de proyectos: un objeto con grano por cada uno, alternando fondo rojo y fondo negro.
Uso: python tarjetas.py <carpeta con agl-texto.svg y rebrannd-wordmark.svg> (tarda cerca de un minuto)"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import espinas, objetos
from base import *

W, H, OW, OH = 640, 420, 340, 300
def pon(nombre, x=150, y=0, clase=""):
    """Dibuja el objeto con su lienzo en (x, y); al girar o moverse lo hace desde su centro."""
    objetos.lienzo(OW, OH, 1.5)
    return f'<g transform="translate({x} {y})"><g {clase and f"""class="{clase}" """}>{grabado(getattr(objetos, nombre)(), OW, OH)}</g></g>'
pie = lambda y: (y - 225)/95                                       # abajo siempre negro, para leer el título
ROJA = lambda x, y: pie(y)
NEGRA = lambda x, y: np.maximum(pie(y), (np.hypot((x - 320)/1.35, y - 150) - 50)/125)   # halo rojo detrás del objeto

def rebrannd():
    return "REBRANND", "Brand architecture, webs, branding", NEGRA, pon("columna", clase="u"), \
        f".u{{animation:u 9s {EASE} infinite}}@keyframes u{{0%{{transform:translateY(310px)}}14%,92%{{transform:none}}100%{{transform:translateY(310px)}}}}"
def agl():
    return "AGL", "The identity behind all of it", ROJA, pon("estrella_clara", 40, 0, "o") + pon("estrella_oscura", 260, 0, "o"), \
        f".o{{animation:o 7s {EASE} infinite}}@keyframes o{{0%,40%,48%,60%,68%,100%{{transform:none}}44%,64%{{transform:scaleY(.04)}}}}"
def web_engine():
    return "WEB ENGINE", "AI-built sites, foundations to launch", ROJA, pon("engrane_grande", 80, 8, "g") + f'<g transform="rotate(11 414 104)">{pon("engrane_chico", 244, -46, "c")}</g>', \
        ".g{animation:g 24s linear infinite}@keyframes g{to{transform:rotate(360deg)}}.c{animation:c 16s linear infinite}@keyframes c{to{transform:rotate(-360deg)}}"
def content_factory():
    humo = "".join(estrella(x, y, r, B, f'class="h" style="animation-delay:-{i*1.1:.1f}s"') for i, (x, y, r) in enumerate([(CH1[0], CH1[1], 26), (CH2[0], CH2[1], 32), (CH1[0], CH1[1], 18), (CH2[0], CH2[1], 22)]))
    return "CONTENT FACTORY", "Decode a style. Own it. Multiply it.", NEGRA, humo + pon("fabrica", 150, 0), \
        ".h{animation:h 4.4s ease-out infinite}@keyframes h{0%{transform:translate(0,10px) scale(.2);opacity:1}70%{opacity:1}100%{transform:translate(-120px,-60px) scale(1.7) rotate(120deg);opacity:0}}"
CH1, CH2 = (339, 62), (377, 34)   # bocas de las chimeneas
def systems():
    celdas = ""
    for f in range(3):
        for c in range(6):
            lleno = (f, c) in {(0, 1), (0, 4), (1, 0), (1, 5), (2, 2), (2, 3)}
            celdas += f'<rect x="{128+c*66}" y="{48+f*76}" width="54" height="64" rx="6" fill="{B if lleno else N}" stroke="{B}" stroke-width="3"/>'
    return "SYSTEMS", "Bookings, orders and AI chat", lambda x, y: np.maximum(pie(y), 1 - (abs(x - 320) - 170)/140), \
        celdas + f'<rect class="k" x="326" y="124" width="54" height="64" rx="6" fill="{ROJO}"/><g class="s">{estrella(353, 156, 34, B)}</g>', \
        f".s{{animation:s 6s {EASE} infinite}}@keyframes s{{0%,12%{{transform:translate(170px,60px) rotate(90deg)}}40%,88%{{transform:none}}100%{{transform:translate(170px,60px) rotate(90deg)}}}}.k{{animation:k 6s {EASE} infinite}}@keyframes k{{0%,30%,96%,100%{{transform:scale(0)}}42%,90%{{transform:scale(1)}}}}"
def milo():
    barras = "".join(f'<rect class="v" style="animation-delay:-{i*.19:.2f}s" x="{320+l*(118+i*30)-7}" y="{150-a/2}" width="14" height="{a}" rx="7" fill="{N if i % 2 else B}"/>' for l in (-1, 1) for i, a in enumerate([90, 150, 200, 120, 70, 110]))
    return "MILO", "My voice runs this PC", ROJA, barras + pon("microfono", clase="m"), \
        ".v{animation:v 1.3s ease-in-out infinite}@keyframes v{0%,100%{transform:scaleY(.2)}50%{transform:scaleY(1)}}.m{animation:m 5s ease-in-out infinite}@keyframes m{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"

TODAS = [("rebrannd", rebrannd), ("agl", agl), ("web-engine", web_engine), ("content-factory", content_factory), ("systems", systems), ("milo", milo)]
def dibuja(i):
    archivo, f = TODAS[i]; titulo, linea, noche, dibujo, css = f(); logo_agl, logo_rb = logos(Path(sys.argv[1]))
    fondo = grabado(espinas.capas([], lambda x, y: 0*x, 3, 80 + i, noche, H, W), W, H)
    nombre = {"rebrannd": f'<rect x="36" y="304" width="376" height="58" fill="{B}"/>' + logo_rb.replace("<svg", '<svg x="48" y="312" width="352" height="42"', 1),
              "agl": logo_agl(36, 312, 160)}.get(archivo) or texto(titulo, 36, 352, 37, f=ANCHA)
    guardar(f"{archivo}.svg", W, H, f"{titulo}: {linea}", VIBRA + css, f'<rect width="{W}" height="{H}" fill="{ROJO}"/>{fondo}<clipPath id="c"><rect width="{W}" height="302"/></clipPath><g clip-path="url(#c)">{dibujo}</g>'
            + nombre + texto(linea, 36, 392, 27))

if __name__ == "__main__":
    cuales = [i for i, (n, _) in enumerate(TODAS) if len(sys.argv) < 3 or n in sys.argv[2:]]
    with ProcessPoolExecutor(3) as p: list(p.map(dibuja, cuales))
