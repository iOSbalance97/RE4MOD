"""galeria_tex.py OUT: texturas del pasillo de los cuadros (r117) sacadas del castillo de RE4: pared blanca con
dibujos y cenefas doradas (r20c), zócalo y listel tallados, suelo de piedra (r20c) y techo de casetones de madera
(el de la sala de los pinchos, r212). Las piezas (alfombra, telas, pilastras, mármol) las toma piezas_r117.py."""
import sys
from PIL import Image
OUT = sys.argv[1]; C = '/home/claude/re1gc/castillo'
from PIL import ImageFilter
def cp(src, dst, giro=0, recorte=None, tam=None):
    im = Image.open(f'{C}/{src}.png').convert('RGB')
    im = im.resize((im.size[0] * 2, im.size[1] * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 120, 2))          # más nitidez
    if giro: im = im.rotate(giro)
    if recorte: im = im.crop(recorte)
    if tam: im = im.resize(tam, Image.LANCZOS)
    im.save(f'{OUT}/{dst}.png')
cp('r20c_01_000', 'cas_papel'); cp('r20c_01_053', 'cas_zocalo'); cp('r20c_01_052', 'cas_listel')
cp('r20c_01_054', 'cas_suelo'); cp('r20c_01_052', 'cas_techo')          # techo: celosía tallada del pasillo de r20c (1 m)
cp('r20c_01_060', 'cas_puerta')          # puerta de doble hoja tallada del castillo
print('texturas galería (castillo)')
