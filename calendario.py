"""Calendario de días trabajados: solo estrellas, más grandes si hubo más trabajo.
dias.json guarda commits o mensajes con Claude por día (dias_claude.py). Aquí se le suma lo que GitHub muestre en público (nunca baja un día ya guardado)."""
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

X, Y, PX, PY, COLS = 150, 176, 62, 50, 18
hoy = date.fromisoformat(os.environ.get("HOY", date.today().isoformat()))
inicio = hoy - timedelta(days=(hoy.weekday() + 1) % 7 + 7 * (COLS - 1))   # domingo con el que abre la primera semana
def radio(n): return 7 if not n else 15 if n < 5 else 20 if n < 12 else 25 if n < 25 else 31

css = (f".e{{animation:e .9s {EASE} both}}@keyframes e{{from{{opacity:0;transform:scale(0) rotate(-90deg)}}}}"
       ".b{animation:b 4s ease-in-out infinite}@keyframes b{50%{transform:scale(.72)}}")
cuerpo, total, mes = "", 0, None
for i in range((hoy - inicio).days + 1):
    d = inicio + timedelta(days=i); n = dias.get(d.isoformat(), 0); c, f = divmod(i, 7); total += bool(n)
    if f == 0 and d.month != mes and c < COLS - 1 and (d + timedelta(days=7)).month == d.month:   # sin dos meses pegados
        mes = d.month; cuerpo += texto(d.strftime("%b"), X + c*PX, 128, 26, ancla="c")
    s = estrella(X + c*PX, Y + f*PY, radio(n), B if n else V, f'class="e" style="animation-delay:{c*.06 + f*.02:.2f}s"')
    cuerpo += f'<g class="b">{s}</g>' if d == hoy else s
for f, t in ((1, "Mon"), (3, "Wed"), (5, "Fri")): cuerpo += texto(t, 57, Y + f*PY + 9, 26)
cuerpo += texto(f"{total} DAYS BUILDING", 57, 74, 38, f=ANCHA) + texto("Last 4 months", 1223, 74, 28, ancla="f")
guardar("calendar.svg", 1280, 524, f"{total} days worked in the last 4 months", css, cuerpo)
print(total, "días")
