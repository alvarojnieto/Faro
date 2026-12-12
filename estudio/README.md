# ¿Desde cuándo corre el plazo para ofertar?

Estudio del 2026-12-12 sobre cómo medir, con datos abiertos de SECOP II, el tiempo que tuvieron los proveedores para presentar una oferta.

## Resultado

En los procesos con varias fases (licitación, selección abreviada, concurso de méritos), la fecha de publicación más antigua es la del **proyecto** de pliego, no la de la apertura. Quien la usa cree que hubo mucho más tiempo del real: en Bogotá, 25,7 días de mediana en vez de 11,4.

La apertura sí se puede recuperar: es la primera publicación de una fase en la que ya se puede participar ([fases_de_oferta.csv](../referencias/fases_de_oferta.csv)).

| Cómo se mide la apertura | Caldas: día exacto | Caldas: a 1 día o menos | Resto del país: día exacto | Resto: a 1 día o menos |
|---|---|---|---|---|
| Publicación más antigua | 0,1% | 0,1% | 0,2% | 0,3% |
| Fila de la oferta adjudicada | 39,6% | 44,4% | 43,5% | 52,7% |
| **Primera fase de oferta** | **91,0%** | **95,0%** | **83,3%** | **93,9%** |

Son 2.548 procesos de Caldas y 4.092 de otros 33 departamentos (Bogotá cuenta como uno).

**Excepción.** En Selección Abreviada de Menor Cuantía la apertura es la fase de manifestación de interés. A algunos procesos les falta esa fila en los datos abiertos, y entonces la medida casi nunca acierta (1,1% en Caldas, 0% en el resto). Esos plazos no se deben medir.

**Entre los procesos que se marcarían**, que es donde un error hace daño, la medida queda a un día o menos en el 98,2% (Caldas, 110 casos) y el 94,7% (resto, 169 casos). Sin la excepción anterior, en menor cuantía de Caldas solo acertaba en 27 de 67.

## Método

1. **Procesos.** Todos los de SECOP II en modalidades competitivas, adjudicados y con varias fases. No entra la mínima cuantía, que casi siempre tiene una sola fase.
2. **Muestra.** Los 2.960 de Caldas y hasta 150 de cada uno de los demás departamentos, elegidos por un hash del id.
3. **Fecha de referencia.** La carga más antigua de un archivo cuyo nombre contiene "apertura" y no habla de ofertas, sobres, actas o cierre (conjuntos "SECOP II - Archivos Descarga"). El criterio se fijó antes de ver los resultados. Se encontró en el 86% de los procesos buscados.
4. **Comparación.** Diferencia en días entre cada medida y la fecha de referencia.

La medida se diseñó mirando 16 procesos de Caldas, y la excepción se descubrió con datos de Caldas. Los otros 33 departamentos no se usaron para diseñar nada: son la prueba más exigente.

## Detalles de los datos que conviene saber

- `fecha_de_publicacion_del` está en hora de Colombia: coincide con lo que muestra la página de SECOP. Las columnas `fecha_de_publicacion_fase_*` traen la misma fecha **5 horas antes**; en los 20 procesos revisados pasó siempre.
- `fecha_carga` de los archivos es la medianoche UTC escrita en hora de Colombia: aparece como las 19:00 del día anterior. Solo sirve para comparar días.
- El cronograma de la página muestra la apertura **programada**. En el proceso `CO1.BDOS.2840379` decía 11 de marzo, pero la resolución se cargó el 14, igual que la fila de datos abiertos. La revisión manual de Faro usó el cronograma; frente a él, la medida nueva cae el mismo día en 12 de 16 procesos y a un día o menos en 14.

## Límites

- La referencia viene de la misma plataforma: es un dato distinto, pero no una fuente externa a SECOP.
- Solo hay referencia cuando el archivo se llama "apertura". El 14% restante podría comportarse distinto.
- El resultado del resto del país pesa igual a cada departamento, así que no es un promedio nacional. Varía de 64% (Cauca) a 100% en departamentos con muy pocos casos.
- Se compara por días, no por horas.
- Que la medida sea correcta no dice nada sobre si un plazo corto es un problema.

## Repetirlo

```
uv run estudio/datos.py   # unos 30 minutos; escribe data/estudio/
uv run estudio/medir.py   # imprime las tablas de abajo y escribe estudio/validacion.csv
```

[validacion.csv](validacion.csv) tiene las fechas de los 7.689 procesos de la muestra, sin nombres de proveedores ni de archivos. Los datos de SECOP cambian cada día, así que una descarga nueva dará cifras parecidas, no idénticas.

## Tablas completas

**Cobertura**

|  | Procesos buscados | Con resolución | % | Departamentos |
|---|---|---|---|---|
| Caldas | 2960 | 2548 | 86,1 | 1 |
| Resto del país | 4729 | 4092 | 86,5 | 33 |

**Acierto por medida: Caldas**

| Medida | n | Día exacto % | A 1 día o menos % | Mediana del error (días) |
|---|---|---|---|---|
| Publicación más antigua | 2548 | 0,1 | 0,1 | -12,0 |
| Fila de la oferta adjudicada | 2548 | 39,6 | 44,4 | 2,0 |
| Primera fase de oferta (Faro) | 2548 | 91,0 | 95,0 | 0,0 |

**Medida de Faro por modalidad: Caldas**

