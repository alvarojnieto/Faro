"""Muestra de 20 procesos para revisar a mano en SECOP II: 10 de ganador_recurrente y 10 de junto_al_tope_mismo_ganador.

Máximo 2 por entidad en cada alerta, para que no salgan todos de la misma. Reproducible: el orden es un hash del id.
Las columnas `revision_*` se llenan a mano con si, no o no_se_ve, sin anotar nombres de proveedores:
- un_oferente: la página muestra un solo oferente (en junto al tope puede haber varios).
- valor_coincide: el valor adjudicado es el de la columna valor.
- explicacion: si el objeto explica el resultado (p. ej., único distribuidor de la zona).

Uso: uv run revision/muestra_ganadores.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar, priorizar  # noqa: E402

salida = pathlib.Path(__file__).parent / "muestra_ganadores.csv"
if salida.exists():
    sys.exit(f"{salida} ya existe y puede tener revisión manual; muévelo o bórralo antes de generar otra muestra.")

con = conectar()
priorizar(con).create_view("priorizacion")
con.execute(f"""
COPY (
    WITH candidatos AS (
        SELECT a.regla, p.entidad, p.id_del_portafolio, p.valor, a.porque, p.enlace,
               row_number() OVER (PARTITION BY a.regla, p.entidad ORDER BY hash(p.id_del_portafolio)) AS en_entidad
        FROM priorizacion p
        JOIN (SELECT id_del_portafolio, 'ganador_recurrente' AS regla, porque FROM ganador_recurrente
              UNION ALL SELECT id_del_portafolio, 'junto_al_tope_mismo_ganador', porque FROM junto_al_tope_mismo_ganador) a
            USING (id_del_portafolio)
    )
    SELECT * EXCLUDE (en_entidad), '' AS revision_un_oferente, '' AS revision_valor_coincide,
           '' AS revision_explicacion, '' AS revision_notas
    FROM candidatos
    WHERE en_entidad <= 2
    QUALIFY row_number() OVER (PARTITION BY regla ORDER BY hash(id_del_portafolio)) <= 10
    ORDER BY regla, entidad, id_del_portafolio
) TO '{salida.as_posix()}' (HEADER)
""")
print(f"Listo: {salida}")
