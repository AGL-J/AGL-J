"""Dibuja las piezas animadas del perfil. Uso: python generar.py <carpeta con las fuentes de marca>
Todo texto se convierte en trazo: GitHub no carga fuentes dentro de un SVG."""
import re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.varLib.instancer import instantiateVariableFont

F = Path(sys.argv[1]); OUT = Path(__file__).parent / "assets"; OUT.mkdir(exist_ok=True)
def letra(f): return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm
CAL = letra(TTFont(F / "cal-sans.woff2"))   # lo que se lee
ANCHA = letra(instantiateVariableFont(TTFont(F / "anybody.woff2"), {"wdth": 140}))   # lo que se grita; acompaña al logotipo AGL
N, B, V = "#000", "#fff", "#5b1117"   # negro, blanco y vino del ojo de AGL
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

# Logotipos originales, sin redibujar
AGL = re.findall(r'<path d="([^"]+)"', (F / "agl-texto.svg").read_text(encoding="utf8"))
def agl(x, y, w, extra=""):
    p = "".join(f'<path {extra.format(i=i)} d="{d}"/>' for i, d in enumerate(AGL))
    return f'<g fill="{B}" transform="translate({x} {y}) scale({w/1416:.4f}) translate(-11580.06 -3436.8)">{p}</g>'
RB = re.sub(r"^.*?<svg", "<svg", (F / "rebrannd-wordmark.svg").read_text(encoding="utf8"), flags=re.S)

# ---------- Portada: JULIAN y AGL a un mismo ancho; las estrellas de los ojos viven en los bordes ----------
X0, X1 = 150, 1130; A = X1 - X0
css = f""".l{{animation:sube 1.1s {EASE} both}}@keyframes sube{{from{{transform:translateY(105%)}}}}
.j{{animation:baja 1.1s {EASE} both}}@keyframes baja{{from{{transform:translateY(-105%)}}}}
.f{{animation:entra 1s {EASE} .7s both}}@keyframes entra{{from{{opacity:0;transform:translateY(20px)}}}}
.s{{animation:sello .7s {EASE} 1.1s both}}@keyframes sello{{from{{opacity:0;transform:scale(1.35)}}}}
.t{{animation:titila 5s ease-in-out infinite}}@keyframes titila{{50%{{transform:scale(.3) rotate(45deg)}}}}
.g{{animation:gira 14s ease-in-out infinite}}@keyframes gira{{50%{{transform:rotate(45deg) scale(.86)}}}}"""
cielo = [(0,0,200,V,"g"),(1280,720,240,V,"g"),(1280,120,120,B,"g"),(0,610,120,B,"g"),
         (72,300,44,V,"t"),(1210,392,50,V,"t"),(104,420,17,B,"t"),(1178,262,16,B,"t"),(300,42,18,B,"t"),(640,34,11,V,"t"),(1010,44,24,V,"t"),(250,686,22,V,"t"),(700,690,13,B,"t"),(960,688,17,V,"t")]
cuerpo = "".join(estrella(x, y, r, c, f'class="{k}" style="animation-delay:-{i*1.3:.1f}s"') for i, (x, y, r, c, k) in enumerate(cielo))
gl, cm, upm = ANCHA
def caja(c):
    p = BoundsPen(gl); gl[cm[ord(c)]].draw(p); return p.bounds
izq = caja("J")[0]; der = gl[cm[ord("N")]].width - caja("N")[2]
s = A / (ancho("JULIAN", 1, ANCHA) - (izq + der) / upm); alto = caja("I")[3] / upm * s
y1 = 82 + alto; y2 = y1 + 28; ha = A * 357 / 1416; y3 = y2 + ha + 32
cuerpo += f'<clipPath id="u"><rect x="{X0-4}" y="76" width="{A+8}" height="{alto+12:.0f}"/></clipPath><g clip-path="url(#u)">' + texto("JULIAN", X0 - izq/upm*s, round(y1), s, B, f=ANCHA, letras='class="l" style="animation-delay:{i}0ms"') + "</g>"
cuerpo += f'<clipPath id="w"><rect x="{X0-4}" y="{y2-6:.0f}" width="{A+8}" height="{ha+12:.0f}"/></clipPath><g clip-path="url(#w)">' + agl(X0, round(y2), A, 'class="l" style="animation-delay:.{i}5s"') + "</g>"
sl = ancho("SAY LESS", 52, ANCHA) + 60
cuerpo += f'<g class="s"><rect x="{X1-sl:.0f}" y="{y3:.0f}" width="{sl:.0f}" height="92" fill="{B}"/>{texto("SAY LESS", X1-sl/2, round(y3+65), 52, N, "c", f=ANCHA)}</g>'
cuerpo += texto("Perfect is my first draft.", X0, round(y3+40), 43, B, "i", 'class="f"') + texto("Founder and CEO of REBRANND", X0, round(y3+86), 30, B, "i", 'class="f"')
print("alto util", y3 + 92)
guardar("portada.svg", 1280, 720, "Julian, AGL. Perfect is my first draft. Founder and CEO of REBRANND. Say less.", css, cuerpo)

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
cinta("tools-build.svg", ["Claude Code", "TypeScript", "Python", "Astro", "Electron", "Supabase", "Netlify", "Google Workspace"], B, N, False)

# ---------- Botones ----------
for n, t, c in [("b-book", "Book a call", V), ("b-web", "rebrannd.com", N), ("b-behance", "Behance", N), ("b-linkedin", "LinkedIn", N)]:
    w = round(ancho(t, 26) + 56)
    (OUT / f"{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="56" viewBox="0 0 {w} 56" role="img" aria-label="{t}"><rect x="1.5" y="1.5" width="{w-3}" height="53" rx="6" fill="{c}" stroke="{B}" stroke-width="{0 if c == V else 1.5}"/>{texto(t, 28, 37, 26)}</svg>', encoding="utf8")
