"""¿Un plazo corto coincide con tener un solo oferente? Corre el plan de estudio/competencia.md.

Lee data/estudio/competencia.parquet (ver datos_competencia.py) e imprime las tablas en Markdown.

Uso: uv run estudio/competencia.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar  # noqa: E402

PROCESOS = pathlib.Path(__file__).parent.parent / "data" / "estudio" / "competencia.parquet"
ADENDAS = PROCESOS.with_name("adendas.csv")
MENOR = "Selección Abreviada de Menor Cuantía"


def preparar(con, origen):
    """Crea `base`: un proceso por fila con su plazo en horas hábiles, medido de las dos formas, y su celda."""
    # Horas hábiles acumuladas: la resta entre dos horas da lo mismo que contar una por una, como hace plazo_corto.sql.
    con.execute("""
        CREATE TABLE reloj AS
        SELECT h, sum((isodow(h) <= 5 AND hour(h) BETWEEN 9 AND 18 AND h::DATE NOT IN (SELECT fecha FROM festivos))::INT)
            OVER (ORDER BY h) AS acumuladas
        FROM (SELECT unnest(generate_series((SELECT date_trunc('year', min(fecha))::TIMESTAMP FROM festivos),
            (SELECT date_trunc('year', max(fecha))::TIMESTAMP + INTERVAL 1 YEAR FROM festivos), INTERVAL 1 HOUR)) AS h)""")
    con.execute(f"""
        CREATE TABLE todos AS
        WITH p AS (
            SELECT
                id_del_portafolio AS id,
                any_value(codigo_entidad) AS entidad,
                any_value(departamento_entidad) AS departamento,
                any_value(modalidad_de_contratacion) AS modalidad,
                count(*) > 1 AS varias_fases,
                max(proveedores_unicos_con) FILTER (WHERE adjudicado = 'Si') AS oferentes,
                max(precio_base) FILTER (WHERE adjudicado = 'Si') AS precio,
                min(fecha_de_publicacion_del) AS antigua,
                min(fecha_de_publicacion_del) FILTER (WHERE fase IN (SELECT fase FROM fases_de_oferta)) AS apertura,
                max(fecha_de_recepcion_de) AS cierre,
                any_value(modalidad_de_contratacion) = '{MENOR}'
                    AND NOT coalesce(bool_or(fase LIKE 'Manifestación de interés%'), false) AS sin_manifestacion
            FROM {origen}
            GROUP BY id_del_portafolio
            HAVING bool_or(adjudicado = 'Si')
        )
        SELECT p.*, c.acumuladas - a.acumuladas AS horas, c.acumuladas - v.acumuladas AS horas_antigua
        FROM p
        LEFT JOIN reloj a ON a.h = date_trunc('hour', apertura)
        LEFT JOIN reloj v ON v.h = date_trunc('hour', antigua)
        LEFT JOIN reloj c ON c.h = date_trunc('hour', cierre)""")
    con.execute("""
        CREATE TABLE base AS
        SELECT *, (oferentes = 1)::INT AS uno, log2(horas) AS x, log2(horas_antigua) AS x_antigua,
            concat_ws('|', entidad, modalidad, year(apertura),
                      ntile(3) OVER (PARTITION BY modalidad, year(apertura) ORDER BY precio, id)) AS celda
        FROM todos
        WHERE oferentes > 0 AND NOT sin_manifestacion AND horas > 0 AND cierre < apertura + INTERVAL 1 YEAR""")


def regresion(con, filtro="true", x="x"):
    """Puntos porcentuales que cambia `uno` por unidad de x, comparando dentro de cada celda.

    Devuelve (procesos en celdas comparables, entidades, coeficiente, límite inferior, límite superior). Errores
    agrupados por entidad; las celdas están dentro de una entidad, así que no restan grados de libertad.
    """
    return con.execute(f"""
        WITH d AS (
            SELECT entidad, {x} - avg({x}) OVER c AS dx, uno - avg(uno) OVER c AS dy, count(*) OVER c AS n
            FROM base WHERE {filtro} WINDOW c AS (PARTITION BY celda)
        ),
        b AS (SELECT sum(dx * dy) / sum(dx * dx) AS b, sum(dx * dx) AS sxx FROM d),
        g AS (SELECT entidad, sum(dx * (dy - b * dx)) AS s, count(*) AS n FROM d, b WHERE d.n > 1 GROUP BY entidad),
        e AS (SELECT sum(n) AS n, count(*) AS g, sqrt(sum(s * s) * count(*) / (count(*) - 1)) AS raiz FROM g)
        SELECT n, g, 100 * b, 100 * (b - 1.96 * raiz / sxx), 100 * (b + 1.96 * raiz / sxx) FROM b, e""").fetchall()[0]


def coma(valor):
    return f"{valor:+.2f}".replace(".", ",") if isinstance(valor, float) else str(valor)


def tabla(titulo, encabezado, filas):
    print(f"\n**{titulo}**\n\n| {' | '.join(encabezado)} |\n|{'---|' * len(encabezado)}")
    for fila in filas:
        print("| " + " | ".join(map(str, fila)) + " |")


def fila(con, nombre, filtro="true", x="x"):
    n, g, b, inferior, superior = regresion(con, filtro, x)
    if g < 30:  # con tan pocas entidades el intervalo no es confiable
        return nombre, n, g, "muy pocos casos", ""
    return nombre, n, g, coma(b), f"{coma(inferior)} a {coma(superior)}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    con = conectar(datos=None)
    preparar(con, f"'{PROCESOS.as_posix()}'")
    modalidades = [m for m, in con.execute("SELECT modalidad FROM base GROUP BY 1 ORDER BY count(*) DESC").fetchall()]

    tabla("Qué procesos entran", ["", "Procesos"], con.execute("""
        SELECT 'Adjudicados', count(*) FROM todos
        UNION ALL SELECT 'Sin oferentes registrados', count(*) FROM todos WHERE coalesce(oferentes, 0) = 0
        UNION ALL SELECT 'Con oferentes, menor cuantía sin manifestación', count(*) FROM todos WHERE oferentes > 0 AND sin_manifestacion
        UNION ALL SELECT 'Con oferentes, sin plazo válido', (SELECT count(*) FROM todos WHERE oferentes > 0 AND NOT sin_manifestacion) - (SELECT count(*) FROM base)
        UNION ALL SELECT 'Analizados', count(*) FROM base""").fetchall())

    columnas = ["", "Procesos comparables", "Entidades", "Cambio al duplicar el plazo (puntos)", "Intervalo del 95%"]
    tabla("1. Cambio en el porcentaje con un solo oferente cuando el plazo se duplica", columnas, [
        fila(con, "Todas las modalidades"),
        *[fila(con, m, f"modalidad = '{m}'") for m in modalidades]])

    ambas = "varias_fases AND horas_antigua > 0 AND cierre < antigua + INTERVAL 1 YEAR"
    tabla("2. Procesos de varias fases, según cómo se mida el plazo (los mismos procesos)", columnas, [
        fila(con, "Desde la apertura (Faro)", ambas),
        fila(con, "Desde la publicación más antigua", ambas, "x_antigua")])

    tabla("3. Caldas y el resto del país", columnas, [
        fila(con, "Caldas", "departamento = 'Caldas'"),
        fila(con, "Resto del país", "departamento <> 'Caldas'")])

    quintos = con.execute("""
        WITH q AS (SELECT modalidad, uno, horas,
            1 + least(4, floor(5 * percent_rank() OVER (PARTITION BY modalidad ORDER BY horas)))::INT AS q FROM base)
        SELECT modalidad, q, count(*), min(horas), max(horas), round(100 * avg(uno), 1) FROM q GROUP BY 1, 2""").fetchall()
    quintos = {(m, q): f"{str(p).replace('.', ',')}% ({desde}–{hasta} h, n={n})" for m, q, n, desde, hasta, p in quintos}
    tabla("4. Porcentaje con un solo oferente por quinto de plazo (horas hábiles), sin ajustar",
          ["Modalidad", "El más corto", "2", "3", "4", "El más largo"],
          [[m, *[quintos.get((m, q), "") for q in range(1, 6)]] for m in modalidades])

    # Fuera del plan: se agregó después de ver los resultados anteriores.
    def por_desviacion(x):
        desviacion = con.execute(f"""SELECT stddev_pop(d) FROM (
            SELECT {x} - avg({x}) OVER (PARTITION BY celda) AS d, count(*) OVER (PARTITION BY celda) AS n
            FROM base WHERE {ambas}) WHERE n > 1""").fetchall()[0][0]
        return f"{x} / {desviacion}"

    tabla("5. Exploratorio: las dos medidas en la misma escala (cambio por una desviación típica dentro de la celda)",
          [*columnas[:3], "Cambio (puntos)", columnas[4]], [
              fila(con, "Desde la apertura (Faro)", ambas, por_desviacion("x")),
              fila(con, "Desde la publicación más antigua", ambas, por_desviacion("x_antigua"))])

    con.execute("""CREATE TABLE corto AS SELECT id,
        (horas < quantile_cont(horas, 0.05) OVER (PARTITION BY modalidad))::INT AS corto,
        (horas_antigua < quantile_cont(horas_antigua, 0.05) OVER (PARTITION BY modalidad))::INT AS corto_antigua FROM base""")
    marcado = "(SELECT {} FROM corto WHERE corto.id = base.id)"
    tabla("6. Exploratorio: el 5% más corto de su modalidad frente al resto de su celda",
          [*columnas[:3], "Diferencia (puntos)", columnas[4]], [
              fila(con, "Todas las modalidades", x=marcado.format("corto")),
              fila(con, "Varias fases, desde la apertura", ambas, marcado.format("corto")),
              fila(con, "Varias fases, desde la publicación más antigua", ambas, marcado.format("corto_antigua"))])
    tabla("7. Exploratorio: procesos de varias fases en el 5% más corto, según la medida",
          ["Desde la apertura", "Desde la más antigua", "Procesos", "Un solo oferente %"], con.execute(f"""
              SELECT CASE WHEN corto = 1 THEN 'sí' ELSE 'no' END, CASE WHEN corto_antigua = 1 THEN 'sí' ELSE 'no' END,
                     count(*), replace(round(100 * avg(uno), 1)::VARCHAR, '.', ',')
              FROM base JOIN corto USING (id) WHERE {ambas} GROUP BY corto, corto_antigua ORDER BY corto DESC, corto_antigua DESC""").fetchall())

    # Segunda parte del plan: ¿la relación es por las ampliaciones del plazo, que se hacen con adenda?
    con.execute(f"CREATE TABLE adendas AS SELECT * FROM read_csv('{ADENDAS.as_posix()}')")
    con_adenda, sin_adenda = "id IN (FROM adendas)", "id NOT IN (FROM adendas)"
    minima = "modalidad = 'Mínima cuantía'"
    tabla("8. Con y sin adenda: cambio cuando el plazo se duplica", columnas, [
        fila(con, "Todos"),
        fila(con, "Sin adenda", sin_adenda),
        fila(con, "Con adenda", con_adenda),
        fila(con, "Mínima cuantía, todos", minima),
        fila(con, "Mínima cuantía, sin adenda", f"{minima} AND {sin_adenda}"),
        fila(con, "Otras modalidades, todos", f"NOT {minima}"),
        fila(con, "Otras modalidades, sin adenda", f"NOT {minima} AND {sin_adenda}")])
    tabla("9. Procesos con adenda según cuántos oferentes tuvieron", ["Modalidad", "Oferentes", "Procesos", "Con adenda %"],
          con.execute(f"""
              SELECT CASE WHEN {minima} THEN 'Mínima cuantía' ELSE 'Otras' END, CASE WHEN uno = 1 THEN 'uno' ELSE 'varios' END,
                     count(*), replace(round(100 * avg(({con_adenda})::INT), 1)::VARCHAR, '.', ',')
              FROM base GROUP BY 1, 2 ORDER BY 1, 2""").fetchall())
