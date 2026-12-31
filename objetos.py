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
def foto(escena, escala, cx=0, cy=0, semilla=1, cuadros=3, cromo=False):
    """escena(p) -> (distancia, claridad del material). Cámara recta; luz de arriba a la izquierda."""
    global COLOR
    COLOR = False; X, Y = (_x-cx)/escala, (_y-cy)/escala; z = np.full(X.shape, 4.)
    for _ in range(110): z = z - np.clip(escena((X, Y, z))[0], -.2, .3)*.85
    toca = (abs(escena((X, Y, z))[0]) < .02) & (z > -4); h = .004; f = lambda a, b, c: escena((X+a, Y+b, z+c))[0]
    n = np.stack([f(h,0,0)-f(-h,0,0), f(0,h,0)-f(0,-h,0), f(0,0,h)-f(0,0,-h)]); n /= largo(*n)+1e-9
    luz = np.array([-.45, .72, .53]); dif = np.clip((n*luz[:, None, None]).sum(0), 0, 1)
    bri = np.clip((n*(luz+[0, 0, 1])[:, None, None]).sum(0)/np.sqrt(((luz+[0, 0, 1])**2).sum()), 0, 1)**28
    COLOR = True; tono = escena((X, Y, z))[1]*(dif*.95+.06) + bri*.6
    if cromo:   # metal pulido: refleja un cielo de franjas claras y negras
        ry, rx = 2*n[2]*n[1], 2*n[2]*n[0]; cielo = .5 + .5*np.sin(ry*4.2 + rx*1.6 + .5)
        tono = escena((X, Y, z))[1]*np.clip(cielo**1.3*1.05 + .05, 0, 1) + bri*.9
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
def dientes(p, filas, y0, sentido, arco):
    """filas: (ángulo, ancho, largo, punta). Fundas de metal en herradura con curva de sonrisa; punta baja = colmillo."""
    x, y, z = p; y = y - .13*x*x; d = None
    for a, w, l, punta in filas:
        u, v = x - arco[0]*np.sin(a), z - arco[1]*np.cos(a); c, s = np.cos(a*.8), np.sin(a*.8); u, v = c*u - s*v, s*u + c*v
        h = sentido*(y0 - y); t = np.clip(h/l, 0, 1); k = np.maximum(1 - t**punta, .03); aw, av = w*k, .2*np.maximum(k, .1)**.7
        encia = -h - .16*np.clip(1 - (u/w)**2, 0, 1)   # borde redondo contra la encía
        e = np.maximum((((abs(u)/aw)**2.6 + (abs(v)/av)**2.6)**(1/2.6) - 1)*np.minimum(aw, av), np.maximum(h - l, encia))*.55
        d = e if d is None else np.minimum(d, e)
    return d
def grills(f, y0, sentido, arco, cy, semilla):
    f = f + [(-a, w, l, q) for a, w, l, q in f]
    return foto(lambda p: (dientes(giro(p, .06, .14, .03), f, y0, sentido, arco), 1.), 72, 0, cy, semilla, cromo=True)
def grills_arriba(): return grills([(1.22, .2, .5, 5), (.84, .25, 1.24, 1.5), (.47, .23, .58, 5), (.16, .25, .66, 5)], .66, 1, (1.32, .8), 0, 6)
def grills_abajo(): return grills([(1.15, .19, .32, 5), (.76, .2, .62, 1.5), (.43, .19, .36, 5), (.14, .19, .36, 5)], -.86, -1, (1.16, .7), 2, 8)
def huella():
    x, y = _x/62, _y/62; c, s = np.cos(.22), np.sin(.22); x, y = c*x+s*y, -s*x+c*y; az = np.random.default_rng(7)
    ruido = gaussian_filter(az.random(x.shape), 9); ruido = (ruido-ruido.mean())/ruido.std()
    otro = gaussian_filter(az.random(x.shape), 22); otro = (otro-otro.mean())/otro.std()
    v = y-.2; r = largo(x*1.25+v*.12, np.where(v > 0, v, v*.5))+ruido*.018+otro*.04
    surco = np.sin(r*50); corte = gaussian_filter(az.random(x.shape), 2.4); corte = (corte-corte.mean())/corte.std()
    toca = (largo(x/.98, y/1.32) < 1+ruido*.02) & (surco > -.25) & (corte > -1.5)
    return revelar(toca, np.clip(surco*.75+.3+corte*.12, 0, 1)*np.clip(1.25-largo(x+.3, y-.5)*.42, 0, 1), 7)

