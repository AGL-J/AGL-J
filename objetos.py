"""Objetos de los botones, modelados con fórmulas (campos de distancia) y revelados con el mismo grano de las espinas."""
import numpy as np
from espinas import png, gaussian_filter

E = 2                 # píxeles por unidad de dibujo
AN, AL = 250, 180     # tamaño de cada objeto en el botón
def lienzo(an, al, e=2):
    global AN, AL, E, _x, _y
    AN, AL, E = an, al, e
    _x, _y = np.meshgrid((np.arange(int(an*e)) + .5)/e - an/2, al/2 - (np.arange(int(al*e)) + .5)/e)
lienzo(AN, AL)

# ---- piezas ----
largo = lambda *v: np.sqrt(sum(a*a for a in v))
def caja(p, m, r=0.):
    q = [abs(p[i]) - m[i] + r for i in range(3)]
    return largo(*[np.maximum(a, 0) for a in q]) + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - r
def tubo(p, r, m, eje=2, red=0.):
    o = [p[i] for i in range(3) if i != eje]; a, b = largo(*o) - r + red, abs(p[eje]) - m + red
    return np.minimum(np.maximum(a, b), 0) + largo(np.maximum(a, 0), np.maximum(b, 0)) - red
def cono(p, x0, x1, r0, r1):   # a lo largo de x
    t = np.clip((p[0]-x0)/(x1-x0), 0, 1); return np.maximum(largo(p[1], p[2]) - (r0+(r1-r0)*t), np.maximum(x0-p[0], p[0]-x1))*.8
