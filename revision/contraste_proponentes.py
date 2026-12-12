"""Contrasta ganador_recurrente y junto_al_tope_mismo_ganador con "Proponentes por Proceso SECOP II" (hgi6-6wh3).

Las reglas sacan el ganador de los contratos. Este conjunto dice, por otro lado, quién ofertó en cada proceso y con un
código propio de cada proveedor. Imprime solo conteos y guarda las diferencias sin nombres ni documentos.

Uso: uv run revision/contraste_proponentes.py   (tarda un par de minutos)
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from descargar import pedir  # noqa: E402
from faro import conectar, ejecutar  # noqa: E402

LOTE = 100

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    con = conectar()
    for regla in ("unico_oferente", "ganador_recurrente", "junto_al_tope_mismo_ganador"):
        ejecutar(con, regla).create_view(regla)
    con.execute("""CREATE TABLE revisar AS
        SELECT id_del_portafolio AS id, any_value(id_del_proceso) FILTER (WHERE adjudicado = 'Si') AS proceso,
               any_value(codigo_entidad) AS entidad, year(min(fecha_de_publicacion_del)) AS anio
        FROM procesos
        WHERE id_del_portafolio IN (SELECT id_del_portafolio FROM unico_oferente
                                    UNION SELECT id_del_portafolio FROM junto_al_tope_mismo_ganador)
        GROUP BY 1""")
    procesos = [p for p, in con.execute("SELECT proceso FROM revisar ORDER BY 1").fetchall()]
    con.execute("CREATE TABLE ofertas (proceso VARCHAR, codigo VARCHAR, nit VARCHAR)")
    for i in range(0, len(procesos), LOTE):
        ids = ",".join(f"'{p}'" for p in procesos[i:i + LOTE])
        filas = json.loads(pedir("hgi6-6wh3", f"id_procedimiento in ({ids})", "json",
                                 **{"$select": "id_procedimiento,codigo_proveedor,nit_proveedor", "$limit": 50000}))
        assert len(filas) < 50000
        con.executemany("INSERT INTO ofertas VALUES (?, ?, ?)",
                        [(f["id_procedimiento"], f.get("codigo_proveedor"), f.get("nit_proveedor")) for f in filas] or [(None,) * 3])
    con.execute("""
        CREATE TABLE ofertantes AS
        SELECT r.id, r.entidad, r.anio, count(DISTINCT o.codigo) AS n, any_value(o.codigo) AS codigo,
               list(DISTINCT proveedor(o.nit)) AS nits
        FROM revisar r LEFT JOIN ofertas o USING (proceso) GROUP BY ALL;
        CREATE TABLE ganadores AS
        SELECT proceso_de_compra AS id, list(DISTINCT proveedor(documento_proveedor)) AS nits FROM contratos GROUP BY 1;
        -- Victorias recontadas sin usar los contratos: mismo código de proveedor, entidad y año.
        CREATE TABLE reconteo AS
        SELECT id, count(*) OVER (PARTITION BY entidad, anio, codigo) AS victorias FROM ofertantes WHERE n = 1""")
    for regla, condicion in (("ganador_recurrente", "o.n = 1 AND v.victorias >= 5"), ("junto_al_tope_mismo_ganador", "o.n >= 1")):
        con.execute(f"""CREATE OR REPLACE TABLE r AS
            SELECT id_del_portafolio AS id, o.n AS ofertantes, list_has_any(o.nits, g.nits) AS gano_un_ofertante,
                   a.porque, v.victorias AS victorias_reconteo, ({condicion}) AS cumple
            FROM {regla} a JOIN ofertantes o ON o.id = id_del_portafolio
            LEFT JOIN ganadores g ON g.id = o.id LEFT JOIN reconteo v ON v.id = o.id""")
        print(f"## {regla}")
        for nombre, filtro in (("marcados", "true"), ("con ofertantes en el otro conjunto", "ofertantes > 0"),
                               ("el ganador del contrato está entre los ofertantes", "gano_un_ofertante"),
                               ("cumplen la condición con el otro conjunto", "cumple")):
            print(f"  {nombre}: {con.execute(f'SELECT count(*) FROM r WHERE {filtro}').fetchall()[0][0]}")
        for fila in con.execute("SELECT id, ofertantes, victorias_reconteo, porque FROM r WHERE NOT coalesce(cumple AND gano_un_ofertante, false) LIMIT 15").fetchall():
            print("   diferencia:", fila)