| Modalidad | Le falta la manifestación | n | Día exacto % | A 1 día o menos % |
|---|---|---|---|---|
| Selección Abreviada de Menor Cuantía | no | 1387 | 94,8 | 98,6 |
| Selección abreviada subasta inversa | no aplica | 459 | 93,5 | 98,0 |
| Concurso de méritos abierto | no aplica | 281 | 95,0 | 97,9 |
| Licitación pública Obra Publica | no aplica | 191 | 93,2 | 97,9 |
| Licitación pública | no aplica | 127 | 91,3 | 94,5 |
| Selección Abreviada de Menor Cuantía | sí | 87 | 1,1 | 5,7 |
| Seleccion Abreviada Menor Cuantia Sin Manifestacion Interes | no aplica | 16 | 81,3 | 93,8 |

**Acierto por medida: Resto del país**

| Medida | n | Día exacto % | A 1 día o menos % | Mediana del error (días) |
|---|---|---|---|---|
| Publicación más antigua | 4092 | 0,2 | 0,3 | -11,0 |
| Fila de la oferta adjudicada | 4092 | 43,5 | 52,7 | 1,0 |
| Primera fase de oferta (Faro) | 4092 | 83,3 | 93,9 | 0,0 |

**Medida de Faro por modalidad: Resto del país**

| Modalidad | Le falta la manifestación | n | Día exacto % | A 1 día o menos % |
|---|---|---|---|---|
| Selección Abreviada de Menor Cuantía | no | 1877 | 87,5 | 97,5 |
| Selección abreviada subasta inversa | no aplica | 1118 | 83,5 | 95,5 |
| Concurso de méritos abierto | no aplica | 430 | 84,9 | 95,6 |
| Licitación pública | no aplica | 266 | 84,2 | 96,2 |
| Licitación pública Obra Publica | no aplica | 251 | 87,6 | 96,4 |
| Selección Abreviada de Menor Cuantía | sí | 125 | 0,0 | 8,8 |
| Seleccion Abreviada Menor Cuantia Sin Manifestacion Interes | no aplica | 25 | 88,0 | 96,0 |

**Solo los que marcaría la regla (sin los no medibles)**

|  | Marcados con resolución | Día exacto % | A 1 día o menos % |
|---|---|---|---|
| Caldas | 110 | 94,5 | 98,2 |
| Resto del país | 169 | 85,8 | 94,7 |

**Por departamento (medibles)**

| Departamento | n | Día exacto % | A 1 día o menos % |
|---|---|---|---|
| Cauca | 131 | 64,1 | 87,8 |
| Risaralda | 105 | 65,7 | 84,8 |
| Córdoba | 141 | 71,6 | 99,3 |
| Vichada | 135 | 75,6 | 93,3 |
| Guainía | 36 | 77,8 | 88,9 |
| Magdalena | 118 | 78,8 | 95,8 |
| Amazonas | 74 | 79,7 | 89,2 |
| Distrito Capital de Bogotá | 131 | 80,2 | 97,7 |
| Bolívar | 119 | 80,7 | 98,3 |
| Putumayo | 115 | 80,9 | 94,8 |
| Caquetá | 130 | 81,5 | 94,6 |
| Valle del Cauca | 119 | 82,4 | 91,6 |
| San Andrés, Providencia y Santa Catalina | 124 | 83,1 | 91,9 |
| Sucre | 120 | 84,2 | 96,7 |
| Tolima | 127 | 86,6 | 97,6 |
| Antioquia | 133 | 88,7 | 99,2 |
| Santander | 141 | 88,7 | 97,9 |
| Meta | 135 | 88,9 | 99,3 |
| No Definido | 130 | 89,2 | 99,2 |
| Huila | 133 | 89,5 | 97,0 |
| Cundinamarca | 138 | 89,9 | 97,1 |
| Casanare | 125 | 90,4 | 100,0 |
| Quindío | 122 | 91,0 | 99,2 |
| La Guajira | 135 | 91,1 | 97,0 |
| Nariño | 137 | 92,0 | 97,8 |
| Norte de Santander | 122 | 92,6 | 97,5 |
| Atlántico | 129 | 93,0 | 100,0 |
| Chocó | 131 | 93,9 | 98,5 |
| Caldas | 2461 | 94,2 | 98,1 |
| Guaviare | 125 | 94,4 | 99,2 |
| Cesar | 143 | 95,8 | 98,6 |
| Arauca | 124 | 96,0 | 100,0 |
| Boyacá | 131 | 96,9 | 98,5 |
| Vaupés | 8 | 100,0 | 100,0 |

**Plazo mediano en días según desde dónde se mida (todos los procesos medibles, sin muestra)**

|  | Procesos | Desde la publicación más antigua | Desde la apertura (Faro) |
|---|---|---|---|
| Caldas | 2865 | 21,8 | 9,7 |
| Distrito Capital de Bogotá | 46750 | 25,7 | 11,4 |
| Resto del país | 76704 | 20,1 | 8,0 |

**Fases que no están en fases_de_oferta.csv**

| Fase | Filas | Adjudicadas |
|---|---|---|
| Presentación de observaciones | 152051 | 0 |
| Clarification submission | 9312 | 0 |
|  | 5146 | 1 |
| Pré-Calificación de competidores | 3610 | 0 |
| Selección de ofertas (borrador) | 1934 | 0 |
| Presentación de Observaciones | 101 | 0 |
| Presentación de observaciones (precalificación) | 14 | 0 |
| Presentación de oferta (precalificación) | 13 | 0 |
| Pré-Calificación de competidores (borrador) | 1 | 0 |
