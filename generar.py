"""Dibuja las piezas animadas del perfil. Uso: python generar.py <carpeta con las fuentes de marca>
Todo texto se convierte en trazo: GitHub no carga fuentes dentro de un SVG."""
import base64, io, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image

F = Path(sys.argv[1]); OUT = Path(__file__).parent / "assets"; OUT.mkdir(exist_ok=True)
fuente = TTFont(F / "cal-sans.woff2"); GL, CM, UPM = fuente.getGlyphSet(), fuente.getBestCmap(), fuente["head"].unitsPerEm
N, B, V = "#000", "#fff", "#5b1117"   # negro, blanco y vino del ojo de AGL
EASE = "cubic-bezier(.22,1,.36,1)"
# La estrella de los ojos de AGL
ESTRELLA = ("M-13-232Q-10-243 0-243Q10-243 13-232L39-83Q44-58 60-52L166-16Q175-12 175 0Q175 12 166 16L60 52Q44 58 39 83"
            "L13 232Q10 243 0 243Q-10 243-13 232L-39 83Q-44 58-60 52L-166 16Q-175 12-175 0Q-175-12-166-16L-60-52Q-44-58-39-83Z")

def ancho(t, s): return sum(GL[CM[ord(c)]].width for c in t) * s / UPM

def texto(t, x, y, s, color=B, ancla="i", extra=""):
    e = s / UPM; x -= {"i": 0, "c": .5, "f": 1}[ancla] * ancho(t, s); d = []
    for c in t:
        g = GL[CM[ord(c)]]; p = SVGPathPen(GL, ntos=lambda n: str(round(n))); g.draw(p)
        if p.getCommands(): d.append(f'<path transform="translate({round((x)/e)} 0)" d="{p.getCommands()}"/>')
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

# ---------- Portada ----------
im = Image.open(F / "agl-logo-negativo.png").convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((760, 760))
b = io.BytesIO(); im.save(b, "WEBP", quality=90); cara = base64.b64encode(b.getvalue()).decode()
ah = 460; aw = ah * im.width / im.height
letras = re.findall(r'<path d="([^"]+)"', (F / "agl-texto.svg").read_text(encoding="utf8"))
letras = [letras[i] for i in range(3)]
wm = "".join(f'<path class="l" style="animation-delay:{.12*i:.2f}s" d="{d}"/>' for i, d in enumerate(letras))
cielo = [(596,70,15,B),(700,150,9,V),(640,470,11,B),(1222,92,17,B),(1236,430,24,V),(728,56,20,V),(1180,500,9,B),(80,64,13,V),(330,52,8,B),(480,496,16,V)]
css = f""".l{{animation:sube 1.1s {EASE} both}}@keyframes sube{{from{{transform:translateY(110%)}}}}
.f{{animation:entra 1.2s {EASE} both}}@keyframes entra{{from{{opacity:0;transform:translateY(24px)}}}}
.t{{animation:titila 5s ease-in-out infinite}}@keyframes titila{{50%{{transform:scale(.25) rotate(45deg);opacity:.35}}}}
.c{{animation:flota 7s ease-in-out infinite}}@keyframes flota{{50%{{transform:translateY(-14px)}}}}
.g{{animation:late 7s ease-in-out infinite}}@keyframes late{{50%{{transform:scale(1.07) rotate(4deg)}}}}"""
esc = 560 / 1416
cuerpo = "".join(estrella(x, y, r, c, f'class="t" style="animation-delay:-{i*.7:.1f}s"') for i, (x, y, r, c) in enumerate(cielo))
cuerpo += estrella(965, 270, 330, V, 'class="g"')
cuerpo += f'<image class="c" x="{965-aw/2:.0f}" y="{275-ah/2:.0f}" width="{aw:.0f}" height="{ah}" href="data:image/webp;base64,{cara}"/>'
cuerpo += f'<clipPath id="w"><rect x="70" y="112" width="580" height="150"/></clipPath><g clip-path="url(#w)"><g fill="{B}" transform="translate(72 116) scale({esc:.4f}) translate(-11580.06 -3436.8)">{wm}</g></g>'
for i, l in enumerate(["Obsesionado con construir.", "Nunca satisfecho."]):
    cuerpo += texto(l, 72, 336 + i * 58, 46, B, "i", f'class="f" style="animation-delay:{.5+.15*i:.2f}s"')
