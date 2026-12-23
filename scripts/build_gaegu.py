# Fabrica "Gaegu con tildes": composita marcas de Basic sobre glifos de Gaegu.
import statistics
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen

g = TTFont('gaegu-latin.woff2')
b = TTFont('basic-400.woff2')
gb, bb = g['glyf'], b['glyf']
orden_antes = list(g.getGlyphOrder())

def cname(t, cp):
    for sub in t['cmap'].tables:
        if cp in sub.cmap:
            return sub.cmap[cp]
    return None

def bbox(glyf_table, glyph):
    """bounds (xMin, yMin, xMax, yMax) dibujando el glifo en un BoundsPen."""
    bp = BoundsPen(glyphSet=glyf_table)
    glyph.draw(bp, glyf_table)
    return bp.bounds

def avance(t, nombre):
    return t['hmtx'].metrics[nombre][0]

def yspan(t, name):
    bbnd = bbox(t['glyf'], t['glyf'][name])
    return bbnd[1], bbnd[3]

# --- escalas: Gaegu tiene letras pequeñas dentro del em; Basic también pero menos
low = {L: (yspan(g, cname(g, cp))[1], yspan(b, cname(b, cp))[1]) for L, cp in
       {'a': 0x61, 'e': 0x65, 'o': 0x6f, 'u': 0x75, 'x': 0x78}.items()}
s_lower = statistics.median(gy / by for gy, by in low.values())
gA, bA = yspan(g, cname(g, 0x41)), yspan(b, cname(b, 0x41))
s_cap = (gA[1] - gA[0]) / (bA[1] - bA[0])
print(f's_lower={s_lower:.3f} s_cap={s_cap:.3f}')

# --- huecos marca-vs-letra en Basic (referencia: 'a' minúscula, 'A' mayúscula)
ba_top, bA_top = low['a'][1], bA[1]
gaps = {m: bb[m].yMin - ba_top for m in ['acute', 'dieresis', 'tilde']}
gaps_cap = {m + '.cap': bb[m + '.cap'].yMin - bA_top for m in ['acute', 'dieresis', 'tilde']}

def dibujar_acento(pen, gl_base, mark_name, s, gap):
    """Dibuja la base y encima la marca escalada/centrada sobre ella."""
    gl_base.draw(pen, gb)
    bbase = bbox(gb, gl_base)
    cx_base = (bbase[0] + bbase[2]) / 2
    mk = bb[mark_name]
    bmk = bbox(bb, mk)
    mk_cx = (bmk[0] + bmk[2]) / 2
    ox = cx_base - s * mk_cx
    oy = bbase[3] + gap * s - s * bmk[1]
    mk.draw(TransformPen(pen, (s, 0, 0, s, ox, oy)), bb)

# --- i sinadura: quitar el contorno de la punta (el de yMin mayor)
rec = DecomposingRecordingPen(glyphSet=gb)
gb[cname(g, 0x69)].draw(rec, gb)

def contornos_de(rec):
    contornos, cur = [], []
    for name, args in rec.value:
        cur.append((name, args))
        if name in ('closePath', 'endPath'):
            contornos.append(cur)
            cur = []
    if cur:
        contornos.append(cur)
    return contornos

def y_de(args):
    if not isinstance(args, tuple):
        return []
    out = []
    for a in args:
        if isinstance(a, tuple) and len(a) == 2 and isinstance(a[0], (int, float)):
            out.append(a[1])
    return out

conts = contornos_de(rec)
i_punta = max(range(len(conts)), key=lambda i: min((y for _, a in conts[i] for y in y_de(a)) or [1e9]))
dotless_ops = [op for i, c in enumerate(conts) if i != i_punta for op in c]
pen = TTGlyphPen(glyphSet=gb)
for name, args in dotless_ops:
    getattr(pen, name)(*args)
gl_i_sin = pen.glyph()
print(f'i sinadura: contorno eliminado #{i_punta}, contornos restantes {len(conts) - 1}')

