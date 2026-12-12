# ¿Un plazo corto coincide con tener un solo oferente?

## Resultado

Sí. Entre procesos parecidos de una misma entidad, cuando el plazo se duplica, el porcentaje con un solo oferente baja **4,2 puntos** (intervalo del 95%: 3,7 a 4,8). Sale de 390.104 procesos de 2.533 entidades de todo el país. Sin contar los procesos con adendas, que pudieron ampliar el plazo, baja **3,4 puntos**.

- **Hipótesis 1, se sostiene.** Se ve en las cinco modalidades con más procesos. En licitación de obra va en la misma dirección, pero el intervalo incluye el cero.
- **Hipótesis 2, no se sostiene.** Se esperaba un efecto más débil al medir el plazo desde la publicación más antigua. Salió parecido: 6,6 puntos, frente a 5,9 desde la apertura.
- **Caldas.** Baja 7,1 puntos (4,8 a 9,3). En el resto del país, 4,2.

Los porcentajes sin ajustar impresionan más: en mínima cuantía, 48,0% con un solo oferente en el quinto más corto y 25,2% en el más largo. Pero ahí se mezclan entidades y compras muy distintas.

**Esto no prueba que el plazo corto cause la falta de competencia**, ni que haya algo indebido. Ver "Límites".

## Qué cambia entonces al medir bien el plazo

Esta parte es exploratoria: se hizo después de ver los resultados y no estaba en el plan.

Para la conclusión general, casi nada: en la misma escala, las dos medidas dan el mismo efecto (2,4 y 2,3 puntos). Para saber **cuáles** procesos tuvieron poco plazo, cambia mucho. De los 5.691 procesos de varias fases en el 5% más corto, 2.649 (47%) no lo estarían con la fecha más antigua. Otros 2.562 parecerían cortos sin serlo.

Los dos grupos en que las medidas no coinciden tienen un porcentaje parecido con un solo oferente (67,1% y 66,6%). Es decir, el tiempo del proyecto de pliego también va de la mano con la competencia, y la medida corregida **no predice mejor** el único oferente. Su ventaja es que mide el tiempo que de verdad hubo para ofertar.

## Plan de análisis

Escrito y publicado el 2026-12-12 **antes** de cruzar las dos variables. El historial de git lo prueba: este archivo se subió sin resultados. Cualquier cambio posterior al plan se anota en "Desviaciones".

Una salvedad: en Caldas ya se conocía cuántos procesos tienen a la vez las alertas de plazo corto y único oferente (293 de 546). La prueba limpia es la del resto del país.

**Pregunta.** Entre procesos parecidos de una misma entidad, ¿los que dan menos horas hábiles para ofertar reciben con más frecuencia una sola oferta? ¿Cambia la respuesta si el plazo se mide mal, desde la publicación más antigua?

**Hipótesis.**
1. A más plazo, menos procesos con un solo oferente.
2. Medido desde la publicación más antigua, el efecto se ve más débil en los procesos de varias fases.

**Datos.** Procesos competitivos de SECOP II de todo el país, adjudicados, incluida la mínima cuantía.

Se excluyen:
- los que no registran oferentes;
- los de menor cuantía sin fila de manifestación de interés, porque su plazo no se puede medir;
- los de plazo de 0 horas hábiles o de más de un año, que se toman como errores de datos.

**Variables.**
- Resultado: un solo oferente (`proveedores_unicos_con` = 1).
- Exposición: logaritmo en base 2 de las horas hábiles entre apertura y cierre. El coeficiente se lee como "cuántos puntos cambia el porcentaje con un solo oferente cuando el plazo se duplica".

**Comparación.** Solo se comparan procesos de la misma entidad, modalidad, año y tercio de valor (terciles del precio base dentro de cada modalidad y año). Es una regresión lineal con efectos fijos por esa celda, con errores agrupados por entidad e intervalos del 95%.