cuerpo += f'<g class="f" style="animation-delay:.9s"><rect x="72" y="428" width="{ancho("Say less.", 34)+48:.0f}" height="60" rx="6" fill="{V}"/>{texto("Say less.", 96, 469, 34)}</g>'
guardar("portada.svg", 1280, 540, "AGL. Obsesionado con construir. Nunca satisfecho. Say less.", css, cuerpo)

# ---------- Tarjetas: en cada una la estrella hace lo que hace el proyecto ----------
W, H = 640, 420
def tarjeta(nombre, titulo, linea, css, dibujo):
    guardar(nombre, W, H, f"{titulo}: {linea}", css, dibujo + texto(titulo, 36, 356, 46) + texto(linea, 36, 392, 25))
loop = "infinite both"

# Asistente: el panel se abre y la voz responde
barras = "".join(f'<rect class="v" style="animation-delay:-{i*.17:.2f}s" x="{286+i*22}" y="112" width="10" height="68" rx="5" fill="{B}"/>' for i in range(9))
tarjeta("asistente.svg", "AGL", "Asistente de voz para el PC",
    f".v{{animation:v 1.3s ease-in-out infinite}}@keyframes v{{0%,100%{{transform:scaleY(.18)}}50%{{transform:scaleY(1)}}}}.o{{animation:o 6s {EASE} infinite}}@keyframes o{{0%,42%,50%,100%{{transform:scaleY(1)}}46%{{transform:scaleY(.06)}}}}",
    f'<rect x="120" y="76" width="400" height="140" rx="70" fill="{V}"/>' + estrella(206, 146, 50, B, 'class="o"') + barras)

# Webs: una página que baja dentro del navegador
bloques = f'<rect x="150" y="104" width="190" height="26" rx="4"/><rect x="150" y="142" width="130" height="26" rx="4"/><rect x="150" y="300" width="100" height="70" rx="4"/><rect x="270" y="300" width="100" height="70" rx="4"/><rect x="390" y="300" width="100" height="70" rx="4"/>'
tarjeta("web.svg", "rebrannd.com", "Web, planes y reservas",
    f".p{{animation:p 9s {EASE} infinite}}@keyframes p{{0%,30%{{transform:translateY(0)}}45%,80%{{transform:translateY(-196px)}}95%,100%{{transform:translateY(0)}}}}",
    f'<rect x="110" y="42" width="420" height="250" rx="12" fill="{B}"/><path d="M110 82H530" stroke="{N}" stroke-width="3"/>' + "".join(estrella(136+i*26, 62, 11, V) for i in range(3))
    + f'<clipPath id="n"><rect x="112" y="84" width="416" height="206"/></clipPath><g clip-path="url(#n)"><g class="p" fill="{N}">{bloques}{estrella(428, 178, 78, V)}<rect x="150" y="196" width="120" height="40" rx="5" fill="{V}"/><rect x="150" y="394" width="340" height="76" rx="6" fill="{V}"/></g></g>')

# Pardus: la prenda gira y muestra su otra piel
manchas = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in [(-60,-8,13),(-26,12,10),(20,-14,12),(62,6,13),(0,-80,11),(-8,64,12),(18,120,8),(-12,-140,7),(0,8,8),(100,2,8),(-104,2,8)])
tarjeta("pardus.svg", "PARDUS", "Web 3D: una prenda, dos pieles",
    ".a{animation:a 6s ease-in-out infinite}.b{animation:b 6s ease-in-out infinite}@keyframes a{0%,35%,100%{transform:scaleX(1)}50%,85%{transform:scaleX(0)}}@keyframes b{0%,42%,93%,100%{transform:scaleX(0)}50%,85%{transform:scaleX(1)}}",
    f'<g transform="translate(320 166) scale(.58)"><path class="a" fill="{V}" d="{ESTRELLA}"/><g class="b"><path fill="{B}" d="{ESTRELLA}"/><g fill="{N}">{manchas}</g></g></g>')

# Sistemas: el turno libre se ocupa
celdas = ""
for f in range(3):
    for c in range(6):
        x, y = 128 + c * 66, 62 + f * 76
        lleno = (f, c) in {(0,1),(0,4),(1,0),(1,5),(2,2),(2,3)}
        celdas += f'<rect x="{x}" y="{y}" width="54" height="64" rx="6" fill="{B if lleno else N}" stroke="{B}" stroke-width="3"/>'