# --- ¿ y ¡: rotar 180° ? y ! alrededor del centro de su bounding box.
#     El volteo vertical simple (solo eje Y) NO basta: deja el gancho de ? y
#     la inclinación de ! apuntando al mismo lado, espejando el signo. La
#     rotación 180° es la forma canónica de invertirlos; su determinante
#     (+1) preserva el winding de los contornos, así que no hace falta
#     ReverseContourPen.
def rotar180(nombre):
    gl = gb[nombre]
    xlo, ylo, xhi, yhi = bbox(gb, gl)
    pen = TTGlyphPen(glyphSet=gb)
    tp = TransformPen(pen, (-1, 0, 0, -1, xlo + xhi, ylo + yhi))
    gl.draw(tp, gb)
    return pen.glyph()

nuevos = []
def agregar(nombre, gl, av):
    gb[nombre] = gl
    bnd = bbox(gb, gl)
    g['hmtx'].metrics[nombre] = (av, bnd[0] if bnd else 0)
    nuevos.append(nombre)

agregar('questiondown', rotar180(cname(g, 0x3f)), avance(g, cname(g, 0x3f)))
agregar('exclamdown', rotar180(cname(g, 0x21)), avance(g, cname(g, 0x21)))

def agregar_acento(nombre, gl_base, av_base, mark, s, gap):
    pen = TTGlyphPen(glyphSet=gb)
    dibujar_acento(pen, gl_base, mark, s, gap)
    agregar(nombre, pen.glyph(), av_base)

A, E, O, U, N, I = (cname(g, cp) for cp in (0x41, 0x45, 0x4f, 0x55, 0x4e, 0x49))
a, e, o, u, n = (cname(g, cp) for cp in (0x61, 0x65, 0x6f, 0x75, 0x6e))

agregar_acento('aacute', gb[a], avance(g, a), 'acute', s_lower, gaps['acute'])
agregar_acento('eacute', gb[e], avance(g, e), 'acute', s_lower, gaps['acute'])
agregar_acento('iacute', gl_i_sin, avance(g, cname(g, 0x69)), 'acute', s_lower, gaps['acute'])
agregar_acento('oacute', gb[o], avance(g, o), 'acute', s_lower, gaps['acute'])
agregar_acento('uacute', gb[u], avance(g, u), 'acute', s_lower, gaps['acute'])
agregar_acento('ntilde', gb[n], avance(g, n), 'tilde', s_lower, gaps['tilde'])
agregar_acento('udieresis', gb[u], avance(g, u), 'dieresis', s_lower, gaps['dieresis'])
agregar_acento('Aacute', gb[A], avance(g, A), 'acute.cap', s_cap, gaps_cap['acute.cap'])
agregar_acento('Eacute', gb[E], avance(g, E), 'acute.cap', s_cap, gaps_cap['acute.cap'])
agregar_acento('Iacute', gb[I], avance(g, I), 'acute.cap', s_cap, gaps_cap['acute.cap'])
agregar_acento('Oacute', gb[O], avance(g, O), 'acute.cap', s_cap, gaps_cap['acute.cap'])
agregar_acento('Uacute', gb[U], avance(g, U), 'acute.cap', s_cap, gaps_cap['acute.cap'])
agregar_acento('Ntilde', gb[N], avance(g, N), 'tilde.cap', s_cap, gaps_cap['tilde.cap'])
agregar_acento('Udieresis', gb[U], avance(g, U), 'dieresis.cap', s_cap, gaps_cap['dieresis.cap'])

colision = [x for x in nuevos if x in orden_antes]
assert not colision, f'colisión de nombres: {colision}'

orden_final = orden_antes + nuevos
g.setGlyphOrder(orden_final)
if g['post'].formatType == 2:
    n = len(g['post'].names)
    if n < len(orden_final):
        g['post'].names.extend(orden_final[n:])
    elif n > len(orden_final):
        del g['post'].names[len(orden_final):]
g['maxp'].numGlyphs = len(orden_final)