**Qué se reporta, salga lo que salga.**
1. El coeficiente para todos los procesos y por modalidad.
2. En los procesos de varias fases, el mismo coeficiente con las dos formas de medir el plazo.
3. Caldas aparte.
4. Una tabla descriptiva: porcentaje con un solo oferente según el quinto de plazo dentro de cada modalidad.

**Qué no se podrá concluir.** Es una asociación, no una causa. Una entidad puede dar poco plazo porque ya sabe que hay pocos proveedores, o porque la compra es sencilla. Tampoco dice nada sobre la intención de nadie.

## Segunda parte: ¿es por las ampliaciones del plazo?

### Plan

Escrito y publicado el 2026-12-12, después de conocer los resultados de arriba y **antes** de bajar los datos de adendas. Solo se había visto que 17 de 80 procesos de 2024 tenían un archivo de adenda, sin mirar cuántos oferentes tuvieron.

**Problema.** El plazo se mide hasta el cierre final. Si la entidad lo amplía porque hay muchos interesados, la competencia alarga el plazo y la relación aparecería aunque el plazo no importara.

**Prueba.** Repetir la regresión solo con procesos sin ningún archivo cuyo nombre contenga "adenda" (conjuntos "SECOP II - Archivos Descarga"). El cierre se amplía con adenda, así que en esos procesos el plazo final debería ser el original.

- Si la relación desaparece o cae a menos de la mitad, las ampliaciones la explican en buena parte.
- Si se mantiene en más de la mitad, no alcanzan para explicarla.

**Qué se reporta, salga lo que salga.** Todas las modalidades juntas, mínima cuantía y el resto aparte, los procesos con adenda, y qué porcentaje de procesos con uno y con varios oferentes tuvo adenda.

**Qué no resuelve.** Quitar los procesos con adenda puede sesgar la muestra, porque la adenda misma depende de cuántos interesados hubo. Hay adendas que no cambian el plazo y otras con un nombre de archivo distinto. Y la entidad puede fijar un plazo corto desde el principio porque conoce el mercado.

### Resultado

**Las ampliaciones no alcanzan para explicar la relación.** En los procesos sin adenda, duplicar el plazo va con 3,4 puntos menos de único oferente (2,8 a 4,1). Con todos eran 4,2: se mantiene el 81%, por encima de la mitad que fijaba el plan.

| | Todos | Sin adenda |
|---|---|---|
| Todas las modalidades | 4,2 | 3,4 |
| Mínima cuantía | 3,7 | 3,1 |
| Otras modalidades | 6,0 | 5,2 |

El mecanismo contrario sí existe: tienen adenda el 42,5% de los procesos con varios oferentes y el 23,4% de los que tuvieron uno (en modalidades distintas a mínima cuantía). Por eso la cifra sin adendas es la más prudente para citar.

## Límites

