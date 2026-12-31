"""Enredadera de espinas con grano, dibujada desde cero para la portada. Devuelve capas PNG de blanco y negro con transparencia."""
import io
import numpy as np
from PIL import Image

W, E = 1280, 1.25   # ancho del dibujo y escala de los píxeles

def curva(p, n):
    """Catmull-Rom por todos los puntos."""
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    u = np.linspace(0, len(p)-1-1e-9, n); i = u.astype(int); t = (u-i)[:, None]; a, b, c, d = (q[i+k] for k in range(4))
    r = .5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t**2 + (3*b-a-3*c+d)*t**3)
    return r, np.hypot(*np.diff(r[:, :2], axis=0).T).sum()

def gaussian_filter(m, s):
    k = np.arange(-int(3*s)-1, int(3*s)+2); g = np.exp(-k*k/(2*s*s)); g /= g.sum()
    for eje in (0, 1): m = np.apply_along_axis(np.convolve, eje, m, g, "same")
    return m

def bola(z, x, y, r):
    PH, PW = z.shape; x, y, r = x*E, y*E, r*E
    x0, x1, y0, y1 = int(max(x-r-1, 0)), int(min(x+r+2, PW)), int(max(y-r-1, 0)), int(min(y+r+2, PH))
    if x0 >= x1 or y0 >= y1 or r <= .3: return
    yy, xx = np.ogrid[y0:y1, x0:x1]; d = r*r - (xx-x)**2 - (yy-y)**2
    np.maximum(z[y0:y1, x0:x1], np.sqrt(np.maximum(d, 0)), out=z[y0:y1, x0:x1])

def rama(z, puntos, az, paso=(20, 46), largo=(38, 120)):
    """puntos: (x, y, radio). Tronco nudoso y espinas curvas que nacen anchas y terminan en aguja."""
    c, total = curva(puntos, 1400); fase = az.uniform(0, 9)
    nudo = 1 + .16*np.sin(np.linspace(0, total/34, 1400) + fase) + .1*np.sin(np.linspace(0, total/13, 1400))
    for (x, y, r), k in zip(c, nudo): bola(z, x, y, r*k)
    tan = np.gradient(c[:, :2], axis=0); tan /= np.hypot(*tan.T)[:, None]; s, lado = 14, 1
    while s < total - 8:
        i = int(s/total*1399); x, y, r = c[i]; tx, ty = tan[i]; lado = -lado if az.random() < .75 else lado
        L = az.uniform(*largo) * (r/16)**.6 * (1.7 if az.random() < .14 else 1)
        ang = np.arctan2(ty, tx) + lado*az.uniform(1.05, 1.6); giro = -lado*az.uniform(.2, 1.0)
        px, py = x, y
        for t in np.linspace(0, 1, 90):
            bola(z, px, py, max(r*.95*(1-t)**2.1 + 2.0*(1-t), .5)); a = ang + giro*t*t
            px += np.cos(a)*L/90; py += np.sin(a)*L/90
        s += az.uniform(*paso)

def grano(z, az, borde):
    """Luz desde arriba convertida en puntos; los bordes se deshacen donde 'borde' es alto."""
    suave = gaussian_filter(z, 1.2); gy, gx = np.gradient(suave); n = np.sqrt(gx**2 + gy**2 + 1)
    luz = np.clip((gy*.86 + gx*.3)/n*.95 + .16, 0, 1)   # gy>0: cara que mira hacia arriba
    m = (z > 0).astype(float); alfa = m*(1-borde) + gaussian_filter(m, 7*E)*borde
    ruido = az.random((2, *z.shape))
    return alfa > (ruido[0]*.9 + .05), luz**.9 > ruido[1]*.96 + .02

def png(visible, blanco):
    idx = np.where(visible, np.where(blanco, 2, 1), 0).astype(np.uint8)
    im = Image.fromarray(idx, "P"); im.putpalette([0, 0, 0, 0, 0, 0, 255, 255, 255]); b = io.BytesIO()
    im.save(b, "PNG", transparency=0, bits=2, optimize=True); return b.getvalue()

def capas(ramas, desenfoque, cuadros=3, semilla=7, noche=None, alto=640):
    """Un juego de cuadros con el mismo dibujo y distinto grano, para que vibre como impreso."""
    az = np.random.default_rng(semilla); PH, PW = int(alto*E), int(W*E); z = np.zeros((PH, PW))
    for r in ramas: rama(z, r, az)
    yy, xx = np.mgrid[0:PH, 0:PW]; borde = np.clip(desenfoque(xx/E, yy/E), 0, 1)
    r = []
    for _ in range(cuadros):
        v, b = grano(z, az, borde)
        if noche:   # el rojo se deshace en negro entre estas dos alturas
            n = az.random((PH, PW)) < np.clip((yy/E - noche[0])/(noche[1] - noche[0]), 0, 1)**1.6
            b &= v; v = v | n
        r.append(png(v, b))
    return r
