"""Muestra de 20 procesos con único oferente + plazo corto para revisar a mano en SECOP II.

Estratificada por modalidad (si no, casi todo sería mínima cuantía) y reproducible: el orden es un hash del id,
no azar. Las columnas `revision_*` se llenan a mano.

Generó revision/muestra_plazo_corto.csv con el commit 6a7b700 (reglas de esa fecha); hoy daría otra muestra.

Uso: uv run revision/muestra.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar, ejecutar  # noqa: E402

con = conectar()
for regla in ("unico_oferente", "plazo_corto"):
    ejecutar(con, regla).create_view(regla)

salida = pathlib.Path(__file__).parent / "muestra_plazo_corto.csv"
if salida.exists():
    sys.exit(f"{salida} ya existe y puede tener revisión manual; muévelo o bórralo antes de generar otra muestra.")
con.sql(f"""
COPY (
    WITH candidatos AS (
        SELECT
            p.modalidad, p.entidad, p.id_del_portafolio, p.valor, p.dias AS dias_calculados,
            min(pr.fecha_de_publicacion_del) AS publicacion_datos,
            max(pr.fecha_de_recepcion_de) AS cierre_datos,
            any_value(pr.urlproceso) AS enlace
        FROM plazo_corto p
        JOIN unico_oferente USING (id_del_portafolio)
        JOIN procesos pr USING (id_del_portafolio)
        GROUP BY ALL
    )
    SELECT
        modalidad, entidad, id_del_portafolio, valor, dias_calculados, publicacion_datos, cierre_datos, enlace,
        '' AS revision_publicacion_secop, '' AS revision_cierre_secop,
        '' AS revision_plazo_correcto, '' AS revision_notas
    FROM candidatos
    ORDER BY row_number() OVER (PARTITION BY modalidad ORDER BY hash(id_del_portafolio)), modalidad
    LIMIT 20
) TO '{salida.as_posix()}' (HEADER)
""")
print(f"Listo: {salida}")