- **Sigue sin ser una causa.** Las ampliaciones explican solo una parte, pero la entidad puede fijar un plazo corto desde el principio porque ya sabe que hay un solo proveedor posible.
- **Las adendas se detectan por el nombre del archivo.** Puede haber ampliaciones con otro nombre, y adendas que no tocaron el plazo.
- **Faltan variables.** Dos compras de la misma entidad, modalidad, año y valor pueden ser muy distintas: una puede tener diez proveedores posibles y otra uno.
- **El conteo de oferentes es el que publica SECOP.** En una muestra de 1.500 procesos de Caldas coincidió con el conjunto de proponentes en 1.492.
- **El plazo tiene error.** Fuera de Caldas, la apertura acierta el día exacto en el 83% de los casos ([validación](README.md)).
- **La relación no es nueva.** Hay trabajos que incluyen el tiempo de publicación al estudiar la competencia en [Grecia](https://doi.org/10.1108/JOPP-05-2022-0025) y [Eslovenia](https://www.oecd.org/en/publications/maximising-the-benefits-of-effective-competition-in-public-procurement-in-slovenia_c1e5d31f-en/full-report/regression-results_dc8e8f9b.html). No encontré uno con datos de SECOP, en una búsqueda corta.

## Desviaciones del plan

- La regresión por modalidad no se reporta cuando hay menos de 30 entidades. Solo afecta al concurso de méritos con precalificación (2 procesos comparables).
- Las tablas 5, 6 y 7 se agregaron después de ver las demás. Las tablas 8 y 9 siguen el plan de la segunda parte.

## Repetirlo

```
uv run estudio/datos_competencia.py   # unos 30 minutos
uv run estudio/competencia.py         # imprime las tablas de abajo
```

El cálculo está probado en `tests/test_competencia.py` y se comparó con `statsmodels`: mismo coeficiente y mismo error, con datos inventados.

## Tablas

"Procesos comparables" son los que tienen al menos otro proceso en su celda.

**Qué procesos entran**

|  | Procesos |
|---|---|
| Adjudicados | 433918 |
| Sin oferentes registrados | 13874 |
| Con oferentes, menor cuantía sin manifestación | 2855 |
| Con oferentes, sin plazo válido | 941 |
| Analizados | 416248 |

**1. Cambio en el porcentaje con un solo oferente cuando el plazo se duplica**

|  | Procesos comparables | Entidades | Cambio al duplicar el plazo (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Todas las modalidades | 390104 | 2533 | -4,25 | -4,83 a -3,67 |
| Mínima cuantía | 288193 | 2488 | -3,73 | -4,38 a -3,09 |
| Selección Abreviada de Menor Cuantía | 44514 | 1290 | -7,68 | -8,96 a -6,40 |
| Selección abreviada subasta inversa | 33594 | 1072 | -5,11 | -6,41 a -3,82 |
| Concurso de méritos abierto | 10696 | 568 | -5,00 | -7,20 a -2,80 |
| Licitación pública | 7895 | 502 | -5,88 | -8,73 a -3,02 |
| Licitación pública Obra Publica | 4946 | 385 | -2,22 | -4,52 a +0,08 |
| Seleccion Abreviada Menor Cuantia Sin Manifestacion Interes | 264 | 64 | -1,89 | -13,29 a +9,50 |
| Concurso de méritos con precalificación | 2 | 1 | muy pocos casos |  |

**2. Procesos de varias fases, según cómo se mida el plazo (los mismos procesos)**

|  | Procesos comparables | Entidades | Cambio al duplicar el plazo (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Desde la apertura (Faro) | 102585 | 1507 | -5,92 | -6,78 a -5,06 |
| Desde la publicación más antigua | 102585 | 1507 | -6,61 | -7,63 a -5,58 |

**3. Caldas y el resto del país**

|  | Procesos comparables | Entidades | Cambio al duplicar el plazo (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Caldas | 11760 | 80 | -7,06 | -9,33 a -4,78 |
| Resto del país | 378342 | 2454 | -4,17 | -4,77 a -3,57 |

**4. Porcentaje con un solo oferente por quinto de plazo (horas hábiles), sin ajustar**

| Modalidad | El más corto | 2 | 3 | 4 | El más largo |
|---|---|---|---|---|---|
| Mínima cuantía | 48,0% (1–21 h, n=71605) | 44,2% (22–27 h, n=52099) | 37,1% (28–32 h, n=54745) | 30,3% (33–42 h, n=58321) | 25,2% (43–1302 h, n=57184) |
| Selección Abreviada de Menor Cuantía | 70,4% (4–43 h, n=10484) | 53,3% (44–56 h, n=10069) | 41,6% (57–69 h, n=10293) | 33,9% (70–84 h, n=9582) | 26,9% (85–1230 h, n=10043) |
| Selección abreviada subasta inversa | 54,8% (2–33 h, n=7939) | 39,0% (34–46 h, n=7671) | 28,1% (47–58 h, n=8149) | 22,7% (59–72 h, n=7636) | 19,2% (73–1046 h, n=7562) |
| Concurso de méritos abierto | 59,0% (1–34 h, n=2830) | 41,8% (35–50 h, n=2864) | 26,9% (51–64 h, n=2691) | 18,6% (65–88 h, n=2791) | 10,4% (89–1415 h, n=2780) |
| Licitación pública | 68,6% (12–60 h, n=2242) | 47,2% (61–73 h, n=2203) | 35,1% (74–91 h, n=2193) | 28,6% (92–112 h, n=2211) | 23,2% (113–1165 h, n=2084) |
| Licitación pública Obra Publica | 29,0% (30–62 h, n=1457) | 20,8% (63–80 h, n=1477) | 15,5% (81–93 h, n=1312) | 14,5% (94–117 h, n=1394) | 9,5% (118–1839 h, n=1408) |
| Seleccion Abreviada Menor Cuantia Sin Manifestacion Interes | 56,6% (2–32 h, n=212) | 50,6% (33–42 h, n=172) | 44,4% (43–53 h, n=187) | 40,0% (54–70 h, n=170) | 28,0% (71–283 h, n=182) |
| Concurso de méritos con precalificación | 0,0% (22–22 h, n=1) | 50,0% (30–30 h, n=2) |  | 0,0% (35–35 h, n=1) | 0,0% (41–58 h, n=2) |

**5. Exploratorio: las dos medidas en la misma escala (cambio por una desviación típica dentro de la celda)**

|  | Procesos comparables | Entidades | Cambio (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Desde la apertura (Faro) | 102585 | 1507 | -2,35 | -2,69 a -2,01 |
| Desde la publicación más antigua | 102585 | 1507 | -2,28 | -2,63 a -1,92 |

**6. Exploratorio: el 5% más corto de su modalidad frente al resto de su celda**

|  | Procesos comparables | Entidades | Diferencia (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Todas las modalidades | 390104 | 2533 | +5,02 | +3,94 a +6,10 |
| Varias fases, desde la apertura | 102585 | 1507 | +7,03 | +5,26 a +8,81 |
| Varias fases, desde la publicación más antigua | 102585 | 1507 | +5,66 | +3,85 a +7,47 |

**7. Exploratorio: procesos de varias fases en el 5% más corto, según la medida**

| Desde la apertura | Desde la más antigua | Procesos | Un solo oferente % |
|---|---|---|---|
| sí | sí | 3042 | 76,3 |
| sí | no | 2649 | 67,1 |
| no | sí | 2562 | 66,6 |
| no | no | 115506 | 35,7 |

**8. Con y sin adenda: cambio cuando el plazo se duplica**

|  | Procesos comparables | Entidades | Cambio al duplicar el plazo (puntos) | Intervalo del 95% |
|---|---|---|---|---|
| Todos | 390104 | 2533 | -4,25 | -4,83 a -3,67 |
| Sin adenda | 313055 | 2472 | -3,44 | -4,09 a -2,80 |
| Con adenda | 57478 | 1508 | -2,23 | -3,12 a -1,34 |
| Mínima cuantía, todos | 288193 | 2488 | -3,73 | -4,38 a -3,09 |
| Mínima cuantía, sin adenda | 250749 | 2436 | -3,12 | -3,82 a -2,42 |
| Otras modalidades, todos | 101911 | 1477 | -6,00 | -6,87 a -5,13 |
| Otras modalidades, sin adenda | 62306 | 1367 | -5,16 | -6,30 a -4,02 |

**9. Procesos con adenda según cuántos oferentes tuvieron**

| Modalidad | Oferentes | Procesos | Con adenda % |
|---|---|---|---|
| Mínima cuantía | uno | 109803 | 8,7 |
| Mínima cuantía | varios | 184151 | 15,0 |
| Otras | uno | 46340 | 23,4 |
| Otras | varios | 75954 | 42,5 |
