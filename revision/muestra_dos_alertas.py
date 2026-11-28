"""Muestra de 20 procesos con 2 alertas (unico_oferente + plazo_corto) para revisar a mano en SECOP II.

10 del Municipio La Dorada (concentra cerca de la mitad de los casos) y 10 de otras entidades, para compararlos.
Reproducible: el orden es un hash del id, no azar. Las columnas `revision_*` se llenan a mano.

Generó revision/muestra_dos_alertas.csv con el commit 1d2eda5 (reglas de esa fecha); hoy daría otra muestra.

Uso: uv run revision/muestra_dos_alertas.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar, priorizar  # noqa: E402

salida = pathlib.Path(__file__).parent / "muestra_dos_alertas.csv"
if salida.exists():
    sys.exit(f"{salida} ya existe y puede tener revisión manual; muévelo o bórralo antes de generar otra muestra.")

con = conectar()
priorizar(con).create_view("priorizacion")
con.sql(f"""
COPY (
    WITH candidatos AS (
        -- Sin nombre del proveedor: muchos son personas naturales y este archivo se publica (principio 3).
        SELECT p.*, CASE WHEN p.entidad = 'MUNICIPIO LA DORADA' THEN 'La Dorada' ELSE 'Otras' END AS grupo
        FROM priorizacion p
        WHERE p.n_alertas = 2
    )
    SELECT
        grupo, entidad, id_del_portafolio, valor, porque, enlace,
        '' AS revision_plazo_coincide, '' AS revision_oferentes, '' AS revision_objeto, '' AS revision_notas
    FROM candidatos
    QUALIFY row_number() OVER (PARTITION BY grupo ORDER BY hash(id_del_portafolio)) <= 10
    ORDER BY grupo, entidad, id_del_portafolio
) TO '{salida.as_posix()}' (HEADER)
""")
print(f"Listo: {salida}")
