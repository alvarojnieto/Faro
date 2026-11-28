"""Ejecuta las reglas de reglas/*.sql sobre los contratos descargados.

Uso: uv run faro.py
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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime los bordes de la tabla
    con = conectar()
    for archivo in sorted(REGLAS.glob("*.sql")):
        resultado = ejecutar(con, archivo.stem)
        print(f"\n## {archivo.stem}: {len(resultado.fetchall())} resultados")
        resultado.limit(10).show(max_width=200)
