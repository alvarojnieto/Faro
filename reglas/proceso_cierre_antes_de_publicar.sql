-- Tipo: calidad de datos. En un proceso competitivo, el cierre de ofertas es anterior a su primera publicación.
-- Solo modalidades competitivas: en contratación directa (con ofertas) la entidad puede publicar después de
-- recibir la oferta, y eso explicaba casi todos los casos en Caldas.
WITH portafolios AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
        min(fecha_de_publicacion_del) AS publicacion,
        max(fecha_de_recepcion_de) AS cierre
    FROM procesos
    WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
    GROUP BY id_del_portafolio
)
SELECT
    id_del_portafolio,
    entidad,
    modalidad,
    'Cierre de ofertas (' || strftime(cierre, '%Y-%m-%d %H:%M') || ') anterior a la primera publicación ('
        || strftime(publicacion, '%Y-%m-%d %H:%M') || ')' AS porque
FROM portafolios
WHERE cierre < publicacion
ORDER BY id_del_portafolio
