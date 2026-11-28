"""Ejecuta las reglas de reglas/*.sql sobre los contratos descargados.

Uso: uv run faro.py
"""
import pathlib
import sys

import duckdb

RAIZ = pathlib.Path(__file__).parent
REGLAS = RAIZ / "reglas"
CONTRATOS = RAIZ / "data" / "secop2_contratos_caldas.parquet"


def conectar(contratos=CONTRATOS):
    """Conexión con las tablas de referencia. Con contratos=None, la tabla `contratos` la crea quien llama (pruebas)."""
    con = duckdb.connect()
    con.execute(f"CREATE TABLE smmlv AS SELECT * FROM read_csv('{(RAIZ / 'referencias' / 'smmlv.csv').as_posix()}')")
    if contratos:
        con.execute(f"CREATE VIEW contratos AS SELECT * FROM '{pathlib.Path(contratos).as_posix()}'")
    return con


def ejecutar(con, regla):
    return con.sql((REGLAS / f"{regla}.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la consola de Windows usa cp1252 y no imprime los bordes de la tabla
    con = conectar()
    for archivo in sorted(REGLAS.glob("*.sql")):
        resultado = ejecutar(con, archivo.stem)
        print(f"\n## {archivo.stem}: {len(resultado.fetchall())} contratos")
        resultado.limit(10).show(max_width=200)
