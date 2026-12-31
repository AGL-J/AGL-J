"""Calendario de días trabajados: solo estrellas, más grandes si hubo más trabajo.
dias.json guarda commits o mensajes con Claude por día (dias_claude.py). Aquí se le suma lo que GitHub muestre en público (nunca baja un día ya guardado)."""
import json, os, urllib.request
from datetime import date, timedelta
from pathlib import Path
import numpy as np
import espinas
from base import *

ARCHIVO = Path(__file__).parent / "dias.json"
dias = json.loads(ARCHIVO.read_text())
if clave := os.environ.get("GITHUB_TOKEN"):
    q = 'query{user(login:"AGL-J"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(), {"Authorization": f"Bearer {clave}"})
    semanas = json.load(urllib.request.urlopen(r, timeout=30))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    for d in (d for s in semanas for d in s["contributionDays"] if d["contributionCount"]):
        dias[d["date"]] = max(dias.get(d["date"], 0), d["contributionCount"])
    ARCHIVO.write_text(json.dumps(dict(sorted(dias.items())), indent=0) + "\n")

X, Y, PX, PY, COLS, ALTO = 164, 408, 60, 58, 18, 800
hoy = date.fromisoformat(os.environ.get("HOY", date.today().isoformat()))
inicio = hoy - timedelta(days=(hoy.weekday() + 1) % 7 + 7 * (COLS - 1))   # domingo con el que abre la primera semana
def radio(n): return 7 if not n else 16 if n < 5 else 21 if n < 12 else 26 if n < 25 else 31
def color(n): return V if not n else ROJO if n < 25 else B   # blanco: los días más fuertes

css = (f"{VIBRA}.e{{animation:e .8s {EASE} both}}@keyframes e{{from{{opacity:0;transform:scale(0) rotate(-90deg)}}}}"
       ".b{animation:b 3s ease-in-out infinite}@keyframes b{50%{transform:scale(.7)}}"
       ".r{animation:r 9s ease-in-out infinite}@keyframes r{0%,100%{transform:scale(1.02)}50%{transform:scale(1.02) translate(-6px,4px)}}"
       f".l{{animation:l 1s {EASE} both}}@keyframes l{{from{{opacity:0;transform:translateY(40px)}}}}")
rejilla, total, mes = "", 0, None
for i in range((hoy - inicio).days + 1):
    d = inicio + timedelta(days=i); n = dias.get(d.isoformat(), 0); c, f = divmod(i, 7); total += bool(n)
    if f == 0 and d.month != mes and c < COLS - 1 and (d + timedelta(days=7)).month == d.month:   # sin dos meses pegados
        mes = d.month; rejilla += texto(d.strftime("%b").upper(), X + c*PX - 18, 352, 24, f=ANCHA)
    s = estrella(X + c*PX, Y + f*PY, radio(n), color(n), f'class="e" style="animation-delay:{.3 + c*.05 + f*.02:.2f}s"')
    rejilla += f'<g class="b">{s}</g>' if d == hoy else s
for f, t in ((1, "Mon"), (3, "Wed"), (5, "Fri")): rejilla += texto(t, 62, Y + f*PY + 10, 28)

# Mismo cartel de la portada: rojo que se deshace en negro y espinas por detrás del número
suelto = lambda x, y: np.clip((abs(x - 640) - 300)/300, .15, 1)*.9
fondo = espinas.capas([[(-50,250,34),(90,190,26),(300,70,18),(520,120,20),(760,50,17),(980,110,22),(1150,60,28),(1340,130,40)]], suelto, 3, 21, lambda x, y: (y - 190)/128, ALTO)
titulo = f"{total} DAYS"; t = min(1156 / ancho(titulo, 1, ANCHA), 225)
cuerpo = f'<rect width="1280" height="{ALTO}" fill="{ROJO}"/><g class="r">{grabado(fondo, 1280, ALTO)}</g>'
cuerpo += texto(titulo, 56, 214, t, f=ANCHA, extra='class="l"') + texto("of building", 62, 272, 40, extra='class="l"') + texto("Last 4 months", 1218, 272, 40, ancla="f", extra='class="l"') + rejilla
guardar("calendar.svg", 1280, ALTO, f"{total} days worked in the last 4 months", css, cuerpo)
print(total, "días")
