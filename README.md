# Faro

Alertas explicables sobre la contratación pública en Caldas (SECOP II).

**Sitio:** https://alvarojnieto.github.io/Faro/

Faro **no acusa**: señala procesos con características que vale la pena revisar y explica por qué. Una alerta no es una prueba de corrupción.

Para corregir un dato o aclarar un proceso: nieto0930@gmail.com.

## Principios

1. **Alertas, no veredictos.** Nunca se usa la palabra "corrupción" sobre un contrato o una persona.
2. **Cada alerta dice su porqué** (p. ej., "único oferente + 2 días de publicación"). Nada de puntajes de caja negra.
3. **Se señalan procesos y entidades, no personas.** No se guardan cuentas bancarias ni documentos de funcionarios.
4. **Se publican las tasas de error.** Como la corrupción es poco frecuente, la mayoría de las alertas serán falsos positivos, y hay que decirlo.
5. **Para entrenar se usan solo casos juzgados** (fallos en firme), nunca sospechas.

## Uso

Requiere [uv](https://docs.astral.sh/uv/).

```
uv run descargar.py   # descarga contratos y procesos de SECOP II de Caldas a data/*.parquet (no se suben al repo)
uv run faro.py        # ejecuta las reglas y escribe data/priorizacion.csv y data/entidades.csv
uv run pytest         # pruebas; también corren en GitHub Actions en cada push
```

El workflow `Actualizar datos` hace esto cada lunes en GitHub Actions y publica el sitio solo si los datos cambiaron. También se puede correr a mano desde la pestaña Actions.

## Estructura

- `reglas/`: una regla por archivo `.sql`. Cada una devuelve primero el id (`id_del_portafolio` o `id_contrato`) y una columna `porque` con la explicación. La primera línea declara el tipo: `-- Tipo: alerta` o `-- Tipo: calidad de datos` (una prueba lo exige).
- `referencias/`: tablas de apoyo (SMMLV por año, modalidades competitivas). Cada `.csv` se carga como tabla con el mismo nombre.
- `docs/`: sitio público estático (`index.html` sin dependencias, más los JSON que escribe `faro.py`). Sin nombres de proveedores. Para verlo: `python -m http.server --directory docs` y abrir http://localhost:8000.
- `estudio/`: dos estudios con datos de todo el país. Uno valida [cómo se mide el plazo para ofertar](estudio/README.md); el otro mira [si un plazo corto coincide con tener un solo oferente](estudio/competencia.md).
- `ESTADO_DEL_ARTE.md`: qué trabajos y herramientas parecidas existen, y qué aporta Faro.
- `tests/`: cada regla se prueba con casos que deben marcarse y casos que no.

## Reglas

| Regla | Tipo | Resultado en Caldas |
|---|---|---|
| `minima_cuantia_sobre_tope` | Calidad de datos | 3 contratos (Risaralda $503 billones, Personería de Viterbo $2,1 billones, Aguadas $18.000 millones) |
| `contrato_fin_antes_de_inicio` | Calidad de datos | 19 contratos que terminan antes de empezar |
| `contrato_valor_simbolico` | Calidad de datos | 48 contratos de $1 a $999 (sin contar comodatos ni convenios) |
| `proceso_adjudicado_sin_oferentes` | Calidad de datos | 381 procesos competitivos adjudicados sin oferentes registrados |
| `proceso_cierre_antes_de_publicar` | Calidad de datos | 4 procesos competitivos que cierran antes de publicarse |
| `unico_oferente` | Alerta | 4.500 procesos competitivos adjudicados con un solo oferente |
| `plazo_corto` | Alerta | 546 procesos en el 5% con menos horas hábiles entre la apertura y el cierre, según su modalidad (12 o menos en mínima cuantía, 48 o menos en licitación) |
| `ganador_recurrente` | Alerta | 282 procesos cuyo ganador fue el único oferente en 5 o más procesos de la misma entidad en el año, que suman el 10% o más de los que adjudicó |
| `unico_oferente` + `plazo_corto` | Combinación | **293 procesos** (216 de mínima cuantía) |
| `junto_al_tope_mismo_ganador` | Alerta | 102 procesos de mínima cuantía al 95% o más del tope de la entidad, cuyo ganador recibió otro contrato así de la misma entidad en 30 días |
| 3 alertas o más | Combinación | **40 procesos**, 29 de ellos de La Dorada; ninguno tiene las 4 |

Un solo oferente es muy común en Caldas (38% en mínima cuantía, 40% en licitación pública), así que por sí sola esa alerta no sirve para priorizar. Combinada con un plazo corto, la lista baja a 293 procesos, que es el tipo de lista que alguien puede revisar a mano. `plazo_corto` no afirma que se haya violado un mínimo legal: compara cada proceso con los de su misma modalidad, y por construcción siempre marca un 5%.

### Cómo se validó `plazo_corto`

1. **Versión 1** (plazo medido con la fila adjudicada): al armar la muestra de revisión, los días calculados no cuadraban con las fechas. SECOP crea la fila de "Presentación de oferta" justo antes del cierre (en un caso de Corpocaldas, 1 hora antes, cuando el proceso llevaba 22 días publicado). Todas las alertas de procesos con varias fases eran falsas.
2. **Versión 2** (plazo desde la primera publicación de cualquier fase): se revisaron a mano 20 procesos en SECOP II. Las fechas de los datos abiertos coinciden con SECOP, pero en procesos con varias fases el plazo real para ofertar empieza en el **acto de apertura**, no en el proyecto de pliego. Resultado: la medición era correcta en **4 de 4** procesos de una fase y en **0 de 16** con varias fases (que daban de 8 a 23 días cuando el plazo real era de 2 a 8).
3. **Versión 3**: solo procesos de una fase, porque se creyó que la fecha de apertura no estaba en los datos abiertos.
4. **Versión 4** (actual): la apertura sí está. Es la primera publicación de una fase en la que ya se puede participar. Se comparó con la fecha de carga de las resoluciones de apertura: en Caldas acierta el día exacto en el 91% de 2.548 procesos, y en otros 33 departamentos en el 83% de 4.092. Los procesos de menor cuantía sin fila de manifestación de interés no se miden, porque ahí falla casi siempre. Método, tablas y límites en [estudio/README.md](estudio/README.md).

## Priorización

`priorizar()` en `faro.py` junta las alertas por proceso, saca los procesos con errores de datos (un error en un contrato saca el proceso del que salió) y ordena por número de alertas y por valor. Cada fila trae qué alertas tiene, el `porque` de cada una y el enlace a SECOP II.

| | Procesos |
|---|---|
| Con alguna alerta | 4.783 |
| Excluidos por errores de datos | 26 |
| **En la priorización** | **4.757** |
| Con 3 alertas | 40 |
| Con 2 alertas | 562 |
| Con 1 alerta | 4.155 |

Las alertas no son independientes: `ganador_recurrente` solo mira procesos de un solo oferente, así que todo proceso con esa alerta también tiene `unico_oferente`. En la práctica, "2 alertas" casi siempre significa un solo oferente más otra señal: solo 5 de los 602 procesos con 2 alertas o más tuvieron varios oferentes.

### Por qué `ganador_recurrente` mira el tamaño de la entidad

Hasta la versión 0.5.1 bastaba con ganar 5 procesos en el año. Eso medía sobre todo cuánto compra la entidad: marcaba a quien ganó 5 de 141 en Manzanares (3,5%). Ahora las victorias deben sumar también el 10% de los procesos competitivos del año. El corte es a criterio, y el resultado depende de él:

| Porcentaje mínimo | Ninguno | 5% | **10%** | 15% | 20% |
|---|---|---|---|---|---|
| Procesos marcados | 647 | 548 | **282** | 204 | 127 |
| Entidades | 16 | 16 | **11** | 7 | 4 |

**Contraste.** Las reglas sacan el ganador de los contratos. `uv run revision/contraste_proponentes.py` lo compara con otro conjunto de SECOP, el de proponentes por proceso, que usa su propio código de proveedor. En los 282 procesos coinciden el oferente único, el ganador y las 5 victorias. En `junto_al_tope_mismo_ganador` coincide el ganador en 100 de 102; los otros 2 no están en ese conjunto. Esto confirma el dato, no que haya un problema.

### Por entidad

`por_entidad()` compara, para cada entidad (identificada por el `codigo_entidad` de SECOP y no por NIT: la Alcaldía y la Personería de un municipio, por ejemplo, comparten NIT), qué proporción de sus procesos competitivos adjudicados está en la priorización, frente a la proporción de todo Caldas. Solo muestra entidades con 20 procesos o más: con pocos casos, un solo proceso da tasas extremas. 57 entidades cumplen ese mínimo.

| Entidad | Procesos | Con 2 alertas o más | Con alguna alerta |
|---|---|---|---|
| Municipio de Viterbo | 289 | **35,6%** | 63,3% |
| Municipio La Dorada | 440 | **33,6%** | 70,5% |
| Municipio de Pensilvania | 243 | 28,0% | 55,1% |
| Concejo de La Dorada | 21 | 23,8% | 61,9% |
| Alcaldía de Norcasia | 180 | 21,7% | 59,4% |
| *Todo Caldas* | | *4,7%* | *37,2%* |

Con `ganador_recurrente` aparecen Viterbo (un mismo proveedor fue el único oferente en 41 de los 103 procesos que adjudicó en 2022) y Pensilvania (31 de 91 en 2025). La Dorada es donde más se juntan las señales: 29 de los 40 procesos con 3 alertas son suyos. Como `plazo_corto` compara contra el resto de Caldas, una entidad que publica sistemáticamente con plazos cortos domina esa alerta; eso es justo lo que la vista debe mostrar, pero no dice si esos plazos incumplen el mínimo legal.

### El caso de La Dorada

En mínima cuantía de una sola fase (esta tabla se calculó sin descontar festivos):

| | La Dorada | Resto de Caldas |
|---|---|---|
| Procesos | 380 | 9.359 |
| Mediana de horas totales para ofertar | 44,6 | 119,9 |
| Mediana de horas hábiles (lun-vie, 8:00-18:00) | **17** | 33 |
| Publica después de las 18:00 o antes de las 7:00 | **43,7%** | 16,2% |

El patrón típico es publicar entre las 6 y las 8 de la noche y cerrar a las 8 de la mañana dos días después: en el calendario parecen casi 2 días, pero es más o menos una jornada hábil. Por eso `plazo_corto` mide en horas hábiles y no en días calendario.

La Dorada también compra junto al tope: su adjudicación máxima de mínima cuantía es exactamente 28,000 SMMLV todos los años (el tope legal de su tramo de presupuesto), y el 38% de sus procesos de mínima cuantía están al 95% del tope o más, frente al 9,4% del resto de Caldas. En 30 de ellos el mismo ganador recibió otro contrato junto al tope en 30 días (`junto_al_tope_mismo_ganador`).

¿Cumple el mínimo legal? El art. 2.2.1.2.1.5.2 del Decreto 1082 de 2015 (modificado por el Decreto 1860 de 2021) exige al menos un día hábil para presentar ofertas en mínima cuantía, pero Colombia Compra Eficiente lo ha interpretado de formas distintas (conceptos C-419 de 2020 y C-1495 de 2025). Casi todos los procesos de La Dorada tienen al menos una jornada hábil, así que parecen estar en el mínimo, no por debajo. En todo Caldas hay 15 procesos de mínima cuantía con menos de 10 horas hábiles. Faro no afirma incumplimientos legales.

## Revisión manual

**Reproducibilidad.** Cada muestra depende de las reglas vigentes cuando se generó y de los datos descargados ese día. Las reglas cambiaron después, así que volver a correr los scripts hoy da otra muestra. Para regenerarlas: `git checkout <commit>` y correr el script con datos de esa fecha. `muestra_plazo_corto.csv` se generó con el commit `6a7b700` y `muestra_dos_alertas.csv` con `1d2eda5`, ambos con datos descargados el 2026-11-27. El 2026-12-12 se comprobó: con esos datos, cada script vuelve a dar los mismos 20 procesos de su muestra (en 2 cambia el enlace, porque el proceso tiene varias fases y cada una tiene el suyo).

`descargar.py` guarda una copia fechada en `data/cortes/<fecha>/` (unos 40 MB por corte). Para analizar un corte: `conectar("data/cortes/2026-11-27")`. Los cortes no se publican, porque traen nombre y documento de proveedores. Las descargas semanales de GitHub Actions no se archivan: de ellas quedan solo las alertas publicadas, en el historial de `docs/`.

[revision/muestra_plazo_corto.csv](revision/muestra_plazo_corto.csv) tiene la muestra de 20 procesos de la versión 2 de `plazo_corto`, con la revisión hecha el 2026-11-27 en las columnas `revision_*` (fechas de publicación y cierre en SECOP II, si el plazo calculado es correcto, y el plazo real desde la apertura). `uv run revision/muestra.py` generó la muestra: está estratificada por modalidad y es reproducible (ordenada por hash del id). Se niega a sobrescribir una muestra ya revisada.

### Procesos con 2 alertas

[revision/muestra_dos_alertas.csv](revision/muestra_dos_alertas.csv): 20 de los 216 procesos con `unico_oferente` + `plazo_corto` (10 de La Dorada y 10 de otras entidades, generados con `uv run revision/muestra_dos_alertas.py`), revisados en SECOP II el 2026-11-27. No incluye nombres de proveedores: muchos son personas naturales.

- **Las alertas describen bien los procesos.** Fechas de publicación y cierre coinciden en 20 de 20 (con diferencias de minutos entre la hora programada y la registrada). Un solo oferente se confirmó en 16; en 4 la página no permitió contarlos, y ninguno lo contradijo.
- **El patrón es publicar de noche o antes de un fin de semana.** 16 de 20 se publicaron después de las 6 p. m. (varios entre las 11 p. m. y la medianoche) y cerraron a las 8 o 9 a. m. del día hábil siguiente al siguiente; otros 2 iban de viernes en la tarde a lunes.
- **Son compras pequeñas y variadas**: implementos deportivos, vestuario, lavado de vehículos, logística de eventos, transporte escolar rural, alquiler de un sitio campestre. En Villamaría los 4 casos son contratos de personal para Centros de Desarrollo Infantil, publicados un jueves en la noche con cierre el lunes.
- **La página de SECOP no basta para decir si hay algo irregular.** Muestra la convocatoria, no si el ganador estaba definido de antemano.

**¿Los ganan siempre los mismos?** Para saberlo, cada entidad se compara consigo misma: se toma al azar la misma cantidad de sus procesos de un solo oferente y se mira qué parte ganan sus 5 principales proveedores (`uv run revision/concentracion.py`, mínima cuantía, corte del 2026-12-12).

- En La Dorada, 5 proveedores ganaron el 50% de los 100 procesos con las 2 alertas. Al azar sería el 41%. La diferencia es moderada y difícil de atribuir a la suerte (p = 0,005).
- En las otras 6 entidades con 8 casos o más no hay una diferencia clara. La más llamativa es la de Manizales, pero son solo 8 procesos.
- En general, La Dorada no es de las más concentradas: es la 8.ª de 31 entidades si se comparan 100 procesos de cada una. Las primeras son Viterbo (67%) y Pensilvania (52%).

Un municipio pequeño puede tener pocos proveedores para escoger, así que la concentración tampoco prueba nada por sí sola.

Lección de esta primera regla: con el tope legal estricto (100 SMMLV) salían 51 contratos, pero 48 lo superaban solo entre 1,0 y 1,5 veces, que es lo que se explica por las adiciones legales de hasta el 50%. Una regla ingenua habría marcado 48 falsos positivos.

Lo mismo pasó con `proceso_cierre_antes_de_publicar`: sobre todos los procesos salían 105, pero casi todos eran contratación directa (con ofertas), donde la entidad puede publicar después de recibir la oferta. Limitada a modalidades competitivas quedan 4. En los datos, lo que parece un error a veces es solo cómo funciona una modalidad.

Los contratos de valor $0 no se marcan como error: la mayoría son comodatos, arrendamientos o convenios.

## Primeros hallazgos (SECOP II, Caldas, nov. 2026)

| Dato | Valor |
|---|---|
| Contratos | 94.681 (2017–2026; de 35 en 2017 a 18.039 en 2026) |
| Entidades / proveedores | 155 / ~25.950 |
| Contratación directa | 67% de los contratos |
| Procesos (dataset p6dx-8zbt) | 184.588 |
| Ciudad "No Definido" | 18,5% |

**Calidad de datos:**
- Hay valores imposibles (ver la regla `minima_cuantia_sobre_tope`). El primer filtro de Faro debe separar **errores de datos** de **anomalías de contratación**.
- La cobertura es desigual: Aguadas (29), Samaná (15) y Marulanda (4) casi no aparecen en SECOP II. Hay que revisar SECOP I antes de comparar municipios.
- `ultima_actualizacion` está vacía en el 31,8% de los contratos.

## Errores corregidos

**Entidades que comparten NIT.** Hasta el 2026-11-28 las entidades se identificaban por NIT. Pero varias entidades lo comparten: la Alcaldía de Manzanares (1.784 registros) y la Personería de Manzanares (14) usan el NIT del municipio. Se mezclaban sus procesos y se mostraba uno de los nombres al azar, así que el sitio llegó a atribuir a la Personería los números de la Alcaldía. Ahora se usa `codigo_entidad` (333 entidades en Caldas frente a 301 NITs) y se muestra el nombre más frecuente de cada una. Una prueba lo cubre.

**La fecha de apertura sí estaba en los datos abiertos.** Hasta la versión 0.2.0 este README decía que no, y por eso `plazo_corto` solo miraba mínima cuantía. El error fue buscarla en una columna: está en las filas de cada fase (ver [estudio/README.md](estudio/README.md)).

**La concentración de La Dorada estaba exagerada.** Hasta la versión 0.5.0 este README comparaba el 49,5% de La Dorada con el 10,4% del "resto de Caldas". Era una comparación injusta: una sola entidad contra muchas juntas, donde los ganadores siempre se ven más repartidos. Comparada consigo misma, la diferencia es de 50% frente a 41%.

**El mismo proveedor escrito de varias formas.** 132 proveedores aparecían con dos o más documentos distintos (con puntos, con guion o con el dígito de verificación pegado), y las reglas los contaban por separado. Ahora se unifican con `proveedor()` en `faro.py`. Con los datos del 2026-12-12 no cambió ninguna alerta.

## Alertas descartadas

**Inicio del contrato más de 30 días antes de la firma** (155 contratos). Ejecutar antes de firmar es irregular, pero casi todos los casos son de los primeros años de SECOP II en Caldas: 4,6% de los contratos firmados en 2018, 5,3% en 2019, 0,8% en 2020 y solo 2 contratos entre 2022 y 2026. No hay errores de año (ningún caso con el mismo día y mes en otro año). Lo más probable es que, mientras se adaptaban a la plataforma, las entidades registraran los contratos tarde, y la "firma" en SECOP sea la fecha del registro. La alerta marcaría ese efecto de adopción, no un riesgo de contratación.

## Versiones

Cada versión tiene un tag `vX.Y.Z` y sus notas en [Releases](https://github.com/alvarojnieto/Faro/releases). El número es el de `pyproject.toml`:

- **Y** sube cuando cambia lo que Faro calcula o hace, por ejemplo con una regla nueva o modificada. Si cambian los resultados, las notas lo dicen.
- **Z** sube con correcciones que no cambian el método.
- **X** pasa a 1 cuando el método esté validado y documentado para el trabajo de grado.

Las actualizaciones semanales de datos no son versiones: quedan en el historial de `docs/` con su fecha. Para citar un resultado hacen falta las dos cosas, la versión y la fecha de los datos. Las tablas de Reglas, Priorización y Por entidad son del corte del 2026-12-12; el resto del README usa el del 2026-11-27.

## Siguientes pasos

1. Agregar el SMMLV de 2027 en `referencias/smmlv.csv` cuando se decrete (a más tardar el 30 de diciembre de 2026). Hasta entonces, la actualización semanal fallará a propósito en cuanto aparezcan contratos de 2027: `faro.py` se niega a correr si las referencias no cubren el año de los datos.
2. Buscar una forma de probar si el plazo corto reduce la competencia. El [estudio](estudio/competencia.md) encontró que van juntos (4,2 puntos menos de único oferente al duplicar el plazo; 3,4 sin los procesos con adendas), pero eso no prueba que uno cause el otro.
3. Revisar a mano [revision/muestra_ganadores.csv](revision/muestra_ganadores.csv): 10 procesos de `ganador_recurrente` y 10 de `junto_al_tope_mismo_ganador`. El dato ya se contrastó; falta ver si hay una explicación sencilla, como un único distribuidor en el municipio.
4. Que otra persona revise las mismas muestras sin ver los resultados.
5. Recalcular el índice de VigIA con el plazo corregido, usando sus datos públicos, para saber cuánto cambia.

## Datos

- Contratos SECOP II: https://www.datos.gov.co/d/jbjy-vk9h
- Procesos SECOP II: https://www.datos.gov.co/d/p6dx-8zbt
