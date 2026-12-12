"""Ejecuta las reglas de reglas/*.sql y arma la priorización de procesos con alertas.

Uso: uv run faro.py   (escribe data/priorizacion.csv, data/entidades.csv y los datos del sitio en docs/)
"""
import datetime
import json
import pathlib
import sys

import duckdb

RAIZ = pathlib.Path(__file__).parent
REGLAS = RAIZ / "reglas"
DATOS = RAIZ / "data"


def conectar(datos=DATOS):
    """Conexión con referencias/*.csv como tablas. Con datos=None, las tablas de SECOP las crea quien llama (pruebas)."""
    con = duckdb.connect()
    # El mismo proveedor aparece como 900123456, 900.123.456-7 o 9001234567. Se dejan solo los dígitos y, en los NIT de
    # empresa (empiezan por 8 o 9), se quita el dígito de verificación. "No Definido", "0" y similares quedan en NULL.
    con.execute("""CREATE MACRO proveedor(documento) AS (
        SELECT CASE WHEN length(d) < 6 THEN NULL WHEN length(d) = 10 AND d[1] IN ('8', '9') THEN d[:9] ELSE d END
        FROM (SELECT regexp_replace(documento::VARCHAR, '[^0-9]', '', 'g') AS d))""")
    for csv in (RAIZ / "referencias").glob("*.csv"):
        con.execute(f"CREATE TABLE {csv.stem} AS SELECT * FROM read_csv('{csv.as_posix()}')")
    if datos:
        for tabla in ("contratos", "procesos"):
            parquet = pathlib.Path(datos) / f"secop2_{tabla}_caldas.parquet"
            con.execute(f"CREATE VIEW {tabla} AS SELECT * FROM '{parquet.as_posix()}'")
    return con


def ejecutar(con, regla):
    return con.sql((REGLAS / f"{regla}.sql").read_text(encoding="utf-8"))


def reglas():
    return [archivo.stem for archivo in sorted(REGLAS.glob("*.sql"))]


def verificar_referencias(con):
    """Falla si los datos traen un año que referencias/ no cubre: las reglas lo ignorarían sin avisar."""
    ultimo = con.execute("""SELECT max(anio) FROM (
        SELECT year(fecha_de_firma) AS anio FROM contratos
        UNION ALL SELECT year(fecha_de_publicacion_del) FROM procesos)""").fetchall()[0][0]
    faltan = [nombre for nombre, cubre in (
        ("smmlv.csv", con.execute("SELECT max(anio) FROM smmlv").fetchall()[0][0]),
        ("festivos.csv", con.execute("SELECT max(year(fecha)) FROM festivos").fetchall()[0][0]),
    ) if ultimo is not None and cubre < ultimo]
    if faltan:
        raise SystemExit(f"Los datos llegan a {ultimo}, pero {', '.join(faltan)} no cubre ese año: agréguelo en referencias/.")


def tipo(regla):
    """'alerta' o 'calidad', según la primera línea de la regla."""
    primera = (REGLAS / f"{regla}.sql").read_text(encoding="utf-8").splitlines()[0]
    for t in ("alerta", "calidad"):
        if primera.startswith(f"-- Tipo: {t}"):
            return t
    raise ValueError(f"{regla}.sql debe empezar con '-- Tipo: alerta' o '-- Tipo: calidad de datos'")


def priorizar(con):
    """Procesos con alguna alerta, sin los que tienen errores de datos, ordenados por número de alertas y valor.

    Un error de datos en un contrato excluye el proceso del que salió (contratos.proceso_de_compra).
    """
    alertas, errores = [], []
    for regla in reglas():
        resultado = ejecutar(con, regla)
        resultado.create_view(regla)
        llave = resultado.columns[0]
        if tipo(regla) == "alerta":
            assert llave == "id_del_portafolio", f"la alerta {regla} debe devolver id_del_portafolio primero"
            alertas.append(f"SELECT id_del_portafolio, '{regla}' AS regla, porque FROM {regla}")
        elif llave == "id_del_portafolio":
            errores.append(f"SELECT id_del_portafolio AS id FROM {regla}")
        else:
            errores.append(f"SELECT c.proceso_de_compra AS id FROM {regla} JOIN contratos c USING (id_contrato)")
    return con.sql(f"""
        WITH alertas AS ({' UNION ALL '.join(alertas)}),
             errores AS ({' UNION '.join(errores)})
        SELECT
            a.id_del_portafolio,
            any_value(p.entidad) AS entidad,
            any_value(p.modalidad_de_contratacion) AS modalidad,
            max(p.valor_total_adjudicacion) AS valor,
            count(DISTINCT a.regla) AS n_alertas,
            string_agg(DISTINCT a.regla, ', ' ORDER BY a.regla) AS alertas,
            string_agg(DISTINCT a.porque, ' | ' ORDER BY a.porque) AS porque,
            any_value(p.urlproceso) AS enlace
        FROM alertas a
        ANTI JOIN errores e ON a.id_del_portafolio = e.id
        JOIN procesos p USING (id_del_portafolio)
        GROUP BY a.id_del_portafolio
        ORDER BY n_alertas DESC, valor DESC, a.id_del_portafolio
    """)


