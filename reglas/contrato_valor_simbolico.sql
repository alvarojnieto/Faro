-- Tipo: calidad de datos. Valor entre $1 y $999: casi siempre un valor de relleno (p. ej., $1) en vez del real.
-- No se marcan comodatos ni "Otro" (convenios), donde un valor simbólico es legítimo porque no hay precio.
-- Tampoco los de valor 0: la mayoría son comodatos, arrendamientos o convenios.
SELECT
    id_contrato,
    nombre_entidad,
    tipo_de_contrato,
    valor_del_contrato,
    'Contrato de ' || tipo_de_contrato || ' por $' || valor_del_contrato::BIGINT AS porque
FROM contratos
WHERE valor_del_contrato > 0
  AND valor_del_contrato < 1000
  AND tipo_de_contrato NOT IN ('Comodato', 'Otro')
ORDER BY id_contrato
