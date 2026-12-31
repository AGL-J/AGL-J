"""Dibuja las piezas del perfil. Uso: python generar.py <carpeta con agl-texto.svg y rebrannd-wordmark.svg>"""
import sys
from pathlib import Path
import numpy as np
import espinas
from base import *

agl, _ = logos(Path(sys.argv[1]))

# ---------- Portada: cartel rojo; una enredadera de espinas con grano se teje por delante y por detrás de AGL ----------
X0, X1 = 100, 1180; A = X1 - X0; W0, H0 = 1280, 640
y2 = 116; ha = A * 357 / 1416
atras = espinas.capas([[(-40,190,22),(110,62,26),(330,34,17),(560,92,19),(800,36,18),(1010,64,22),(1320,-30,28)]], lambda x, y: .8 + 0*x, 3, 3, lambda x, y: (y - 385)/135)
frente = espinas.capas([[(-60,500,36),(90,440,28),(230,330,17),(400,285,12),(560,345,13),(700,300,12),(850,205,13),(1000,215,16),(1150,330,26),(1340,350,38)],
                        [(1150,330,20),(1200,470,24),(1290,610,34)]], lambda x, y: np.clip((abs(x-640)-400)/260, 0, 1)*.9, 3, 11)
css = f""".l{{animation:sube 1s {EASE} both}}@keyframes sube{{from{{transform:translateY(105%)}}}}
.f{{animation:entra .9s {EASE} .6s both}}@keyframes entra{{from{{opacity:0;transform:translateY(20px)}}}}
{VIBRA}
.r1{{animation:crece 1.8s {EASE} both}}.r2{{animation:mece 9s ease-in-out infinite}}@keyframes crece{{from{{transform:translateX(-100%)}}}}@keyframes mece{{0%,100%{{transform:scale(1.02)}}50%{{transform:scale(1.02) translate(6px,-4px)}}}}"""
delante = [(-20, 352), (470, 650), (882, 1300)]   # tramos por encima de las letras; cada corte cae en un hueco rojo
cuerpo = f'<rect width="{W0}" height="{H0}" fill="{ROJO}"/><g>{grabado(atras, W0, H0)}</g>'
cuerpo += f'<defs><g id="v">{grabado(frente, W0, H0)}</g><clipPath id="d">' + "".join(f'<rect x="{a}" y="0" width="{b-a}" height="{H0}"/>' for a, b in delante) + "</clipPath></defs>"
cuerpo += '<g class="r1"><g class="r2"><use href="#v"/></g></g>'
cuerpo += f'<clipPath id="w"><rect x="{X0-4}" y="{y2-6}" width="{A+8}" height="{ha+12:.0f}"/></clipPath><g clip-path="url(#w)">' + agl(X0, y2, A, 'class="l" style="animation-delay:.{i}5s"') + "</g>"
cuerpo += '<g clip-path="url(#d)"><g class="r1"><g class="r2"><use href="#v"/></g></g></g>'
lema = "SAY LESS. DO MORE."; t = A / ancho(lema, 1, ANCHA)
cuerpo += texto(lema, X0, 540, t, B, "i", 'class="f"', ANCHA) + texto("Perfect is my first draft.", X0, 596, 34, B, "i", 'class="f"') + texto("Founder and CEO of REBRANND", X1, 596, 34, B, "f", 'class="f"')
guardar("portada.svg", W0, H0, "AGL. Say less. Do more. Perfect is my first draft. Founder and CEO of REBRANND.", css, cuerpo)

# ---------- Cintas de herramientas ----------
def cinta(nombre, cosas, fondo, color, sentido):
    x, c = 0, ""
    for t in cosas:
        c += texto(t, x, 65, 40, color); x += ancho(t, 40) + 42; c += estrella(round(x), 51, 22, color); x += 42
    a, b = ("0", f"-{x:.0f}px") if sentido else (f"-{x:.0f}px", "0")
    guardar(nombre, 1280, 100, "Tools: " + ", ".join(cosas), f".x{{animation:x 40s linear infinite}}@keyframes x{{from{{transform:translateX({a})}}to{{transform:translateX({b})}}}}",
        f'<rect width="1280" height="100" fill="{fondo}"/><g class="x">{c}<g transform="translate({x:.0f} 0)">{c}</g></g>')
cinta("tools-create.svg", ["Illustrator", "Photoshop", "After Effects", "Premiere Pro", "Higgsfield", "Figma", "Canva", "Remotion"], ROJO, B, True)
cinta("tools-build.svg", ["Claude Code", "TypeScript", "Python", "Astro", "Electron", "Supabase", "Netlify", "Google Workspace"], N, B, False)
