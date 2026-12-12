-- Tipo: alerta de contratación (bandera roja de posible fraccionamiento: el mismo proveedor recibe, en pocos días,
-- varios contratos de mínima cuantía de la misma entidad, cada uno justo bajo el tope de esa modalidad).
-- El tope de mínima cuantía es el 10% de la menor cuantía de la entidad, que depende de su presupuesto en tramos
-- (Ley 1150 de 2007, art. 2): 28, 45, 65, 85 o 100 SMMLV. El presupuesto no está en los datos, así que el tope se
-- deduce solo cuando la entidad lo demostró: su adjudicación máxima del año cae a menos del 2% de un tramo (en
-- La Dorada es exactamente 28,000 SMMLV todos los años). Junto al tope = 95% del tope o más.
-- La entidad se identifica por codigo_entidad de SECOP, no por NIT: varias entidades comparten NIT.
-- Un proceso por lotes puede tener varios ganadores: cuenta para cada uno.
-- Comprar junto al tope, por sí solo, no se marca: en Caldas pasa en el 9% de los procesos de mínima cuantía.
WITH mc AS (
    SELECT
        pr.id_del_portafolio,
        any_value(pr.entidad) AS entidad,
        any_value(pr.codigo_entidad) AS codigo,
        min(pr.fecha_de_publicacion_del) AS publicacion,
        year(min(pr.fecha_de_publicacion_del)) AS anio,
        max(pr.valor_total_adjudicacion) AS valor
    FROM procesos pr
    WHERE pr.modalidad_de_contratacion = 'Mínima cuantía'
    GROUP BY pr.id_del_portafolio
    HAVING bool_or(pr.adjudicado = 'Si')
),
maximos AS (
    -- Valores sobre 100 SMMLV son errores de datos (ver minima_cuantia_sobre_tope) y no definen el tope.
    SELECT mc.codigo, mc.anio, max(mc.valor / s.valor) AS max_smmlv, any_value(s.valor) AS smmlv
    FROM mc JOIN smmlv s ON s.anio = mc.anio
    WHERE mc.valor / s.valor <= 100
    GROUP BY mc.codigo, mc.anio
),
topes AS (
    SELECT m.codigo, m.anio, t.tramo, t.tramo * m.smmlv AS tope
    FROM maximos m
    JOIN (SELECT unnest([28, 45, 65, 85, 100]) AS tramo) t ON abs(m.max_smmlv - t.tramo) / t.tramo < 0.02
),
ganadores AS (
    SELECT DISTINCT proceso_de_compra AS id_del_portafolio, proveedor(documento_proveedor) AS ganador
    FROM contratos
    WHERE proveedor(documento_proveedor) IS NOT NULL
),
junto AS (
    SELECT mc.*, g.ganador, t.tramo, t.tope
    FROM mc
    JOIN topes t USING (codigo, anio)
    JOIN ganadores g USING (id_del_portafolio)
    WHERE mc.valor >= 0.95 * t.tope
)
SELECT
    a.id_del_portafolio,
    any_value(a.entidad) AS entidad,
    any_value(a.valor) AS valor,
    count(DISTINCT b.id_del_portafolio) AS otros_30_dias,
    'Adjudicado por el ' || round(100 * any_value(a.valor) / any_value(a.tope))::INT || '% del tope de mínima cuantía de la entidad ('
        || any_value(a.tramo) || ' SMMLV); el mismo ganador recibió ' || CASE count(DISTINCT b.id_del_portafolio)
        WHEN 1 THEN 'otro contrato' ELSE 'otros ' || count(DISTINCT b.id_del_portafolio) || ' contratos' END
        || ' junto al tope de esta entidad en 30 días' AS porque
FROM junto a
JOIN junto b
  ON a.codigo = b.codigo AND a.ganador = b.ganador AND a.id_del_portafolio <> b.id_del_portafolio
 AND abs(date_diff('day', a.publicacion, b.publicacion)) <= 30
GROUP BY a.id_del_portafolio
ORDER BY otros_30_dias DESC, valor DESC, a.id_del_portafolio
