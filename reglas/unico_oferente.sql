-- Tipo: alerta de contratación (bandera roja de Open Contracting: un solo oferente en un proceso competitivo).
-- Por sí sola es muy frecuente en Caldas (~38% en mínima cuantía), así que sirve para combinarla con otras, no para concluir.
-- Se toma el máximo de oferentes entre las fases del portafolio, para no marcar procesos en los que otra fase sí tuvo
-- competencia. Los procesos adjudicados con 0 oferentes son un problema de datos y no se marcan.
WITH portafolios AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
        max(valor_total_adjudicacion) AS valor,
        max(proveedores_unicos_con) AS oferentes
    FROM procesos
    WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
    GROUP BY id_del_portafolio
    HAVING bool_or(adjudicado = 'Si')
)
SELECT
    id_del_portafolio,
    entidad,
    modalidad,
    valor,
    'Proceso competitivo (' || modalidad || ') con un solo oferente' AS porque
FROM portafolios
WHERE oferentes = 1
ORDER BY valor DESC
