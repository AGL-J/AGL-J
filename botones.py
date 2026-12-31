"""Botones del perfil: cada uno lleva el objeto que lo representa. Uso: python botones.py (tarda cerca de medio minuto)"""
from concurrent.futures import ProcessPoolExecutor
import espinas, objetos
from base import *

BW, BH, OX = 640, 180, 390   # el objeto ocupa el borde derecho
def capa(cuadros, clase=""):
    return f'<g {clase and f"""class="{clase}" """}><svg x="{OX}" width="{objetos.AN}" height="{objetos.AL}">{grabado(cuadros, objetos.AN, objetos.AL)}</svg></g>'

# archivo, título, línea, objetos (de atrás hacia delante), movimiento, dibujo extra
BOTONES = [
    ("b-book", "BOOK A CALL", "30 minutes with me", [("diana", "h"), ("dardo", "o")],
     "@keyframes o{0%{transform:translate(-190px,-110px);opacity:0}4%{opacity:1}9%,94%{transform:none;opacity:1}100%{transform:none;opacity:0}}@keyframes h{0%,8.5%,16%,100%{transform:none}10%{transform:translate(5px,3px)}12.5%{transform:translate(-2px,-1px)}}", ""),
    ("b-web", "REBRANND.COM", "My agency", [("cursor", "o")],
     "@keyframes o{0%,40%,100%{transform:none}20%{transform:translate(-14px,8px)}50%{transform:scale(.84)}58%{transform:scale(1.04)}64%{transform:none}}", ""),
    ("b-ig-agl", "@AGLFLOW", "Instagram, just me", [("grills_abajo", "a"), ("grills_arriba", "o")],   # muerde dos veces y brilla el colmillo
     "@keyframes o{0%,40%,50%,60%,100%{transform:translateY(-7px)}45%,55%{transform:translateY(9px)}}@keyframes a{0%,40%,50%,60%,100%{transform:translateY(5px)}45%,55%{transform:translateY(-6px)}}.x{animation:x 6.8s ease-in-out infinite}@keyframes x{0%,64%,84%,100%{transform:scale(0) rotate(-45deg)}74%{transform:scale(1)}}",
     estrella(OX + 62, 66, 34, B, 'class="x"')),
    ("b-ig-rebrannd", "@REBRANND.CO", "Instagram, the agency", [("camara", "o")],
     "@keyframes o{0%,49%,62%,100%{transform:none}52%{transform:translate(4px,5px) rotate(2deg)}}.x{animation:x 6s ease-out infinite}@keyframes x{0%,48%,64%,100%{transform:scale(0)}51%{transform:scale(1)}}",
     estrella(OX + 72, 64, 52, B, 'class="x" opacity="1"')),
    ("b-behance", "BEHANCE", "Case studies", [("borrador", "o")],
     "@keyframes o{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg) translateY(-4px)}}", ""),
    ("b-linkedin", "LINKEDIN", "Julian Aguilar", [("huella", "o")],
     "@keyframes o{0%,100%{transform:none}}.x{animation:x 4s ease-in-out infinite}@keyframes x{0%,100%{transform:translateY(0)}50%{transform:translateY(148px)}}",
     f'<rect class="x" x="{OX+48}" y="14" width="154" height="4" fill="{B}"/>'),
]

def dibuja(i):
    n, t, sub, objs, mueve, extra = BOTONES[i]
    noche = (lambda x, y: 0*x) if i == 0 else (lambda x, y: 1.25 - (x - 300)/190)
    fondo = "" if i == 0 else grabado(espinas.capas([], lambda x, y: 0*x, 3, 60 + i, noche, BH, BW), BW, BH)
    css = VIBRA + "".join(f".{c}{{animation:{c} {6 + i*.4:.1f}s ease-in-out infinite}}" for _, c in objs) + mueve
    # la estrella del destello solo aparece animada; sin movimiento no debe tapar el objeto
    if i in (2, 3): css += "@media(prefers-reduced-motion:reduce){.x{display:none}}"
    guardar(f"{n}.svg", BW, BH, f"{t}: {sub}", css, f'<rect width="{BW}" height="{BH}" fill="{ROJO}"/>' + fondo
            + "".join(capa(getattr(objetos, o)(), c) for o, c in objs) + extra
            + texto(t, 32, 92, min(38, 372/ancho(t, 1, ANCHA)), f=ANCHA) + texto(sub, 34, 134, 28))

if __name__ == "__main__":
    with ProcessPoolExecutor(3) as p: list(p.map(dibuja, range(len(BOTONES))))
