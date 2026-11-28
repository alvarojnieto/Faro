import pytest

from faro import conectar, ejecutar


@pytest.fixture
def con():
    con = conectar(datos=None)
    con.execute("""CREATE TABLE contratos (
        id_contrato VARCHAR, nombre_entidad VARCHAR, modalidad_de_contratacion VARCHAR,
        valor_del_contrato DOUBLE, fecha_de_firma TIMESTAMP, fecha_de_inicio_del_contrato TIMESTAMP)""")
    con.execute("""CREATE TABLE procesos (
        id_del_portafolio VARCHAR, entidad VARCHAR, modalidad_de_contratacion VARCHAR, adjudicado VARCHAR,
        proveedores_unicos_con BIGINT, valor_total_adjudicacion DOUBLE,
        fecha_de_publicacion_del TIMESTAMP, fecha_de_recepcion_de TIMESTAMP)""")
    return con


def marcados(con, tabla, regla, *filas):
    con.executemany(f"INSERT INTO {tabla} VALUES ({', '.join('?' * len(filas[0]))})", filas)
    return {fila[0] for fila in ejecutar(con, regla).fetchall()}


def test_minima_cuantia_sobre_tope(con):
    smmlv_2026 = 1_750_905
    assert marcados(
        con, "contratos", "minima_cuantia_sobre_tope",
        ("con_adicion_legal", "E", "Mínima cuantía", 150 * smmlv_2026, "2026-05-01", None),
        ("error_digitacion", "E", "Mínima cuantía", 503_591_805_337_600, "2026-10-16", None),
        ("otra_modalidad", "E", "Licitación pública", 10**12, "2026-05-01", None),
        ("sin_fecha_firma", "E", "Mínima cuantía", 10**12, None, "2024-01-01"),
        # 130 millones supera el máximo de 2018 (117 millones), pero no el de 2026 (263 millones).
        ("sobre_tope_2018", "E", "Mínima cuantía", 130_000_000, "2018-03-01", None),
        ("bajo_tope_2026", "E", "Mínima cuantía", 130_000_000, "2026-03-01", None),
    ) == {"error_digitacion", "sin_fecha_firma", "sobre_tope_2018"}


def test_unico_oferente(con):
    lic = "Licitación pública"
    assert marcados(
        con, "procesos", "unico_oferente",
        ("uno", "E", lic, "Si", 1, 1e9, None, None),
        ("tres", "E", lic, "Si", 3, 1e9, None, None),
        # Una fase con 1 oferente y otra con 3: hubo competencia.
        ("varias_fases", "E", lic, "Si", 1, 1e9, None, None),
        ("varias_fases", "E", lic, "Si", 3, 1e9, None, None),
        ("cero_es_error_de_datos", "E", lic, "Si", 0, 1e9, None, None),
        ("no_adjudicado", "E", lic, "No", 1, 1e9, None, None),
        ("no_competitivo", "E", "Contratación directa", "Si", 1, 1e9, None, None),
    ) == {"uno"}


def test_plazo_corto(con):
    mc = "Mínima cuantía"
    normales = [(f"normal_{i}", "E", mc, "Si", 2, 1e6, "2026-01-01", "2026-01-11") for i in range(19)]
    # El percentil 5 de [1, 10 x 19, 22] es 10 días: solo el de 1 día queda por debajo.
    assert marcados(
        con, "procesos", "plazo_corto",
        *normales,
        ("un_dia", "E", mc, "Si", 1, 1e6, "2026-01-01", "2026-01-02"),
        # Caso real (Corpocaldas): la fila de oferta se publica 1 hora antes del cierre, pero el proceso
        # se publicó 22 días antes en la fase de observaciones. El plazo cuenta desde ahí.
        ("varias_fases", "E", mc, "No", 0, 1e6, "2026-01-01 08:00", "2026-01-23 15:00"),
        ("varias_fases", "E", mc, "Si", 1, 1e6, "2026-01-23 14:00", "2026-01-23 15:00"),
        ("cierre_antes_de_publicar", "E", mc, "Si", 1, 1e6, "2026-01-10", "2026-01-01"),
        ("sin_cierre", "E", mc, "Si", 1, 1e6, "2026-01-01", None),
        ("no_adjudicado", "E", mc, "No", 1, 1e6, "2026-01-01", "2026-01-02"),
    ) == {"un_dia"}
