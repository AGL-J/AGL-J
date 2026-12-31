"""Calendario de días trabajados: cada día es una estrella y otra se las va comiendo.
dias.json guarda commits por día. Aquí se le suma lo que GitHub muestre en público (nunca baja un día ya guardado)."""
import json, os, urllib.request
from datetime import date, timedelta
from pathlib import Path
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

PASO, X, Y, COLS = 45, 78, 146, 26
hoy = date.fromisoformat(os.environ.get("HOY", date.today().isoformat()))
inicio = hoy - timedelta(days=(hoy.weekday() + 1) % 7 + 7 * (COLS - 1))   # domingo con el que abre la primera semana
def nivel(n): return 0 if not n else 1 if n < 4 else 2 if n < 12 else 3 if n < 30 else 4
celdas = {((d := inicio + timedelta(days=i)) - inicio).days: nivel(dias.get(d.isoformat(), 0)) for i in range((hoy - inicio).days + 1)}
activos = {(i // 7, i % 7): n for i, n in celdas.items() if n}

# Ruta: recorre entera cada semana con trabajo y pasa de largo por las vacías
ruta, fila, llega, largo = [(-3, 3)], 3, {}, 0
def ir(c, f):
    global largo
    c0, f0 = ruta[-1]; largo += abs(c - c0) + abs(f - f0); ruta.append((c, f)); marcas.append(largo)
marcas = [0]
for c in range(COLS):
    ir(c, fila)
    if any(a == c for a, _ in activos):
        for meta in ((0, 6) if fila < 3 else (6, 0)):   # al borde cercano y luego al otro
            d0, f0 = largo, fila
            ir(c, meta)
            for f in range(min(f0, meta), max(f0, meta) + 1): llega.setdefault((c, f), d0 + abs(f - f0))
            fila = meta
ir(COLS + 6, fila)
assert set(activos) <= set(llega), "la estrella debe pasar por todos los días trabajados"

T = round(largo * .12, 1)
pasos = "".join(f"{m/largo*100:.2f}%{{transform:translate({X+c*PASO}px,{Y+f*PASO}px)}}" for (c, f), m in zip(ruta, marcas))
css = (f".h{{animation:h {T}s linear infinite}}@keyframes h{{{pasos}}}.d{{animation:d {T}s linear infinite}}"
       "@keyframes d{0%{transform:scale(1)}1.2%,50%{transform:scale(0)}54%,100%{transform:scale(1)}}")
cuerpo = "".join(f'<circle cx="{X+i//7*PASO}" cy="{Y+i%7*PASO}" r="4" fill="{V}"/>' for i, n in celdas.items() if not n)
for (c, f), n in activos.items():
    cuerpo += estrella(X + c*PASO, Y + f*PASO, [0, 13, 19, 25, 31][n], B, f'class="d" style="animation-delay:{llega[c, f]/largo*T - T:.2f}s"')
for k, r in reversed(list(enumerate([52, 36, 29, 22, 16]))):
    borde = f' stroke="{B}" stroke-width="20" paint-order="stroke"' if k == 0 else ""
    # sin animación (reducir movimiento) la estrella queda fuera del marco
    cuerpo += f'<g class="h" transform="translate(-90 -90)" style="transform-box:view-box;transform-origin:0 0;animation-delay:{k*.2 - T:.2f}s"><g transform="scale({r/243:.4f})"{borde}><path fill="{V}" d="{ESTRELLA}"/></g></g>'
total = len(activos)
cuerpo += texto(f"{total} DAYS BUILDING", 57, 74, 38, f=ANCHA) + texto("Last 6 months", 1223, 74, 28, ancla="f")
guardar("calendar.svg", 1280, 468, f"{total} days worked in the last 6 months", css, cuerpo)
print(total, "días ·", T, "s por vuelta")
