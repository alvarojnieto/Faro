-- Tipo: calidad de datos. El contrato termina antes de empezar.
SELECT
    id_contrato,
    nombre_entidad,
    'Fin (' || strftime(fecha_de_fin_del_contrato, '%Y-%m-%d') || ') anterior al inicio ('
        || strftime(fecha_de_inicio_del_contrato, '%Y-%m-%d') || ')' AS porque
FROM contratos
WHERE fecha_de_fin_del_contrato < fecha_de_inicio_del_contrato
ORDER BY id_contrato
