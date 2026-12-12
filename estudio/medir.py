"""Compara tres formas de medir la apertura de un proceso con la fecha de carga de su resolución de apertura.

Lee data/estudio/ (ver datos.py) e imprime las tablas de estudio/README.md en Markdown; guarda el detalle por proceso,
sin nombres de archivos, en estudio/validacion.csv.

Uso: uv run estudio/medir.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar  # noqa: E402

AQUI = pathlib.Path(__file__).parent
DATOS = AQUI.parent / "data" / "estudio"
MENOR = "Selección Abreviada de Menor Cuantía"

# Diferencia en días entre la apertura medida y la carga de la resolución. fecha_carga es la medianoche UTC escrita en
# hora de Colombia, así que las dos fechas se comparan como días UTC (+5 horas).
MEDIDAS = {
    "Publicación más antigua": "d_antigua",
    "Fila de la oferta adjudicada": "d_oferta",
    "Primera fase de oferta (Faro)": "d_apertura",
}


def preparar(con):
    con.execute(f"""
        CREATE TABLE medido AS
        SELECT
            id_del_portafolio AS id,
            any_value(departamento_entidad) AS departamento,
            any_value(modalidad_de_contratacion) AS modalidad,
            min(fecha_de_publicacion_del) AS antigua,
            max(fecha_de_publicacion_del) FILTER (WHERE adjudicado = 'Si') AS oferta,
            min(fecha_de_publicacion_del) FILTER (WHERE fase IN (SELECT fase FROM fases_de_oferta)) AS apertura,
            max(fecha_de_recepcion_de) AS cierre,
            any_value(modalidad_de_contratacion) = '{MENOR}'
                AND NOT coalesce(bool_or(fase LIKE 'Manifestación de interés%'), false) AS sin_manifestacion
        FROM '{(DATOS / "procesos.parquet").as_posix()}'
        GROUP BY id_del_portafolio
        HAVING count(*) > 1 AND bool_or(adjudicado = 'Si')""")
    # Los que marcaría la regla: el 5% con menos horas hábiles de su modalidad en su departamento. Los plazos de más
    # de un año son errores de datos y no afectan el 5% más corto.
    con.execute("""
        CREATE TABLE marcado AS
        WITH horas AS (
            SELECT id, departamento, modalidad, (
                SELECT count(*)
                FROM generate_series(date_trunc('hour', apertura) + INTERVAL 1 HOUR, cierre, INTERVAL 1 HOUR) g(h)
                WHERE isodow(h) <= 5 AND hour(h) BETWEEN 9 AND 18 AND h::DATE NOT IN (SELECT fecha FROM festivos)
            ) AS horas
            FROM medido
            WHERE cierre >= apertura AND cierre < apertura + INTERVAL 1 YEAR AND NOT sin_manifestacion
        )
        SELECT id, horas < quantile_cont(horas, 0.05) OVER (PARTITION BY departamento, modalidad) AS marcado FROM horas""")
    dia = "(({} + INTERVAL 5 HOUR)::DATE)"
    con.execute(f"""
        CREATE TABLE v AS
        SELECT m.*, coalesce(k.marcado, false) AS marcado, d.resolucion,
            datediff('day', d.resolucion, {dia.format('m.antigua')}) AS d_antigua,
            datediff('day', d.resolucion, {dia.format('m.oferta')}) AS d_oferta,
            datediff('day', d.resolucion, {dia.format('m.apertura')}) AS d_apertura
        FROM medido m
        JOIN (
            SELECT id_del_portafolio AS id, {dia.format('min(fecha_carga) FILTER (WHERE es_apertura)')} AS resolucion
            FROM read_csv('{(DATOS / "documentos.csv").as_posix()}') GROUP BY 1
        ) d USING (id)
        LEFT JOIN marcado k USING (id)""")


def tabla(con, titulo, encabezado, consulta):
    print(f"\n**{titulo}**\n\n| {' | '.join(encabezado)} |\n|{'---|' * len(encabezado)}")
    for fila in con.execute(consulta).fetchall():
        print("| " + " | ".join("" if c is None else str(c).replace(".", ",") for c in fila) + " |")


def aciertos(col):
    return f"round(100 * avg(({col} = 0)::INT), 1), round(100 * avg((abs({col}) <= 1)::INT), 1)"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    con = conectar(datos=None)
    preparar(con)
    grupo = "CASE WHEN departamento = 'Caldas' THEN 'Caldas' ELSE 'Resto del país' END"
    tabla(con, "Cobertura", ["", "Procesos buscados", "Con resolución", "%", "Departamentos"], f"""
        SELECT {grupo}, count(*), count(resolucion), round(100 * count(resolucion) / count(*), 1),
               count(DISTINCT departamento) FROM v GROUP BY 1 ORDER BY 1""")
    for zona in ("Caldas", "Resto del país"):
        tabla(con, f"Acierto por medida: {zona}", ["Medida", "n", "Día exacto %", "A 1 día o menos %", "Mediana del error (días)"],
              " UNION ALL ".join(f"""SELECT '{n}', count({c}), {aciertos(c)}, median({c})
                  FROM v WHERE resolucion IS NOT NULL AND {grupo} = '{zona}'""" for n, c in MEDIDAS.items()))
        tabla(con, f"Medida de Faro por modalidad: {zona}", ["Modalidad", "Le falta la manifestación", "n", "Día exacto %", "A 1 día o menos %"], f"""
            SELECT modalidad, CASE WHEN modalidad <> '{MENOR}' THEN 'no aplica' WHEN sin_manifestacion THEN 'sí' ELSE 'no' END,
                   count(*), {aciertos('d_apertura')}
            FROM v WHERE d_apertura IS NOT NULL AND {grupo} = '{zona}' GROUP BY 1, 2 ORDER BY 3 DESC""")
    tabla(con, "Solo los que marcaría la regla (sin los no medibles)", ["", "Marcados con resolución", "Día exacto %", "A 1 día o menos %"], f"""
        SELECT {grupo}, count(*), {aciertos('d_apertura')} FROM v WHERE marcado AND d_apertura IS NOT NULL GROUP BY 1 ORDER BY 1""")
    tabla(con, "Por departamento (medibles)", ["Departamento", "n", "Día exacto %", "A 1 día o menos %"], f"""
        SELECT departamento, count(*), {aciertos('d_apertura')} FROM v
        WHERE d_apertura IS NOT NULL AND NOT sin_manifestacion GROUP BY 1 ORDER BY 3""")
    dias = "round(median(epoch(cierre - {}) / 86400), 1)"
    tabla(con, "Plazo mediano en días según desde dónde se mida (todos los procesos medibles, sin muestra)",
          ["", "Procesos", "Desde la publicación más antigua", "Desde la apertura (Faro)"], f"""
        SELECT CASE WHEN departamento IN ('Caldas', 'Distrito Capital de Bogotá') THEN departamento ELSE 'Resto del país' END,
               count(*), {dias.format('antigua')}, {dias.format('apertura')}
        FROM medido WHERE cierre >= apertura AND NOT sin_manifestacion GROUP BY 1 ORDER BY 1""")
    tabla(con, "Fases que no están en fases_de_oferta.csv", ["Fase", "Filas", "Adjudicadas"], f"""
        SELECT fase, count(*), count(*) FILTER (WHERE adjudicado = 'Si') FROM '{(DATOS / "procesos.parquet").as_posix()}'
        WHERE fase IS NULL OR fase NOT IN (SELECT fase FROM fases_de_oferta) GROUP BY 1 ORDER BY 2 DESC LIMIT 12""")
    salida = AQUI / "validacion.csv"
    con.execute(f"""COPY (SELECT id AS id_del_portafolio, departamento, modalidad, antigua, oferta, apertura, cierre,
        sin_manifestacion, marcado, resolucion AS carga_resolucion FROM v ORDER BY departamento, id) TO '{salida.as_posix()}' (HEADER)""")
    print(f"\nDetalle: {salida}")
