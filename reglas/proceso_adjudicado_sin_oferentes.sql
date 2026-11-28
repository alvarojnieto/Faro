-- Tipo: calidad de datos. Proceso competitivo adjudicado sin ningún oferente registrado en ninguna de sus fases.
-- Alguien tuvo que ofertar para que hubiera adjudicación, así que falta el dato. unico_oferente no los marca.
WITH portafolios AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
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
    'Proceso de ' || modalidad || ' adjudicado sin ningún oferente registrado' AS porque
FROM portafolios
WHERE oferentes = 0
ORDER BY id_del_portafolio
