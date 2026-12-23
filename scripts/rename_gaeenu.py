# Renombra la fuente compuesta a "Gaeñu" y re-verifica.
from fontTools.ttLib import TTFont

def copyright_of(path):
    t = TTFont(path)
    for n in t['name'].names:
        if n.nameID == 0:
            return n.toUnicode()
    return ''

copy_g = copyright_of('gaegu-latin.woff2')
copy_b = copyright_of('basic-400.woff2')

g = TTFont('gaegu-tildas.ttf')
nt = g['name']

# Nombre completo de copyright: originales + nota de obra derivada
full_copy = (f"{copy_g}. {copy_b}. "
             f"Gaeñu es una obra derivada que añade marcas de acento "
             f"en español a Gaegu.").replace('  ', ' ').strip()

# Tabla de nombres limpia y consistente en plataforma 3 (Windows, UTF-16, en-US).
# Es la que usan los navegadores para mostrar el nombre de la familia.
nt.names = []
def add(nid, val):
    nt.setName(val, nid, 3, 1, 0x409)

add(0, full_copy)
add(1, "Gaeñu")
add(2, "Regular")
add(3, "1.00;GaeNu-Regular")
add(4, "Gaeñu Regular")
add(5, "Version 1.00")
add(6, "GaeNu-Regular")          # nombre PostScript debe ser ASCII
add(14, "http://scripts.sil.org/OFL")  # licencia OFL

g.save('Gaeñu.ttf')
g.flavor = 'woff2'
g.save('Gaeñu.woff2')

# --- verificación ---
v = TTFont('Gaeñu.woff2')
accents = [0xe1, 0xe9, 0xed, 0xf3, 0xfa, 0xfc, 0xf1, 0xbf, 0xa1,
           0xc1, 0xc9, 0xcd, 0xd3, 0xda, 0xd1, 0xdc]
cps = set()
for sub in v['cmap'].tables:
    cps.update(sub.cmap.keys())
ok = [cp for cp in accents if cp in cps]
print('family      :', repr(v['name'].getDebugName(1)))
print('full name   :', repr(v['name'].getDebugName(4)))
print('postscript  :', repr(v['name'].getDebugName(6)))
print('copyright   :', repr(v['name'].getDebugName(0)))
print('license URL :', repr(v['name'].getDebugName(14)))
print(f'acentos     : {len(ok)}/16', '✓' if len(ok) == 16 else ok)