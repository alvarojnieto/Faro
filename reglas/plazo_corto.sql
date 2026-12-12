-- Tipo: alerta de contratación (bandera roja de Open Contracting: plazo corto para presentar ofertas).
-- No compara contra el mínimo legal: compara cada proceso con los de su misma modalidad y marca el 5% más corto.
-- Plazo = horas hábiles (lunes a viernes no festivos, 8:00 a 18:00) entre la apertura y el cierre de ofertas.
-- Se usan horas hábiles y no días calendario porque publicar a las 7 p. m. y cerrar a las 8 a. m. dos días después
-- parece casi 2 días, pero deja una jornada para preparar la oferta (patrón típico de La Dorada; ver README).
-- Los festivos vienen de referencias/festivos.csv: generada con la librería holidays 0.107 y verificada contra
-- api-colombia.com (idéntica en 2017-2027) y contra la Ley 2578 de 2026 (nuevo festivo de Chiquinquirá).
-- Apertura = primera publicación de una fase en la que ya se puede participar (referencias/fases_de_oferta.csv). La
-- primera publicación de todas no sirve: es la del proyecto de pliego. Validado contra la fecha de carga de las
-- resoluciones de apertura (estudio/README.md).
-- En menor cuantía la apertura es la fase de manifestación de interés. A algunos procesos les falta esa fila en los
-- datos abiertos y su plazo parecería mucho más corto de lo que fue (1% de aciertos): no se miden.
-- Los plazos negativos son errores de datos: se descartan aquí y los marca proceso_cierre_antes_de_publicar.
WITH portafolios AS (
    SELECT
        id_del_portafolio,
        any_value(entidad) AS entidad,
        any_value(modalidad_de_contratacion) AS modalidad,
        max(valor_total_adjudicacion) AS valor,
        min(fecha_de_publicacion_del) FILTER (WHERE fase IN (SELECT fase FROM fases_de_oferta)) AS apertura,
        max(fecha_de_recepcion_de) AS cierre
    FROM procesos
    WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
    GROUP BY id_del_portafolio
    HAVING bool_or(adjudicado = 'Si') AND cierre >= apertura
       AND (modalidad <> 'Selección Abreviada de Menor Cuantía' OR bool_or(fase LIKE 'Manifestación de interés%'))
),
horas AS (
    SELECT
        p.*,
        -- Cada marca de hora h representa la hora que termina en h: cuenta si cae entre 9:00 y 18:00 (o sea,
        -- trabajo de 8:00 a 18:00) de lunes a viernes no festivos.
        (SELECT count(*)
         FROM generate_series(date_trunc('hour', p.apertura) + INTERVAL 1 HOUR, p.cierre, INTERVAL 1 HOUR) g(h)
         WHERE isodow(h) <= 5 AND hour(h) BETWEEN 9 AND 18
           AND h::DATE NOT IN (SELECT fecha FROM festivos)) AS horas_habiles
    FROM portafolios p
),
umbral AS (
    SELECT modalidad, quantile_cont(horas_habiles, 0.05) AS p5
    FROM horas
    GROUP BY modalidad
)
SELECT
    h.id_del_portafolio,
    h.entidad,
    h.modalidad,
    h.valor,
    h.horas_habiles,
    h.horas_habiles || ' horas hábiles para ofertar (apertura ' || strftime(h.apertura, '%d/%m/%Y %H:%M')
        || ', cierre ' || strftime(h.cierre, '%d/%m/%Y %H:%M') || '); el 95% de los procesos de ' || h.modalidad
        || ' tuvo ' || ceil(u.p5)::INT || ' o más' AS porque
FROM horas h
JOIN umbral u USING (modalidad)
WHERE h.horas_habiles < u.p5
ORDER BY h.valor DESC
