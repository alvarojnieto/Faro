-- Tipo: alerta de contratación (bandera roja de Open Contracting: un mismo proveedor gana repetidamente procesos
-- competitivos de un solo oferente en la misma entidad).
-- Umbral: 5 o más victorias de un solo oferente en la misma entidad y el mismo año, que además sean el 10% o más de
-- los procesos competitivos que la entidad adjudicó ese año. Sin el porcentaje, la alerta medía sobre todo el tamaño de
-- la entidad: marcaba a quien ganó 5 de 141. El 10% es un corte elegido a criterio: el proveedor que más gana así en una
-- entidad con 20 procesos o más tiene el 5% en la mediana, y el 9% en el tercer cuartil.
-- La entidad se identifica por codigo_entidad de SECOP, no por NIT: varias entidades comparten NIT (la
-- Alcaldía y la Personería de un municipio, por ejemplo).
-- El ganador sale del contrato (contratos.proceso_de_compra): el dataset de procesos casi nunca trae su NIT.
-- Un proceso por lotes puede tener varios ganadores: cuenta para cada uno y se marca si alguno es recurrente.
-- El `porque` no nombra al proveedor (muchos son personas naturales): señala el proceso y la entidad.
WITH competitivos AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(codigo_entidad) AS codigo_entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
        max(valor_total_adjudicacion) AS valor,
        year(min(fecha_de_publicacion_del)) AS anio,
        max(proveedores_unicos_con) AS oferentes
    FROM procesos
    WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
    GROUP BY id_del_portafolio
    HAVING bool_or(adjudicado = 'Si')
),
portafolios AS (
    SELECT *, count(*) OVER (PARTITION BY codigo_entidad, anio) AS procesos_entidad
    FROM competitivos
),
con_ganador AS (
    SELECT DISTINCT p.*, proveedor(c.documento_proveedor) AS ganador
    FROM portafolios p
    JOIN contratos c ON c.proceso_de_compra = p.id_del_portafolio
    WHERE p.oferentes = 1 AND proveedor(c.documento_proveedor) IS NOT NULL
),
recurrencia AS (
    SELECT *, count(*) OVER (PARTITION BY codigo_entidad, ganador, anio) AS victorias
    FROM con_ganador
)
SELECT
    id_del_portafolio,
    any_value(entidad) AS entidad,
    any_value(modalidad) AS modalidad,
    any_value(valor) AS valor,
    max(victorias) AS victorias,
    'El ganador de este proceso ganó, como único oferente, ' || max(victorias) || ' de los ' || any_value(procesos_entidad)
        || ' procesos competitivos que esta entidad adjudicó en ' || any_value(anio) AS porque
FROM recurrencia
WHERE victorias >= 5 AND victorias >= 0.10 * procesos_entidad
GROUP BY id_del_portafolio
ORDER BY victorias DESC, valor DESC, id_del_portafolio
