# Faro

Alertas explicables sobre la contratación pública en Caldas (SECOP II).

Faro **no acusa**: señala procesos con características que vale la pena revisar y explica por qué. Una alerta no es una prueba de corrupción.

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
uv run faro.py        # ejecuta todas las reglas de reglas/*.sql
uv run pytest         # pruebas; también corren en GitHub Actions en cada push
```

## Estructura

- `reglas/`: una regla por archivo `.sql`. Cada una devuelve los contratos marcados y una columna `porque` con la explicación.
- `referencias/`: tablas de apoyo (SMMLV por año, modalidades competitivas). Cada `.csv` se carga como tabla con el mismo nombre.
- `tests/`: cada regla se prueba con casos que deben marcarse y casos que no.

## Reglas

| Regla | Tipo | Resultado en Caldas |
|---|---|---|
| `minima_cuantia_sobre_tope` | Calidad de datos | 3 contratos (Risaralda $503 billones, Personería de Viterbo $2,1 billones, Aguadas $18.000 millones) |
| `unico_oferente` | Alerta | 4.456 procesos competitivos adjudicados con un solo oferente |
| `plazo_corto` | Alerta | 635 procesos en el 5% de plazo más corto de su modalidad |
| `unico_oferente` + `plazo_corto` | Combinación | **303 procesos** |

Un solo oferente es muy común en Caldas (38% en mínima cuantía, 40% en licitación pública), así que por sí sola esa alerta no sirve para priorizar. Combinada con un plazo corto, la lista baja a 303 procesos, que es el tipo de lista que alguien puede revisar a mano. `plazo_corto` no afirma que se haya violado un mínimo legal: compara cada proceso con los de su misma modalidad. Por construcción siempre marca un 5%, aunque todos los plazos de esa modalidad sean razonables (en licitación pública marca plazos de ~22 días).

Lección de `plazo_corto`: la primera versión medía el plazo solo con la fila adjudicada del proceso, y la muestra de revisión lo delató. SECOP crea la fila de "Presentación de oferta" justo antes del cierre (en un caso de Corpocaldas, 1 hora antes, cuando el proceso llevaba 22 días publicado). Así, **el 100% de las alertas de plazo en modalidades con varias fases eran falsas**. Ahora el plazo se cuenta desde la primera publicación de cualquier fase, y hay una prueba para ese caso.

## Revisión manual

`uv run revision/muestra.py` genera [revision/muestra_plazo_corto.csv](revision/muestra_plazo_corto.csv): 20 procesos con ambas alertas, estratificados por modalidad y reproducibles (ordenados por hash del id). Las columnas `revision_*` se llenan a mano después de abrir el `enlace` en SECOP II.

Lección de esta primera regla: con el tope legal estricto (100 SMMLV) salían 51 contratos, pero 48 lo superaban solo entre 1,0 y 1,5 veces, que es lo que se explica por las adiciones legales de hasta el 50%. Una regla ingenua habría marcado 48 falsos positivos.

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

## Siguientes pasos

1. **Llenar la revisión manual** de la muestra y medir cuántas alertas se sostienen.
2. Más reglas de calidad de datos: fechas incoherentes (cierre antes de publicar), adjudicados con 0 oferentes, procesos adjudicados por $1 y topes en otras modalidades.
3. Combinar las alertas en una priorización explicable (cuántas alertas tiene cada proceso y cuáles).
4. Revisar el estado del arte: U. del Rosario (adiciones), Uniandes DT 120, Fedesarrollo.

## Datos

- Contratos SECOP II: https://www.datos.gov.co/d/jbjy-vk9h
- Procesos SECOP II: https://www.datos.gov.co/d/p6dx-8zbt
