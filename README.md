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

```
python descargar.py
```

Genera `data/secop2_contratos_caldas.csv`, unos 95 MB, que no se suben al repo. Solo usa la librería estándar de Python.

## Primeros hallazgos (SECOP II, Caldas, nov. 2026)

| Dato | Valor |
|---|---|
| Contratos | 94.681 (2017–2026; de 35 en 2017 a 18.039 en 2026) |
| Entidades / proveedores | 155 / ~25.950 |
| Contratación directa | 67% de los contratos |
| Procesos (dataset p6dx-8zbt) | 184.588 |
| Ciudad "No Definido" | 18,5% |

**Calidad de datos:**
- Hay valores imposibles. Un contrato de mínima cuantía del Municipio de Risaralda (2026) figura por $503 billones, más o menos el presupuesto de la Nación, y uno de la Personería de Viterbo por $2,1 billones. Seguramente son errores de digitación: el primer filtro de Faro debe separar **errores de datos** de **anomalías de contratación**.
- La cobertura es desigual: Aguadas (29), Samaná (15) y Marulanda (4) casi no aparecen en SECOP II. Hay que revisar SECOP I antes de comparar municipios.
- `ultima_actualizacion` está vacía en el 31,8% de los contratos.

## Siguientes pasos

1. Limpiar valores (topes por modalidad según la cuantía legal) y fechas.
2. Unir con el dataset de procesos para obtener el número de oferentes y los días de publicación.
3. Implementar las primeras banderas rojas por reglas (marco de Open Contracting) y revisar a mano una muestra.
4. Revisar el estado del arte: U. del Rosario (adiciones), Uniandes DT 120, Fedesarrollo.

## Datos

- Contratos SECOP II: https://www.datos.gov.co/d/jbjy-vk9h
- Procesos SECOP II: https://www.datos.gov.co/d/p6dx-8zbt