tarjeta("sistemas.svg", "Sistemas", "Citas, pedidos y asistente de chat",
    f".s{{animation:s 6s {EASE} infinite}}@keyframes s{{0%,12%{{transform:translate(170px,60px) rotate(90deg)}}40%,88%{{transform:translate(0,0)}}100%{{transform:translate(170px,60px) rotate(90deg)}}}}.k{{animation:k 6s {EASE} infinite}}@keyframes k{{0%,30%,96%,100%{{transform:scale(0)}}42%,90%{{transform:scale(1)}}}}",
    celdas + f'<rect class="k" x="326" y="138" width="54" height="64" rx="6" fill="{V}"/><g class="s">{estrella(353, 170, 34, B)}</g>')

# Randomixxer: dos poderes chocan y se funden
chispas = "".join(f'<g transform="rotate({a} 320 160)"><rect class="r" x="314" y="20" width="12" height="46" rx="6" fill="{B}"/></g>' for a in range(0, 360, 45))
tarjeta("randomixxer.svg", "RANDOMIXXER", "Arena de Roblox con fusiones",
    ".i{animation:i 4s cubic-bezier(.7,0,.3,1) infinite}.d{animation:d 4s cubic-bezier(.7,0,.3,1) infinite}@keyframes i{0%{transform:translateX(-190px)}45%,75%{transform:translateX(0) rotate(180deg)}100%{transform:translateX(-190px)}}@keyframes d{0%{transform:translateX(190px)}45%,75%{transform:translateX(0) rotate(-90deg)}100%{transform:translateX(190px)}}.r{animation:r 4s ease-out infinite}@keyframes r{0%,42%{transform:scaleY(0);opacity:1}52%{transform:scaleY(1);opacity:1}70%,100%{transform:scaleY(0);opacity:0}}",
    chispas + f'<g class="i">{estrella(320, 160, 88, V)}</g><g class="d">{estrella(320, 160, 72, B)}</g>')

# RAWTTH: su propio nombre, revelado por la estrella
rw = re.search(r'<svg[^>]*>(.*)</svg>', (F / "rw-nombre.svg").read_text(encoding="utf8"), re.S).group(1)
tarjeta("rawtth.svg", "RAWTTH", "Marca de ropa propia",
    f".q{{animation:q 7s {EASE} infinite}}@keyframes q{{0%,8%{{transform:translateX(0)}}35%,80%{{transform:translateX(720px)}}100%{{transform:translateX(0)}}}}.z{{animation:z 7s ease-in-out infinite}}@keyframes z{{50%{{transform:rotate(180deg)}}}}",
    f'<svg x="60" y="130" width="520" height="72" viewBox="0 2087 5171 715" fill="{B}" fill-rule="evenodd">{rw}</svg><g class="q"><rect x="50" y="110" width="680" height="112" fill="{N}"/><g class="z">{estrella(66, 166, 74, V)}</g></g>')

# ---------- Cinta de herramientas ----------
x, cinta = 0, ""
for i, t in enumerate(["JavaScript", "TypeScript", "Python", "Astro", "Three.js", "Electron", "Remotion", "Luau", "Supabase", "Claude Code"]):
    cinta += texto(t, x, 72, 42); x += ancho(t, 42) + 46
    cinta += estrella(round(x), 57, 24, B); x += 46
guardar("herramientas.svg", 1280, 114, "Herramientas: JavaScript, TypeScript, Python, Astro, Three.js, Electron, Remotion, Luau, Supabase y Claude Code",
    f".x{{animation:x 36s linear infinite}}@keyframes x{{to{{transform:translateX(-{x:.0f}px)}}}}",
    f'<rect width="1280" height="114" fill="{V}"/><g class="x">{cinta}<g transform="translate({x:.0f} 0)">{cinta}</g></g>')

# ---------- Botones ----------
for n, t, c in [("b-reservar", "Agenda conmigo", V), ("b-web", "rebrannd.com", N), ("b-behance", "Behance", N), ("b-linkedin", "LinkedIn", N)]:
    w = round(ancho(t, 26) + 56)
    (OUT / f"{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="56" viewBox="0 0 {w} 56" role="img" aria-label="{t}"><rect x="1.5" y="1.5" width="{w-3}" height="53" rx="6" fill="{c}" stroke="{B}" stroke-width="{0 if c == V else 1.5}"/>{texto(t, 28, 37, 26)}</svg>', encoding="utf8")
