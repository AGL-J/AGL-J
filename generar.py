"""Dibuja las piezas del perfil. Uso: python generar.py <carpeta con agl-texto.svg y rebrannd-wordmark.svg>"""
import re, sys
from pathlib import Path
import numpy as np
import espinas
from base import *

L = Path(sys.argv[1])

# Logotipos originales, sin redibujar
AGL = re.findall(r'<path d="([^"]+)"', (L / "agl-texto.svg").read_text(encoding="utf8"))
def agl(x, y, w, extra=""):
    p = "".join(f'<path {extra.format(i=i)} d="{d}"/>' for i, d in enumerate(AGL))
    return f'<g fill="{B}" transform="translate({x} {y}) scale({w/1416:.4f}) translate(-11580.06 -3436.8)">{p}</g>'
RB = re.sub(r"^.*?<svg", "<svg", (L / "rebrannd-wordmark.svg").read_text(encoding="utf8"), flags=re.S)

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

# ---------- Tarjetas ----------
W, H = 640, 420
def tarjeta(nombre, titulo, linea, css, dibujo, logo=""):
    guardar(nombre, W, H, f"{titulo}: {linea}", css, dibujo + (logo or texto(titulo, 36, 352, 37, f=ANCHA)) + texto(linea, 36, 392, 27))

# Milo: el panel parpadea y la voz responde
barras = "".join(f'<rect class="v" style="animation-delay:-{i*.17:.2f}s" x="{286+i*22}" y="112" width="10" height="68" rx="5" fill="{B}"/>' for i in range(9))
tarjeta("milo.svg", "MILO", "My voice runs this PC",
    f".v{{animation:v 1.3s ease-in-out infinite}}@keyframes v{{0%,100%{{transform:scaleY(.18)}}50%{{transform:scaleY(1)}}}}.o{{animation:o 6s {EASE} infinite}}@keyframes o{{0%,42%,50%,100%{{transform:scaleY(1)}}46%{{transform:scaleY(.06)}}}}",
    f'<rect x="120" y="76" width="400" height="140" rx="70" fill="{V}"/>' + estrella(206, 146, 50, B, 'class="o"') + barras)

# REBRANND: una página que baja dentro del navegador
bloques = f'<rect x="150" y="104" width="190" height="26" rx="4"/><rect x="150" y="142" width="130" height="26" rx="4"/><rect x="150" y="300" width="100" height="70" rx="4"/><rect x="270" y="300" width="100" height="70" rx="4"/><rect x="390" y="300" width="100" height="70" rx="4"/>'
tarjeta("rebrannd.svg", "REBRANND", "Brand architecture, webs, branding",
    f".p{{animation:p 9s {EASE} infinite}}@keyframes p{{0%,30%{{transform:translateY(0)}}45%,80%{{transform:translateY(-196px)}}95%,100%{{transform:translateY(0)}}}}",
    f'<rect x="110" y="36" width="420" height="250" rx="12" fill="{B}"/><path d="M110 76H530" stroke="{N}" stroke-width="3"/>' + "".join(estrella(136+i*26, 56, 11, V) for i in range(3))
    + f'<clipPath id="n"><rect x="112" y="78" width="416" height="206"/></clipPath><g clip-path="url(#n)"><g class="p" fill="{N}">{bloques}{estrella(428, 178, 78, V)}<rect x="150" y="196" width="120" height="40" rx="5" fill="{V}"/><rect x="150" y="394" width="340" height="76" rx="6" fill="{V}"/></g></g>',
    f'<rect x="36" y="304" width="376" height="58" fill="{B}"/>' + RB.replace("<svg", '<svg x="48" y="312" width="352" height="42"', 1))

# Sistemas: el turno libre se ocupa
celdas = ""
for f in range(3):
    for c in range(6):
        lleno = (f, c) in {(0,1),(0,4),(1,0),(1,5),(2,2),(2,3)}
        celdas += f'<rect x="{128+c*66}" y="{56+f*76}" width="54" height="64" rx="6" fill="{B if lleno else N}" stroke="{B}" stroke-width="3"/>'
tarjeta("systems.svg", "SYSTEMS", "Bookings, orders and AI chat",
    f".s{{animation:s 6s {EASE} infinite}}@keyframes s{{0%,12%{{transform:translate(170px,60px) rotate(90deg)}}40%,88%{{transform:translate(0,0)}}100%{{transform:translate(170px,60px) rotate(90deg)}}}}.k{{animation:k 6s {EASE} infinite}}@keyframes k{{0%,30%,96%,100%{{transform:scale(0)}}42%,90%{{transform:scale(1)}}}}",
    celdas + f'<rect class="k" x="326" y="132" width="54" height="64" rx="6" fill="{V}"/><g class="s">{estrella(353, 164, 34, B)}</g>')

# AGL: los dos ojos
tarjeta("agl.svg", "AGL", "The identity behind all of it",
    f".o{{animation:o 7s {EASE} infinite}}@keyframes o{{0%,40%,48%,60%,68%,100%{{transform:scaleY(1)}}44%{{transform:scaleY(.04)}}64%{{transform:scaleY(.04)}}}}.m{{animation:m 7s {EASE} infinite}}@keyframes m{{0%,70%,100%{{transform:translateX(0)}}78%,92%{{transform:translateX(26px)}}}}",
    f'<g class="m">{estrella(222, 158, 124, B, 'class="o"')}{estrella(418, 158, 124, V, 'class="o"')}</g>', agl(36, 312, 160))

