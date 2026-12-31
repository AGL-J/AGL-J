"""Suma a dias.json los días de trabajo con Claude en este computador. Solo guarda fecha y cantidad de mensajes, nunca su texto.
Se corre a mano: GitHub no puede leer los chats del PC."""
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

vistos, claude = set(), Counter()
for f in (Path.home() / ".claude/projects").glob("*/*.jsonl"):
    with open(f, encoding="utf8", errors="ignore") as lineas:
        for l in lineas:
            if '"type":"user"' not in l or '"tool_result"' in l or '"isMeta":true' in l or '"isSidechain":true' in l: continue
            try: d = json.loads(l)
            except ValueError: continue
            if d.get("type") != "user" or not d.get("timestamp") or d.get("uuid") in vistos: continue   # un chat continuado repite mensajes
            vistos.add(d.get("uuid"))
            claude[datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone().date().isoformat()] += 1

# Días viejos cuyos chats ya no están: Claude Code guarda su total de mensajes (suyos y de Claude; unos 20 por cada uno suyo)
viejo = Path.home() / ".claude/stats-cache.json"
if viejo.exists():
    for d in json.loads(viejo.read_text(encoding="utf8")).get("dailyActivity", []):
        if d["date"] not in claude and d["messageCount"]: claude[d["date"]] = max(1, d["messageCount"] // 20)

archivo = Path(__file__).parent / "dias.json"
dias = json.loads(archivo.read_text())
for d, n in claude.items(): dias[d] = max(dias.get(d, 0), n)
archivo.write_text(json.dumps(dict(sorted(dias.items())), indent=0) + "\n")
print(len(claude), "días con Claude, desde", min(claude), "·", len(dias), "días en total")