# ---- tarjetas ----
def columna():
    def s(p):
        x, y, z = giro(p, .3, .4); a = np.arctan2(z, x); R = .5 - .05*y
        fuste = np.maximum(largo(x, z) - R + .06*abs(np.sin(a*9))**.6, abs(y) - .95)*.7; q = (x, y, z)
        t = lambda yy, r, m: tubo((x, y-yy, z), r, m, 1, .04)
        return une((fuste, 1.), (t(1.02, .56, .06), 1.), (t(1.14, .68, .08), .9), (caja((x, y-1.31, z), (.78, .11, .78), .03), 1.), (t(-1.0, .6, .08), 1.), (t(-1.14, .72, .08), .9), (caja((x, y+1.32, z), (.84, .11, .84), .03), 1.))
    return foto(s, 84, -6, 2, 21)
def estrella3d(claro=1., semilla=22):
    def s(p):
        x, y, z = giro(p, -.18, .3, 0); d = poligono(x, y, ESTRELLA); return np.maximum(d, abs(z) - .03 - 1.5*np.clip(-d, 0, .3))*.5, claro
    return foto(s, 138, 0, 0, semilla, cromo=True)
def estrella_clara(): return estrella3d(1., 22)
def estrella_oscura(): return estrella3d(.34, 23)
def engrane(n, semilla, escala):
    def s(p):
        x, y, z = p; r, a = largo(x, y), np.arctan2(y, x)
        d2 = np.maximum(r - .86 - .14*np.clip(np.cos(a*n)*3, -1, 1), .2 - r); luz = np.minimum(abs(r-.5) - .17, 9)
        hueco = np.maximum(luz, .1 - abs(((a/(2*np.pi/5)) % 1) - .5)*r*1.26 + .0)
        d = np.maximum(np.maximum(d2, abs(z) - .16 + .1*np.clip(r-.8, 0, 1)), -np.maximum(abs(r-.5) - .17, .09 - r*1.26*(.5 - abs(((a/(2*np.pi/5)) % 1) - .5))))
        return d*.6, np.where(r > .74, .95, np.where(r < .3, .9, .55))
    return foto(s, escala, 0, 0, semilla)
def engrane_grande(): return engrane(12, 24, 114)
def engrane_chico(): return engrane(8, 25, 76)
def fabrica():
    def s(p):
        x, y, z = giro(p, .34, .55); d = caja((x+.1, y+.45, z), (1.25, .45, .6), .02)
        diente = np.maximum(np.maximum(((x+1.35) % .625) * -.0 + y - ((x+1.35) % .6249)*.62 - .0, -y - .02), np.maximum(abs(x+.1) - 1.25, abs(z) - .6))*.6
        ven = (abs(((x+1.35) % .417) - .208) < .13) & (abs(y+.38) < .15) & (z > .55); vl = (abs(((z+.6) % .4) - .2) < .11) & (abs(y+.38) < .15) & (abs(x+.1) > 1.2)
        ch = lambda cx, cz, h: np.maximum(largo(x-cx, z-cz) - .17 + .05*(y-.4), abs(y - h/2) - h/2)*.8
        ani = lambda h: np.where(abs(((y*3.2) % 1) - .5) < .22, .15, 1.)
        return une((d, np.where(ven | vl, .0, .95)), (diente, .8), (ch(.86, -.28, 1.45), ani(1)), (ch(.36, -.28, 1.12), ani(1)), (caja((x+.1, y+.95, z), (1.4, .05, .75), .02), .5))
    return foto(s, 96, 0, -30, 26)
def microfono():
    def s(p):
        x, y, z = giro(p, -.05, .5, -.16); c = caja((x, y-.32, z), (.58, .86, .42), .4); surco = abs(((x*6.2+.5) % 1) - .5)
        rejilla = np.where((abs(y-.32) > .14), np.where(surco < .2, .05, 1.), 1.); marco = np.where(abs(y-.32) < .14, .25, rejilla)
        c = c + np.where((abs(y-.32) > .14) & (surco < .2), .035, 0)
        cinta = caja((x, y-.32, z), (.62, .1, .46), .1)
        return une((c*.7, marco), (cinta, 1.), (tubo((x, y+.72, z), .16, .22, 1, .03), .9), (tubo((x, y+1.2, z), .085, .4, 1), .6), (tubo((x, y+.93, z), .22, .05, 1, .03), 1.))
    return foto(s, 104, 0, -6, 27)
