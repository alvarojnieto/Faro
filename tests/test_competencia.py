import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "estudio"))
from competencia import preparar, regresion  # noqa: E402

from faro import conectar  # noqa: E402

MC = "Mínima cuantía"


def procesos(con, filas):
    con.execute("""CREATE TABLE p (id_del_portafolio VARCHAR, codigo_entidad BIGINT, departamento_entidad VARCHAR,
        modalidad_de_contratacion VARCHAR, fase VARCHAR, adjudicado VARCHAR, proveedores_unicos_con BIGINT,
        precio_base DOUBLE, fecha_de_publicacion_del TIMESTAMP, fecha_de_recepcion_de TIMESTAMP)""")
    con.executemany("INSERT INTO p VALUES (?, ?, 'Caldas', ?, ?, ?, ?, 1e6, ?, ?)", filas)
    preparar(con, "p")


def test_horas_y_exclusiones():
    con = conectar(datos=None)
    oferta, lunes = "Presentación de oferta", "2026-02-02 08:30"
    procesos(con, [
        # De lunes 8:30 a martes 18:00 hay 20 marcas de hora hábil (9:00 a 18:00, dos días), como en plazo_corto.sql.
        ("dos_dias", 1, MC, oferta, "Si", 1, lunes, "2026-02-03 18:00"),
        ("sin_oferentes", 1, MC, oferta, "Si", 0, lunes, "2026-02-03 18:00"),
        ("cero_horas", 1, MC, oferta, "Si", 2, "2026-02-07 08:00", "2026-02-07 18:00"),
        ("mas_de_un_anio", 1, MC, oferta, "Si", 2, lunes, "2027-06-01 18:00"),
        ("sin_manifestacion", 1, "Selección Abreviada de Menor Cuantía", oferta, "Si", 2, lunes, "2026-02-03 18:00"),
    ])
    assert con.execute("SELECT id, horas, uno FROM base").fetchall() == [("dos_dias", 20, 1)]


def test_regresion_compara_dentro_de_la_celda():
    con = conectar(datos=None)
    # La entidad 1 da más plazo y tiene más procesos con un solo oferente: sin comparar dentro de cada entidad parecería
    # que más plazo trae menos competencia. Dentro de cada una, duplicar el plazo baja 25 puntos el único oferente.
    con.execute("CREATE TABLE base (entidad INT, celda INT, x DOUBLE, uno INT)")
    for entidad, x0, unos in ((1, 5, (4, 3)), (2, 1, (2, 1))):
        for paso in (0, 1):
            con.executemany("INSERT INTO base VALUES (?, ?, ?, ?)",
                            [(entidad, entidad, x0 + paso, int(i < unos[paso])) for i in range(4)])
    n, entidades, coeficiente, inferior, superior = regresion(con)
    assert (n, entidades, round(coeficiente, 6)) == (16, 2, -25)
    assert inferior <= coeficiente <= superior
