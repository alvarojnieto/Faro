"""Ejecuta las reglas de reglas/*.sql y arma la priorización de procesos con alertas.

Uso: uv run faro.py   (escribe data/priorizacion.csv)
"""
import pathlib
import sys

import duckdb

RAIZ = pathlib.Path(__file__).parent
REGLAS = RAIZ / "reglas"
DATOS = RAIZ / "data"


def conectar(datos=DATOS):
    """Conexión con referencias/*.csv como tablas. Con datos=None, las tablas de SECOP las crea quien llama (pruebas)."""
    con = duckdb.connect()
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
            string_agg(DISTINCT a.porque, '; ' ORDER BY a.porque) AS porque,
            any_value(p.urlproceso) AS enlace
        FROM alertas a
        ANTI JOIN errores e ON a.id_del_portafolio = e.id
        JOIN procesos p USING (id_del_portafolio)
        GROUP BY a.id_del_portafolio
        ORDER BY n_alertas DESC, valor DESC, a.id_del_portafolio
    """)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime los bordes de la tabla
    con = conectar()
    for regla in reglas():
        print(f"## {regla} ({tipo(regla)}): {len(ejecutar(con, regla).fetchall())} resultados")
    priorizacion = priorizar(con)
    salida = DATOS / "priorizacion.csv"
    priorizacion.write_csv(str(salida))
    print(f"\n## Priorización: {len(priorizacion.fetchall())} procesos -> {salida}")
    priorizacion.aggregate("n_alertas, count(*) AS procesos", "n_alertas").order("n_alertas DESC").show()
    priorizacion.select("entidad, modalidad, valor, alertas").limit(10).show(max_width=200)
