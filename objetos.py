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
def grills():
    """Boca cerrada: fundas de metal pulido, colmillos en punta montados sobre la fila de abajo."""
    x, y = _x*1.07, _y*1.07; toca, tono = np.zeros(x.shape, bool), np.zeros(x.shape); az = np.random.default_rng(9)
    toca |= (abs(x) < 100) & (abs(y) < 12)   # sombra entre las dos filas
    onda = gaussian_filter(az.random(x.shape), 13); onda = (onda-onda.mean())/onda.std()
    def funda(cx, w, encia, filo, lado, colmillo=False):
        nonlocal toca, tono
        t = (encia - y)/(encia - filo); c = np.clip(t, 0, 1)
        ancho = np.where(c < .42, .3 + .7*np.sqrt(np.clip(1-(1-c/.42)**2, 0, 1)), 1.)*np.clip(c/.05, 0, 1)**.5   # arco en punta contra la encía
        ancho = ancho*(np.where(c > .4, np.clip((1-c)/.6, 0, 1)**.72, 1.) if colmillo else np.clip(1-np.clip((c-.86)/.14, 0, 1)**3*.45, 0, 1))
        u = (x - cx - lado*(c**2*3 if colmillo else 0))/(w*ancho+1e-6); dentro = (abs(u) < 1) & (t > 0) & (t < 1)
        # metal pulido: cuerpo claro que cae con grano hasta un horizonte negro y corta en seco a blanco en el filo
        hz = c - (1.12 if colmillo else .84) - .03*onda - .05*u*lado; brillo = np.where((hz < 0) | (encia < filo), np.clip(-hz*2.6 - .05, 0, 1), .95)
        q = (c - .2)/.42; fino = .34*np.sqrt(np.clip(q*(1-q)*4, 0, 1)); d = u*lado - .3 - .22*np.sin(q*2.6) + .06*onda   # mancha líquida
        brillo = np.where((d < 0) & (d > -fino), np.minimum(brillo, np.clip(-d/.34, 0, 1)), brillo)
        brillo = brillo - .9*np.clip((abs(u) - .6)/.4, 0, 1)*(u*lado > 0) - .45*np.clip((abs(u) - .75)/.25, 0, 1)
        borde = gaussian_filter(dentro.astype(float), 2.6) > .05
        tono = np.where(dentro, np.clip(brillo, 0, 1), np.where(borde, 0, tono)); toca = toca | borde
    for cx, w, e, f in [(98, 11, -48, 0), (74, 14, -76, 2), (45, 14, -66, 2), (15, 14.5, -64, 2)]:
        for l in (-1, 1): funda(l*cx, w, e, f, l)
    for cx, w, e, f, k in [(114, 9, 48, -14, 0), (64, 17, 66, -2, 0), (24, 23.5, 82, -5, 0), (94, 16, 70, -54, 1)]:
        for l in (-1, 1): funda(l*cx, w, e, f, l, k)
    return revelar(toca, tono, 6)
def huella():
    x, y = _x/62, _y/62; c, s = np.cos(.22), np.sin(.22); x, y = c*x+s*y, -s*x+c*y; az = np.random.default_rng(7)
    ruido = gaussian_filter(az.random(x.shape), 9); ruido = (ruido-ruido.mean())/ruido.std()
    otro = gaussian_filter(az.random(x.shape), 22); otro = (otro-otro.mean())/otro.std()
    v = y-.2; r = largo(x*1.25+v*.12, np.where(v > 0, v, v*.5))+ruido*.018+otro*.04
    surco = np.sin(r*50); corte = gaussian_filter(az.random(x.shape), 2.4); corte = (corte-corte.mean())/corte.std()
    toca = (largo(x/.98, y/1.32) < 1+ruido*.02) & (surco > -.25) & (corte > -1.5)
    return revelar(toca, np.clip(surco*.75+.3+corte*.12, 0, 1)*np.clip(1.25-largo(x+.3, y-.5)*.42, 0, 1), 7)
