-- Tipo: alerta de contratación (bandera roja de Open Contracting: plazo corto para presentar ofertas).
-- No compara contra el mínimo legal: compara cada proceso con los de su misma modalidad y marca el 5% más corto.
-- Plazo = desde la primera publicación de CUALQUIER fase del portafolio hasta el cierre de ofertas, en días (con horas).
-- Usar solo la fila adjudicada es un error: SECOP crea la fila de "Presentación de oferta" justo antes del cierre,
-- así que todos los procesos con varias fases parecían de pocas horas. Contar desde la primera fase puede
-- sobrestimar el plazo real (incluye observaciones), lo que deja la regla del lado conservador.
-- shortcut: los plazos negativos (cierre antes de la publicación) son errores de datos y se descartan aquí;
-- convertirlos en una regla de calidad de datos cuando importen.
WITH portafolios AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
        max(valor_total_adjudicacion) AS valor,
        date_diff('hour', min(fecha_de_publicacion_del), max(fecha_de_recepcion_de)) / 24.0 AS dias
    FROM procesos
    WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
    GROUP BY id_del_portafolio
    HAVING bool_or(adjudicado = 'Si') AND dias >= 0
),
umbral AS (
    SELECT modalidad, quantile_cont(dias, 0.05) AS p5
    FROM portafolios
    GROUP BY modalidad
)
SELECT
    p.id_del_portafolio,
    p.entidad,
    p.modalidad,
    p.valor,
    round(p.dias, 1) AS dias,
    'Plazo de ' || round(p.dias, 1) || ' días para ofertar; el 95% de los procesos de ' || p.modalidad
        || ' tuvo ' || round(u.p5, 1) || ' o más' AS porque
FROM portafolios p
JOIN umbral u USING (modalidad)
WHERE p.dias < u.p5
ORDER BY p.valor DESC