def poligono(x, y, v):
    d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for i in range(len(v)):
        (ax, ay), (bx, by) = v[i], v[i-1]; ex, ey = bx-ax, by-ay; wx, wy = x-ax, y-ay
        t = np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey), 0, 1); d = np.minimum(d, (wx-ex*t)**2+(wy-ey*t)**2)
        c = np.stack([y >= ay, y < by, ex*wy > ey*wx]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s*np.sqrt(d)
def giro(p, ax=0, ay=0, az=0):
    x, y, z = p
    c, s = np.cos(az), np.sin(az); x, y = c*x+s*y, -s*x+c*y
    c, s = np.cos(ay), np.sin(ay); x, z = c*x+s*z, -s*x+c*z
    c, s = np.cos(ax), np.sin(ax); y, z = c*y+s*z, -s*y+c*z
    return x, y, z
ESTRELLA = [(0, 1), (.2, .24), (.72, 0), (.2, -.24), (0, -1), (-.2, -.24), (-.72, 0), (-.2, .24)]

COLOR = True   # los dibujos sobre el material solo se calculan al final
def foto(escena, escala, cx=0, cy=0, semilla=1, cuadros=3):
    """escena(p) -> (distancia, claridad del material). Cámara recta; luz de arriba a la izquierda."""
    global COLOR
    COLOR = False; X, Y = (_x-cx)/escala, (_y-cy)/escala; z = np.full(X.shape, 4.)
    vivos = np.arange(z.size); xs, ys, zs = X.ravel(), Y.ravel(), z.ravel()
    for _ in range(110):   # solo avanzan los puntos que aún no tocan nada
        d = escena((xs[vivos], ys[vivos], zs[vivos]))[0]; zs[vivos] -= np.clip(d, -.2, .3)*.85
        vivos = vivos[(abs(d) > .002) & (zs[vivos] > -4)]
        if not vivos.size: break
    toca = (abs(escena((X, Y, z))[0]) < .02) & (z > -4); h = .004; f = lambda a, b, c: escena((X+a, Y+b, z+c))[0]
    n = np.stack([f(h,0,0)-f(-h,0,0), f(0,h,0)-f(0,-h,0), f(0,0,h)-f(0,0,-h)]); n /= largo(*n)+1e-9
    luz = np.array([-.45, .72, .53]); dif = np.clip((n*luz[:, None, None]).sum(0), 0, 1)
    bri = np.clip((n*(luz+[0, 0, 1])[:, None, None]).sum(0)/np.sqrt(((luz+[0, 0, 1])**2).sum()), 0, 1)**28
    COLOR = True; tono = escena((X, Y, z))[1]*(dif*.95+.06) + bri*.6
    return revelar(toca, tono, semilla, cuadros)

def revelar(toca, tono, semilla, cuadros=3):
    az = np.random.default_rng(semilla); t = np.clip((tono-.12)/.72, 0, 1); t = t*t*(3-2*t)
    # contorno negro: separa el objeto del rojo
    borde = gaussian_filter(toca.astype(float), 1.6) > .12
    return [png(toca | borde, toca & (t > az.random(t.shape)*.96+.02)) for _ in range(cuadros)]

def une(*c):
    d, m = c[0]
    for e, k in c[1:]: m = np.where(e < d, k, m); d = np.minimum(d, e)
    return d, m

# ---- objetos ----
def diana():
    def s(p):
        q = giro(p, .12, .5); r = largo(q[0], q[1]); return tubo(q, 1.12, .12, 2, .04), np.where(r < .16, 1., np.where((r*4.6).astype(int) % 2 == 0, .1, 1.))
    return foto(s, 82, 26, -4, 1)
def dardo():
    def s(p):
        x, y, z = giro(p, 0, .62, -.5); q = (-x+.02, y, z)   # la punta queda en el origen
        cuerpo = tubo((q[0]-.72, y, z), .1+.012*np.sign(np.sin(q[0]*46)), .32, 0, .02)
        a = np.clip((q[0]-1.3)/.25, 0, 1)*np.clip((1.95-q[0])/.12+.55, 0, 1); alto = .34*a
        aleta = np.minimum(*[np.maximum(np.maximum(abs(u)-.018, abs(v)-alto), abs(q[0]-1.62)-.33) for u, v in ((y+z, y-z), (y-z, y+z))])*.6
        return une((cono(q, 0, .42, .004, .035), 1.), (cuerpo, .8), (tubo((q[0]-1.2, y, z), .045, .3, 0), .35), (aleta, 1.))
    return foto(s, 82, 26, -4, 2)
def cursor():
    v = [(-.62, 1.02), (-.62, -.72), (-.2, -.34), (.1, -1.0), (.42, -.86), (.13, -.2), (.68, -.2)]
    def s(p):
        x, y, z = giro(p, -.32, .55, .12); d = poligono(x, y, v); w = abs(z)-.2
        return largo(np.maximum(d+.05, 0), np.maximum(w+.05, 0)) + np.minimum(np.maximum(d, w), 0) - .05, np.where((z > .1) & (d < -.09), 1., .55)
    return foto(s, 78, 6, 2, 3)
def camara():
    def s(p):
        q = giro(p, .2, .42, .1); x, y, z = q; L = (x-.12, y+.06, z)
        R = largo(L[0], L[1])
        lente = np.maximum(tubo((L[0], L[1], z-.5), .5, .34, 2, .03), -tubo((L[0], L[1], z-.9), .38, .16))
        vidrio = largo(L[0], L[1], z-.42)-.42
        return une((caja(q, (1.12, .68, .3), .1), np.where(abs(y+.05) < .4, .22, 1.)), (caja((x-.12, y-.76, z), (.36, .16, .24), .06), .95),
                   (tubo((x+.75, y-.74, z), .15, .09, 1, .03), 1.), (lente, np.where((R > .4) & (z > .8), 1., np.where((z*16).astype(int) % 2 == 0, .9, .3))), (vidrio, .2),
                   (caja((x+.78, y-.42, z-.3), (.17, .09, .04), .02), 1.))
    return foto(s, 76, 8, -8, 4)
def borrador():
    def hoja(p, a, dx, dz):
        q = giro((p[0]-dx, p[1], p[2]-dz), -.5, .42, a); x, y, _ = q
        if not COLOR: return caja(q, (.72, .98, .012), .01), 1.
        raya = ((abs((y+.35) % .2-.1) < .022) & (y < -.05) & (abs(x) < .5)) | (abs(poligono((x+.02)*2.6, (y-.42)*2.6, ESTRELLA)) < .09)
        return caja(q, (.72, .98, .012), .01), np.where(raya, .0, 1.)
    def s(p):
        x, y, z = giro((p[0]-.42, p[1]+.12, p[2]-.75), .2, -.35, .95); r = np.maximum(abs(y), abs(y)*.5+abs(z)*.866)
        palo = np.maximum(r-.13, abs(x-.35)-.75)*.85
        return une(hoja(p, .3, -.16, -.35), hoja(p, .08, -.05, -.17), hoja(p, -.14, .05, 0), (palo, np.where(x > .92, .95, np.where(x > .78, .25, .6))), (cono((x, y, z), -.78, -.4, .006, .135), np.where(x < -.64, .02, 1.)))
    return foto(s, 80, 2, 0, 5)
def curva(v, n=4):
    """Cierra los puntos en una curva suave (Catmull-Rom)."""
    v = np.array(v, float); a, b, c, d = np.roll(v, 1, 0), v, np.roll(v, -1, 0), np.roll(v, -2, 0)
    return np.concatenate([[(2*b[i] + (c[i]-a[i])*t + (2*a[i]-5*b[i]+4*c[i]-d[i])*t*t + (3*b[i]-a[i]-3*c[i]+d[i])*t**3)/2 for t in np.arange(n)/n] for i in range(len(v))])
ARRIBA = [[(116,-4),(116,25),(120,40),(126,44),(131,32),(131,5),(128,-9),(120,-10)],
          [(53,-7),(53,30),(57,50),(66,61),(76,58),(84,44),(86,20),(85,-6),(82,-10),(68,-11),(56,-10)],
          [(1,-6),(1,50),(8,66),(20,76),(34,74),(45,60),(50,40),(51,15),(50,-5),(47,-10),(26,-11),(4,-10)],
          [(88,-6),(87,25),(91,50),(99,63),(107,60),(113,42),(114,15),(112,-4),(109,-14),(101,-34),(94,-14),(90,-7)]]   # colmillo
ABAJO = [[(82,-20),(85,-48),(91,-60),(98,-60),(105,-46),(108,-18),(95,-10)],
         [(54,-14),(54,-52),(60,-69),(68,-76),(76,-69),(80,-48),(79,-18),(67,-10)],
         [(27.5,-14),(27.5,-50),(32,-63),(40,-68),(47,-63),(51.5,-48),(51.5,-14),(39,-10)],
         [(1,-14),(1,-50),(6,-61),(13,-65),(20,-61),(24.5,-49),(25,-14),(13,-10)]]
def grills():
    """Boca cerrada: fundas de metal pulido pegadas unas a otras, con el colmillo apenas en punta."""
    x, y = _x*1.1, _y*1.1 - 1; az = np.random.default_rng(12)
    ruido = lambda k: (lambda r: (r-r.mean())/r.std())(gaussian_filter(az.random(x.shape), k)); onda = ruido(16)
    toca = (abs(x) < 106) & (abs(y+11) < 6); tono = np.zeros(x.shape)   # sombra entre las dos filas
    for fila in (ABAJO, ARRIBA):
        for puntos in fila:
            for l in (-1, 1):
                v = curva([(l*a, b) for a, b in puntos][::l]); d = poligono(x, y, v); dentro = d < 0
                (x0, y0), (x1, y1) = v.min(0), v.max(0); u = (2*(x-x0)/(x1-x0)-1)*l; q = (y1-y)/(y1-y0)
                g = 4.5 if puntos is ARRIBA[-1] else 1.4   # el colmillo se despega de los dientes de abajo
                gota = lambda a, b, c, g: abs(u - c - .18*np.sin(q*5 + x0) - .05*onda) < g*np.sqrt(np.clip((q-a)*(b-q), 0, 1))*2/(b-a)
                if fila is ARRIBA:   # cielo blanco, panel gris que se va a negro y filo brillante
                    corte = .47 + .05*onda + .08*u; t = np.where(q < corte, 1.05 - .3*q, .8 - 1.25*(q-corte))
                    if puntos is ARRIBA[-1]: t = np.where(u < .45, 1.15 - .2*q, t + .3)   # el colmillo queda claro hasta la punta
                    t = np.where(gota(.5, 1., .5, .24), .02, t); t = np.where(gota(.3, .86, -.45, .13), 1., t)
                    t = np.where((puntos is not ARRIBA[-1]) & (q > .7) & (d < -1.5) & (d > -4) & (poligono(x, y-3.4, v) > 0), 1., t)
                else:                # sombra del labio arriba, un reflejo negro que baja y base blanca
                    t = np.clip(.05 + 2.3*q, 0, 1); t = np.where(gota(.24, .8, .28, .2), .02, t)
                t = t - .75*np.clip((d + 7)/7, 0, 1)*np.clip(u*2.2, 0, 1) - .35*np.clip((d + 4)/4, 0, 1)*(q < .6)   # canto en sombra
                tono = np.where(dentro, np.clip(t, 0, 1), np.where(d < g, 0, tono)); toca = toca | (d < 1.4)
    return revelar(toca, tono, 6)
def huella():
    x, y = _x/62, _y/62; c, s = np.cos(.22), np.sin(.22); x, y = c*x+s*y, -s*x+c*y; az = np.random.default_rng(7)
    ruido = gaussian_filter(az.random(x.shape), 9); ruido = (ruido-ruido.mean())/ruido.std()
    otro = gaussian_filter(az.random(x.shape), 22); otro = (otro-otro.mean())/otro.std()
    v = y-.2; r = largo(x*1.25+v*.12, np.where(v > 0, v, v*.5))+ruido*.018+otro*.04
    surco = np.sin(r*50); corte = gaussian_filter(az.random(x.shape), 2.4); corte = (corte-corte.mean())/corte.std()
    toca = (largo(x/.98, y/1.32) < 1+ruido*.02) & (surco > -.25) & (corte > -1.5)
    return revelar(toca, np.clip(surco*.75+.3+corte*.12, 0, 1)*np.clip(1.25-largo(x+.3, y-.5)*.42, 0, 1), 7)
