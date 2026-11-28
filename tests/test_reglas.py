import pytest

from faro import conectar, ejecutar


@pytest.fixture
def con():
    con = conectar(contratos=None)
    con.execute("""CREATE TABLE contratos (
        id_contrato VARCHAR, nombre_entidad VARCHAR, modalidad_de_contratacion VARCHAR,
        valor_del_contrato DOUBLE, fecha_de_firma TIMESTAMP, fecha_de_inicio_del_contrato TIMESTAMP)""")
    return con


def marcados(con, regla, *filas):
    con.executemany("INSERT INTO contratos VALUES (?, ?, ?, ?, ?, ?)", filas)
    return {fila[0] for fila in ejecutar(con, regla).fetchall()}


def test_minima_cuantia_sobre_tope(con):
    smmlv_2026 = 1_750_905
    assert marcados(
        con, "minima_cuantia_sobre_tope",
        ("con_adicion_legal", "E", "Mínima cuantía", 150 * smmlv_2026, "2026-05-01", None),
        ("error_digitacion", "E", "Mínima cuantía", 503_591_805_337_600, "2026-10-16", None),
        ("otra_modalidad", "E", "Licitación pública", 10**12, "2026-05-01", None),
        ("sin_fecha_firma", "E", "Mínima cuantía", 10**12, None, "2024-01-01"),
        # 130 millones supera el máximo de 2018 (117 millones), pero no el de 2026 (263 millones).
        ("sobre_tope_2018", "E", "Mínima cuantía", 130_000_000, "2018-03-01", None),
        ("bajo_tope_2026", "E", "Mínima cuantía", 130_000_000, "2026-03-01", None),
    ) == {"error_digitacion", "sin_fecha_firma", "sobre_tope_2018"}