para = {0xe1: 'aacute', 0xe9: 'eacute', 0xed: 'iacute', 0xf3: 'oacute', 0xfa: 'uacute',
        0xfc: 'udieresis', 0xf1: 'ntilde', 0xbf: 'questiondown', 0xa1: 'exclamdown',
        0xc1: 'Aacute', 0xc9: 'Eacute', 0xcd: 'Iacute', 0xd3: 'Oacute', 0xda: 'Uacute',
        0xd1: 'Ntilde', 0xdc: 'Udieresis'}
tabla = next(t for t in g['cmap'].tables if (t.platformID, t.platEncID) == (3, 1))
for cp, nombre in para.items():
    tabla.cmap[cp] = nombre

g.save('gaegu-tildas.ttf')
g.flavor = 'woff2'
g.save('gaegu-tildas.woff2')

# --- verificación
v = TTFont('gaegu-tildas.woff2')
accents = {0xe1: 'á', 0xe9: 'é', 0xed: 'í', 0xf3: 'ó', 0xfa: 'ú', 0xfc: 'ü', 0xf1: 'ñ',
           0xbf: '¿', 0xa1: '¡', 0xc1: 'Á', 0xc9: 'É', 0xcd: 'Í', 0xd3: 'Ó', 0xda: 'Ú',
           0xd1: 'Ñ', 0xdc: 'Ü'}
cps = set()
for sub in v['cmap'].tables:
    cps.update(sub.cmap.keys())
faltan = [ch for cp, ch in accents.items() if cp not in cps]
print(f'verificación cmap: {16 - len(faltan)}/16 {faltan if faltan else "✓"}')

for nombre in nuevos:
    gl = v['glyf'][nombre]
    bnd = bbox(gb, gl)
    assert bnd is not None, f'{nombre} sin contornos'
print(f'los {len(nuevos)} glifos nuevos tienen contornos válidos ✓')

# --- verificación de orientación: ¿ y ¡ deben ser ? y ! rotados 180°.
#     Un volteo vertical simple no basta: deja el gancho apuntando al mismo
#     lado y el signo queda espejado ("al revés"). Se mide la IoU del glifo
#     invertido contra la rotación 180° de su base como referencia.
try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    import numpy as np

    def _recorte(img):
        a = np.array(img.convert("L")) < 128
        ys, xs = np.where(a)
        return img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

    def _iou(a, b):
        ca, cb = _recorte(a), _recorte(b)
        cb = cb.resize(ca.size)
        ma = np.array(ca.convert("L")) < 128
        mb = np.array(cb.convert("L")) < 128
        return (ma & mb).sum() / (ma | mb).sum()

    def _dibuja(ch, tam=200):
        f = ImageFont.truetype("gaegu-tildas.ttf", tam)
        img = Image.new("L", (600, 700), 255)
        ImageDraw.Draw(img).text((50, 50), ch, font=f, fill=0)
        return img

    for invertida, base in [("\u00bf", "\u003f"), ("\u00a1", "\u0021")]:
        rot = ImageOps.flip(ImageOps.mirror(_dibuja(base)))
        iou = _iou(_dibuja(invertida), rot)
        assert iou >= 0.9, (
            f"{invertida} no es {base} rotado 180° (IoU={iou:.3f}): signo espejado"
        )
    print("orientación: ¿ y ¡ son la rotación 180° de ? y ! ✓")
except ImportError:
    print("PIL/numpy no disponibles: sin verificación de orientación")

try:
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('gaegu-tildas.ttf', 130)
    texto = 'áéíóúñü¿¡ ÁÉÍÓÚÑÜ  ¡Hola! prácticas'
    tmp = Image.new('RGB', (10, 10))
    ancho = int(ImageDraw.Draw(tmp).textlength(texto, font=f)) + 80
    img = Image.new('RGB', (ancho, 320), (255, 255, 255))
    ImageDraw.Draw(img).text((40, 70), texto, font=f, fill=(20, 20, 20))
    img.save('gaegu-check.png')
    print('render de comprobación: gaegu-check.png')
except ImportError:
    print('PIL no disponible: sin render local')