# Motor web: se levanta desde los cimientos
pisos = ""
for i, (t, w, fo, co) in enumerate([("Foundations", 440, B, N), ("Structure", 370, B, N), ("SEO", 300, B, N), ("Design", 230, V, B)]):
    y = 236 - i * 52
    pisos += f'<g class="p{i}"><rect x="{320-w/2:.0f}" y="{y}" width="{w}" height="46" rx="5" fill="{fo}"/>{texto(t, 320, y+32, 26, co, "c")}</g>'
claves = "".join(f".p{i}{{animation:p{i} 8s {EASE} infinite}}@keyframes p{i}{{0%,{4+i*9}%{{opacity:0;transform:translateY(-60px)}}{14+i*9}%,92%{{opacity:1;transform:translateY(0)}}97%,100%{{opacity:0;transform:translateY(0)}}}}" for i in range(4))
tarjeta("web-engine.svg", "WEB ENGINE", "AI-built sites, foundations to launch",
    claves + f".z{{animation:z 8s {EASE} infinite}}@keyframes z{{0%,42%{{transform:scale(0) rotate(-90deg)}}54%,92%{{transform:scale(1) rotate(0)}}97%,100%{{transform:scale(0)}}}}",
    pisos + estrella(320, 42, 32, B, 'class="z"'))

# Content Factory: entra un estilo, salen piezas
marcos = ""
giros = [0, 45, 0, 20, 0, 45]
for i in range(6):
    x, y = 300 + (i % 3) * 98, 36 + (i // 3) * 126; v = i in (1, 3, 5)
    marcos += f'<g class="q{i}"><rect x="{x}" y="{y}" width="84" height="114" rx="6" fill="{V if v else B}"/><g transform="rotate({giros[i]} {x+42} {y+57})">{estrella(x+42, y+57, [40,34,58,30,24,44][i], B if v else N)}</g></g>'
claves = "".join(f".q{i}{{animation:q{i} 7s {EASE} infinite}}@keyframes q{i}{{0%,{12+i*6}%{{opacity:0;transform:translateX(-90px) scale(.6)}}{24+i*6}%,92%{{opacity:1;transform:none}}98%,100%{{opacity:0;transform:none}}}}" for i in range(6))
tarjeta("content-factory.svg", "CONTENT FACTORY", "Decode a style. Own it. Multiply it.",
    claves + f".y{{animation:y 7s {EASE} infinite}}@keyframes y{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(180deg)}}}}",
    marcos + estrella(158, 156, 112, B, 'class="y"'))

# ---------- Cintas de herramientas ----------
def cinta(nombre, cosas, fondo, color, sentido):
    x, c = 0, ""
    for t in cosas:
        c += texto(t, x, 65, 40, color); x += ancho(t, 40) + 42; c += estrella(round(x), 51, 22, color); x += 42
    a, b = ("0", f"-{x:.0f}px") if sentido else (f"-{x:.0f}px", "0")
    guardar(nombre, 1280, 100, "Tools: " + ", ".join(cosas), f".x{{animation:x 40s linear infinite}}@keyframes x{{from{{transform:translateX({a})}}to{{transform:translateX({b})}}}}",
        f'<rect width="1280" height="100" fill="{fondo}"/><g class="x">{c}<g transform="translate({x:.0f} 0)">{c}</g></g>')
cinta("tools-create.svg", ["Illustrator", "Photoshop", "After Effects", "Premiere Pro", "Higgsfield", "Figma", "Canva", "Remotion"], V, B, True)
cinta("tools-build.svg", ["Claude Code", "TypeScript", "Python", "Astro", "Electron", "Supabase", "Netlify", "Google Workspace"], N, B, False)

# ---------- Botones: seis recortes del mismo cartel; el que agenda va en rojo entero ----------
BW, BH = 640, 150
for i, (n, t, sub) in enumerate([("b-book", "BOOK A CALL", "30 minutes with me"), ("b-web", "REBRANND.COM", "My agency"),
        ("b-ig-agl", "@AGLFLOW", "Instagram, just me"), ("b-ig-rebrannd", "@REBRANND.CO", "Instagram, the agency"),
        ("b-behance", "BEHANCE", "Case studies"), ("b-linkedin", "LINKEDIN", "Julian Aguilar")]):
    az = np.random.default_rng(40 + i); sube = i % 2
    y = lambda a, b: float(az.uniform(a, b))
    rama = [(445, 178, 7), (485, y(95, 118), 10), (535, y(60, 90), 12), (590, y(70, 105), 15), (680, y(10, 40), 20)]
    if sube: rama = [(x, 150 - v, r) for x, v, r in rama]
    noche = None if i == 0 else lambda x, y: 1.25 - (x - 330)/250
    f = espinas.capas([rama], lambda x, y: np.clip((x - 520)/160, 0, 1)*.8, 3, 60 + i, noche, BH, BW)
    guardar(f"{n}.svg", BW, BH, f"{t}: {sub}", f"{VIBRA}.r{{animation:r 7s ease-in-out -{i*1.7:.1f}s infinite}}@keyframes r{{0%,100%{{transform:scale(1.03)}}50%{{transform:scale(1.03) translate(-5px,3px)}}}}",
        f'<rect width="{BW}" height="{BH}" fill="{ROJO}"/>' + (f'<g class="r">{grabado(f, BW, BH)}</g>' if i == 0 else grabado(f, BW, BH))
        + texto(t, 32, 74, 35, f=ANCHA) + texto(sub, 34, 116, 28))
