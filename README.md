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
uv run descargar.py   # descarga SECOP II de Caldas a data/secop2_contratos_caldas.parquet (~30 MB, no se sube al repo)
uv run faro.py        # ejecuta todas las reglas de reglas/*.sql
uv run pytest         # pruebas; también corren en GitHub Actions en cada push
```

## Estructura

- `reglas/`: una regla por archivo `.sql`. Cada una devuelve los contratos marcados y una columna `porque` con la explicación.
- `referencias/`: tablas de apoyo (p. ej., SMMLV por año).
- `tests/`: cada regla se prueba con casos que deben marcarse y casos que no.

## Reglas

| Regla | Tipo | Resultado en Caldas |
|---|---|---|
| `minima_cuantia_sobre_tope` | Calidad de datos | 3 contratos (Risaralda $503 billones, Personería de Viterbo $2,1 billones, Aguadas $18.000 millones) |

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

1. Más reglas de calidad de datos: fechas incoherentes y topes en otras modalidades.
2. Unir con el dataset de procesos para obtener el número de oferentes y los días de publicación.
3. Implementar las primeras banderas rojas por reglas (marco de Open Contracting) y revisar a mano una muestra.
4. Revisar el estado del arte: U. del Rosario (adiciones), Uniandes DT 120, Fedesarrollo.

## Datos

- Contratos SECOP II: https://www.datos.gov.co/d/jbjy-vk9h
- Procesos SECOP II: https://www.datos.gov.co/d/p6dx-8zbt
