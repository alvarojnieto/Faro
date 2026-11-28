-- Tipo: calidad de datos (no es una alerta de contratación).
-- Contrato de mínima cuantía cuyo valor supera el tope legal.
-- La mínima cuantía es como máximo el 10% de la menor cuantía (Ley 1474 de 2011, art. 94), y la menor
-- cuantía es como máximo 1.000 SMMLV (Ley 1150 de 2007, art. 2), así que el tope es 100 SMMLV del año.
-- El valor publicado incluye adiciones, que pueden llegar al 50% del valor inicial (Ley 80 de 1993, art. 40),
-- así que solo se marca lo que supera 150 SMMLV. Lo más probable es un error de digitación.
SELECT
    c.id_contrato,
    c.nombre_entidad,
    c.valor_del_contrato,
    150 * s.valor AS tope,
    'Mínima cuantía por ' || round(c.valor_del_contrato / s.valor)::BIGINT
        || ' SMMLV; el máximo posible, con adiciones, es 150' AS porque
FROM contratos c
JOIN smmlv s ON s.anio = year(coalesce(c.fecha_de_firma, c.fecha_de_inicio_del_contrato))
WHERE c.modalidad_de_contratacion = 'Mínima cuantía'
  AND c.valor_del_contrato > 150 * s.valor
ORDER BY c.valor_del_contrato DESC
