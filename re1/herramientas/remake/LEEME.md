# Salas del REmake de GameCube (GBIP08) -> RE4

- `rvz.py disco.rvz iso salida.iso`: RVZ de GameCube a ISO.
- `remake.py`: lee `stN/rNNN.dat` (malla de la sala: sección 0 simple / colisión, sección 1 detallada) y `rNNN.bgz`
  (un bloque por cámara: ojo, objetivo, giro, apertura vertical en grados, formato 4:3, fondo JPEG 512x448).
- `remake_sala.py st rNNN salida`: malla detallada subdividida + cada triángulo texturizado con el fondo de la
  cámara que mejor lo ve (sin nada delante). Salen sala.obj + fondos + colision.obj.
- `obj2sat.py`: colisión a SAT/EAT de RE4.

Los parches que llevan contenido del REmake NO se suben a este repositorio público.

## H26: estilo del vestíbulo en todas las salas
- `convertir_uc.sh u:r:st`: salas con modelo de UC (uc_sala_v5.py). Paredes y techos grandes van al atlas de luz
  continua (`ATLAS_PAREDES=1`, sin rombos de luz); puertas, muebles, barandillas y suelos siguen nítidos.
- `convertir_s4.sh rNNN`: salas sin UC (remake_sala4.py). Toda la sala en atlas; el color y la luz salen de los fondos
  del REmake proyectados con z-buffer, y el detalle fino (<10 cm) de texturas de la mansión de UC (zócalo de madera,
  yeso, papel pintado, techo, suelos), elegidas por píxel con el corte del zócalo detectado por altura.
  La densidad depende de la cercanía a donde se camina (en escalones). Lámparas: zonas brillantes de los fondos.
- montar_remake.py usa re4/re_{r}_uc, si no re4/re_{r}_s4, con sus luces (salas_uc5 o salas4/{r}/luces.json).

## H58: rematado del cementerio y pasillo de los cuadros
- Lluvia en r10b solo fuera: se vuelve a clonar la tormenta de r111, pero `eff_fuera()` hunde (y -60 m) los registros
  de efectos del bloque 9 de su EFF que caen dentro de la cripta (árboles y humo que salían allí).
- r106: el cuadro-puerta sin entablamento de madera; la hoja de la puerta va dibujada en el lienzo
  (`tex/puerta_en_cuadro.py`: junta, bisagras y pomo) y encima, el paño de mármol tallado de lado a lado.
- Balaustrada: caliza envejecida propia (`tex/piedra_balaustrada.py`) y balaustres de 8 lados.
- Mural del querubín: contario en el listel, filetes incisos, rosetas, guirnalda, churretes, liquen y grietas.
- Cripta: las cuatro caras en el tramo recto del muro oeste (antes dos caían detrás del chaflán), más pequeñas;
  fuego real del motor en el horno y las rejillas; el ataúd cuelga libre (sin atril) y lleva más detalle.
- r117 (pasillo en U de los cuadros): `piezas_r117.py` + `datos/man_r117.env`, texturas `tex/galeria_tex.py`.
  Los ocho cuadros son de diseño propio (`tex/cuadros_galeria.py`): las edades de la vida en el orden del recorrido,
  con placa e interruptor, y cuervos en las tuberías. El paso al jardín de las máscaras (r10b) queda cerrado.

## H59: repaso
- r106: encima del cuadro-puerta, paño liso de yeso del vestíbulo hasta la viga (fuera los restos de UC).
- r10b: balaustrada con la piedra agrietada del castillo (r225_01_044); mural sin la guirnalda que se veía como un
  fallo abajo; estatuas de las alas con el tono de mármol del mural; las caras de la cripta sin tableros ni números;
  ataúd con la chapa labrada del castillo (r20f_01_077); horno nuevo de sillares y ladrillo con puertas de hierro,
  raíles, campana y fuego real; braseros de hierro a los lados.
- r117: galería antigua toda en madera (pilastras, cornisa, vigas), lámparas del puzle sobre las cuatro vidrieras
  (diseño propio, `tex/vidrieras_galeria.py`), cuadros de relleno del castillo, barandilla alta para los cuervos.

## H60: galería del castillo y la Virgen del vestíbulo
- `sala2obj.py`: vuelca una sala entera de RE4 (todas las piezas colocadas) a OBJ con texturas, tolerando el relleno
  no nulo de algunos mallados y las texturas RGBA8; sirve para estudiar y reaprovechar salas del castillo.
- r106: sobre el paño del cuadro-puerta, el medallón de la Virgen de la sala de los pinchos (r212_01_040).
- r117: pared blanca con dibujos y cenefas (r20c), techo de casetones (r212), alfombra roja, pilastras talladas,
  telas rojas; vidrieras del usuario (refs/, fuera del repo) en pedestales con su lámpara del puzle y la Dama en el
  arco del fondo de la sala oeste (pared que se abrirá al patio).

## H61: cueva del fuego (sala nueva r1f0)
- `sala_r1f0.py` hace la sala entera sin datos del REmake: pasarelas en T sobre un pozo de lava (colisión con
  pretiles invisibles en los bordes), muros y bóveda de roca irregulares, puerta de entrada, las cuatro caras al final
  de cada brazo y dos ataúdes colgados sobre el fuego en los extremos del travesaño; llamas del motor en el pozo.
  Escribe el modelo (salas_man/r1f0), la colisión (salas/r1f0, re4/re_r1f0/col) y las luces (salas4/r1f0).
- `montar_remake.py`: `ST['r1f0']` (sala que no viene del REmake); la puerta va en puertas_remake.json
  (cripta de r10b, muro sur x -2.5 <-> entrada de r1f0).
- r10b: la cripta queda como antesala vacía con la puerta a la cueva.
- r106: a los lados de la Virgen, un emblema propio tallado en el yeso sin color (`tex/emblema_yeso.py`).
- r117: las texturas del castillo con su patrón: alfombra de pasillo con cenefa a los dos lados (repetida cada
  0.67 m), pilastras con la talla entera a lo ancho, techo con la celosía tallada del pasillo de r20c (1 m), puerta
  de doble hoja tallada, rosca del arco con la cenefa dorada siguiendo la curva. Los pedestales van dentro de un
  telón semiabierto (paños recogidos y bambalina), pegados a la pared.

## H62: santuario de piedra y repaso de la galería
- r1f0 (santuario): pasarelas de losa del castillo con balaustrada de piedra en todos los bordes (pretil,
  balaustres torneados, albardilla y machones; la colisión pone un pretil invisible que sigue escaleras), entrada
  en alto con portada de sillares y puerta de doble hoja, escalera de bajada, y escalerillas que bajan a tres
  altares (estela, cornisa, cara y ara para la máscara). 16 llamas del motor (el máximo) repartidas por el pozo.
- r117: pilastras con la talla y su reflejo seguidos (sin cortes), texturas a doble tamaño con nitidez,
  papel a 2.81 m (la cenefa dorada de arriba y abajo cuadra con la altura de la pared), telones con más
  pliegues, vuelo, alzapaños con borla y fleco, y colisión en telones, pedestales y el arco.
- r106: fuera los emblemas propios.