def por_entidad(con, minimo=20):
    """Proporción de procesos competitivos adjudicados de cada entidad que están en la priorización.

    La entidad es codigo_entidad de SECOP, no el NIT: varias entidades comparten NIT (Alcaldía y Personería de un
    municipio). Se muestra su nombre más frecuente, porque el mismo código aparece con varias grafías.

    Entidades con menos de `minimo` procesos no se muestran: con pocos casos, un solo proceso da tasas extremas.
    shortcut: el denominador incluye los procesos excluidos por errores de datos (~0,3% en Caldas); restarlos
    si esa proporción crece.
    """
    priorizar(con).create_view("priorizacion")
    return con.sql(f"""
        WITH base AS (
            SELECT id_del_portafolio, any_value(codigo_entidad) AS codigo, any_value(entidad) AS entidad
            FROM procesos
            WHERE modalidad_de_contratacion IN (SELECT modalidad FROM modalidades_competitivas)
            GROUP BY id_del_portafolio
            HAVING bool_or(adjudicado = 'Si')
        ),
        conteo AS (
            SELECT
                b.codigo,
                mode(b.entidad) AS entidad,
                count(*) AS procesos,
                count(p.id_del_portafolio) AS con_alerta,
                count(*) FILTER (WHERE p.n_alertas >= 2) AS con_2_alertas
            FROM base b
            LEFT JOIN priorizacion p USING (id_del_portafolio)
            GROUP BY b.codigo
        ),
        caldas AS (
            SELECT sum(con_alerta) / sum(procesos) AS tasa, sum(con_2_alertas) / sum(procesos) AS tasa_2 FROM conteo
        )
        SELECT
            c.codigo,
            c.entidad,
            c.procesos,
            c.con_alerta,
            c.con_2_alertas,
            round(c.con_alerta / c.procesos, 3) AS tasa,
            round(c.con_2_alertas / c.procesos, 3) AS tasa_2_alertas,
            replace(c.con_2_alertas || ' de ' || c.procesos || ' procesos competitivos (' || round(100 * c.con_2_alertas / c.procesos, 1)
                || '%) tienen 2 alertas o más; en Caldas es ' || round(100 * k.tasa_2, 1) || '%; con alguna alerta: '
                || round(100 * c.con_alerta / c.procesos, 1) || '% frente a ' || round(100 * k.tasa, 1) || '%', '.', ',') AS porque,
            round(k.tasa, 3) AS tasa_caldas,
            round(k.tasa_2, 3) AS tasa_2_alertas_caldas
        FROM conteo c, caldas k
        WHERE c.procesos >= {int(minimo)}
        ORDER BY tasa_2_alertas DESC, tasa DESC, c.codigo
    """)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime los bordes de la tabla
    con = conectar()
    verificar_referencias(con)
    for regla in reglas():
        print(f"## {regla} ({tipo(regla)}): {len(ejecutar(con, regla).fetchall())} resultados")
    priorizacion = priorizar(con)
    salida = DATOS / "priorizacion.csv"
    priorizacion.write_csv(str(salida))
    print(f"\n## Priorización: {len(priorizacion.fetchall())} procesos -> {salida}")
    priorizacion.aggregate("n_alertas, count(*) AS procesos", "n_alertas").order("n_alertas DESC").show()
    priorizacion.select("entidad, modalidad, valor, alertas").limit(10).show(max_width=200)
    entidades = por_entidad(con)
    entidades.write_csv(str(DATOS / "entidades.csv"))
    print(f"\n## Por entidad (20 procesos o más): {len(entidades.fetchall())} entidades -> {DATOS / 'entidades.csv'}")
    entidades.select("entidad, procesos, con_alerta, con_2_alertas, tasa, tasa_2_alertas").limit(10).show(max_width=200)

    # Datos del sitio público (docs/, servido por GitHub Pages). No incluyen nombres de proveedores.
    SITIO = RAIZ / "docs"
    priorizacion.create_view("sitio_priorizacion")
    entidades.create_view("sitio_entidades")
    for vista in ("priorizacion", "entidades"):
        con.execute(f"COPY sitio_{vista} TO '{(SITIO / f'{vista}.json').as_posix()}' (FORMAT json, ARRAY true)")
    (SITIO / "meta.json").write_text(json.dumps({"generado": datetime.date.today().isoformat()}), encoding="utf-8")
    print(f"\n## Sitio: datos escritos en {SITIO}")
