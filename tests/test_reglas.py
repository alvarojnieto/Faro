import pytest

from faro import conectar, ejecutar, por_entidad, priorizar, reglas, tipo, verificar_referencias


@pytest.fixture
def con():
    con = conectar(datos=None)
    con.execute("""CREATE TABLE contratos (
        id_contrato VARCHAR, nombre_entidad VARCHAR, modalidad_de_contratacion VARCHAR, tipo_de_contrato VARCHAR,
        valor_del_contrato DOUBLE, fecha_de_firma TIMESTAMP, fecha_de_inicio_del_contrato TIMESTAMP,
        fecha_de_fin_del_contrato TIMESTAMP, proceso_de_compra VARCHAR, documento_proveedor VARCHAR)""")
    con.execute("""CREATE TABLE procesos (
        id_del_portafolio VARCHAR, entidad VARCHAR, modalidad_de_contratacion VARCHAR, adjudicado VARCHAR,
        proveedores_unicos_con BIGINT, valor_total_adjudicacion DOUBLE,
        fecha_de_publicacion_del TIMESTAMP, fecha_de_recepcion_de TIMESTAMP, urlproceso VARCHAR, nit_entidad VARCHAR, codigo_entidad VARCHAR,
        fase VARCHAR DEFAULT 'Presentación de oferta')""")
    return con


def marcados(con, regla, destino, *filas):
    """destino: tabla y columnas, p. ej. "contratos (id_contrato, valor_del_contrato)"."""
    con.executemany(f"INSERT INTO {destino} VALUES ({', '.join('?' * len(filas[0]))})", filas)
    return {fila[0] for fila in ejecutar(con, regla).fetchall()}


CONTRATO_VALOR = ("contratos (id_contrato, nombre_entidad, modalidad_de_contratacion, valor_del_contrato, "
                  "fecha_de_firma, fecha_de_inicio_del_contrato)")
PROCESO = ("procesos (id_del_portafolio, entidad, modalidad_de_contratacion, adjudicado, proveedores_unicos_con, "
           "valor_total_adjudicacion, fecha_de_publicacion_del, fecha_de_recepcion_de)")


def test_minima_cuantia_sobre_tope(con):
    smmlv_2026 = 1_750_905
    assert marcados(
        con, "minima_cuantia_sobre_tope", CONTRATO_VALOR,
        ("con_adicion_legal", "E", "Mínima cuantía", 150 * smmlv_2026, "2026-05-01", None),
        ("error_digitacion", "E", "Mínima cuantía", 503_591_805_337_600, "2026-10-16", None),
        ("otra_modalidad", "E", "Licitación pública", 10**12, "2026-05-01", None),
        ("sin_fecha_firma", "E", "Mínima cuantía", 10**12, None, "2024-01-01"),
        # 130 millones supera el máximo de 2018 (117 millones), pero no el de 2026 (263 millones).
        ("sobre_tope_2018", "E", "Mínima cuantía", 130_000_000, "2018-03-01", None),
        ("bajo_tope_2026", "E", "Mínima cuantía", 130_000_000, "2026-03-01", None),
    ) == {"error_digitacion", "sin_fecha_firma", "sobre_tope_2018"}


def test_contrato_fin_antes_de_inicio(con):
    assert marcados(
        con, "contrato_fin_antes_de_inicio",
        "contratos (id_contrato, nombre_entidad, fecha_de_inicio_del_contrato, fecha_de_fin_del_contrato)",
        ("al_reves", "E", "2025-06-01", "2025-01-01"),
        ("normal", "E", "2025-01-01", "2025-06-01"),
        ("mismo_dia", "E", "2025-01-01", "2025-01-01"),
        ("sin_fin", "E", "2025-01-01", None),
    ) == {"al_reves"}


def test_contrato_valor_simbolico(con):
    assert marcados(
        con, "contrato_valor_simbolico",
        "contratos (id_contrato, nombre_entidad, tipo_de_contrato, valor_del_contrato)",
        ("consultoria_1_peso", "E", "Consultoría", 1),
        ("servicios_999", "E", "Prestación de servicios", 999),
        ("servicios_1000", "E", "Prestación de servicios", 1000),
        ("comodato_1_peso", "E", "Comodato", 1),
        ("convenio_1_peso", "E", "Otro", 1),
        ("valor_cero", "E", "Consultoría", 0),
    ) == {"consultoria_1_peso", "servicios_999"}


def test_unico_oferente(con):
    lic = "Licitación pública"
    assert marcados(
        con, "unico_oferente", PROCESO,
        ("uno", "E", lic, "Si", 1, 1e9, None, None),
        ("tres", "E", lic, "Si", 3, 1e9, None, None),
        # Una fase con 1 oferente y otra con 3: hubo competencia.
        ("varias_fases", "E", lic, "Si", 1, 1e9, None, None),
        ("varias_fases", "E", lic, "Si", 3, 1e9, None, None),
        ("cero_es_error_de_datos", "E", lic, "Si", 0, 1e9, None, None),
        ("no_adjudicado", "E", lic, "No", 1, 1e9, None, None),
        ("no_competitivo", "E", "Contratación directa", "Si", 1, 1e9, None, None),
    ) == {"uno"}


def test_proceso_adjudicado_sin_oferentes(con):
    lic = "Licitación pública"
    assert marcados(
        con, "proceso_adjudicado_sin_oferentes", PROCESO,
        ("cero", "E", lic, "Si", 0, 1e9, None, None),
        # Fase de observaciones con 0 y fase de oferta con 2: el dato existe.
        ("cero_en_otra_fase", "E", lic, "No", 0, 1e9, None, None),
        ("cero_en_otra_fase", "E", lic, "Si", 2, 1e9, None, None),
        ("no_adjudicado", "E", lic, "No", 0, 1e9, None, None),
        ("no_competitivo", "E", "Contratación directa", "Si", 0, 1e9, None, None),
    ) == {"cero"}


def test_proceso_cierre_antes_de_publicar(con):
    mc = "Mínima cuantía"
    assert marcados(
        con, "proceso_cierre_antes_de_publicar", PROCESO,
        ("al_reves", "E", mc, "Si", 1, 1e6, "2026-01-10", "2026-01-01"),
        ("normal", "E", mc, "Si", 1, 1e6, "2026-01-01", "2026-01-10"),
        # La fase de oferta se publica después del cierre, pero la primera fase fue antes: no es error.
        ("varias_fases", "E", mc, "No", 0, 1e6, "2026-01-01", "2026-01-10"),
        ("varias_fases", "E", mc, "Si", 1, 1e6, "2026-01-11", "2026-01-10"),
        ("sin_cierre", "E", mc, "Si", 1, 1e6, "2026-01-01", None),
        # En contratación directa se puede publicar después de recibir la oferta.
        ("directa", "E", "Contratación Directa (con ofertas)", "Si", 1, 1e6, "2026-01-10", "2026-01-01"),
    ) == {"al_reves"}


def test_plazo_corto(con):
    mc = "Mínima cuantía"
    # Lunes 2 a viernes 6 de febrero de 2026 a las 00:00 (sin festivos): lunes a jueves = 40 horas hábiles.
    normales = [(f"normal_{i}", "E", mc, "Si", 2, 1e6, "2026-02-02", "2026-02-06") for i in range(60)]
    # Horas hábiles: [10, 10, 30, 40 x 60]; el percentil 5 es 40.
    assert marcados(
        con, "plazo_corto", PROCESO,
        *normales,
        ("un_dia", "E", mc, "Si", 1, 1e6, "2026-02-03", "2026-02-04"),
        # Patrón de La Dorada: jueves 19:00 a sábado 08:00 son 37 horas en el calendario, pero solo las
        # 10 horas hábiles del viernes.
        ("de_noche", "E", mc, "Si", 1, 1e6, "2026-02-05 19:00", "2026-02-07 08:00"),
        # Viernes 9 a viernes 16 de enero: lunes a jueves serían 40 horas, pero el lunes 12 es festivo (Reyes),
        # así que son 30. Sin descontar festivos no se marcaría.
        ("con_festivo", "E", mc, "Si", 1, 1e6, "2026-01-09 18:00", "2026-01-16 08:00"),
        ("cierre_antes_de_publicar", "E", mc, "Si", 1, 1e6, "2026-01-10", "2026-01-01"),
        ("sin_cierre", "E", mc, "Si", 1, 1e6, "2026-01-01", None),
        ("no_adjudicado", "E", mc, "No", 1, 1e6, "2026-01-01", "2026-01-02"),
    ) == {"un_dia", "de_noche", "con_festivo"}


def test_plazo_corto_varias_fases(con):
    menor, subasta = "Selección Abreviada de Menor Cuantía", "Selección abreviada subasta inversa"
    obs, interes, oferta = "Presentación de observaciones", "Manifestación de interés (Menor Cuantía)", "Presentación de oferta"
    cierre = "2026-02-20"
    assert marcados(
        con, "plazo_corto",
        "procesos (id_del_portafolio, modalidad_de_contratacion, fase, adjudicado, fecha_de_publicacion_del, "
        "fecha_de_recepcion_de)",
        *[(f"menor_{i}", menor, interes, "Si", "2026-02-02", cierre) for i in range(60)],
        *[(f"subasta_{i}", subasta, oferta, "Si", "2026-02-02", cierre) for i in range(60)],
        # El proyecto de pliego se publicó con tiempo, pero la apertura fue 2 días antes del cierre: es corto.
        ("apertura_tarde", subasta, obs, "No", "2026-01-05", cierre),
        ("apertura_tarde", subasta, oferta, "Si", "2026-02-18", cierre),
        # En menor cuantía el plazo corre desde la manifestación de interés, aunque la fila de oferta se cree
        # 1 hora antes del cierre (caso real de Corpocaldas).
        ("oferta_al_final", menor, obs, "No", "2026-01-05", cierre),
        ("oferta_al_final", menor, interes, "No", "2026-02-02", cierre),
        ("oferta_al_final", menor, oferta, "Si", "2026-02-19 23:00", cierre),
        # Sin la fila de manifestación no se sabe cuándo abrió: no se marca, aunque parezca corto.
        ("sin_manifestacion", menor, obs, "No", "2026-01-05", cierre),
        ("sin_manifestacion", menor, oferta, "Si", "2026-02-18", cierre),
    ) == {"apertura_tarde"}


def test_todas_las_reglas_declaran_tipo():
    assert {tipo(regla) for regla in reglas()} == {"alerta", "calidad"}


def test_priorizar(con):
    mc = "Mínima cuantía"
    con.executemany(f"INSERT INTO {PROCESO} VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [
        *[(f"normal_{i}", "E", mc, "Si", 2, 1e6, "2026-01-01", "2026-01-11") for i in range(19)],
        ("dos_alertas", "E", mc, "Si", 1, 5e6, "2026-01-01", "2026-01-02"),
        ("una_alerta", "E", mc, "Si", 1, 9e6, "2026-01-01", "2026-01-11"),
        # Tendría dos alertas, pero uno de sus contratos termina antes de empezar: error de datos, se excluye.
        ("con_error", "E", mc, "Si", 1, 7e6, "2026-01-01", "2026-01-02"),
    ])
    con.execute("""INSERT INTO contratos (id_contrato, proceso_de_compra, fecha_de_inicio_del_contrato,
        fecha_de_fin_del_contrato) VALUES ('c1', 'con_error', '2026-06-01', '2026-01-01'),
        ('c2', NULL, '2026-06-01', '2026-01-01')""")  # un error sin proceso no debe vaciar la priorización
    filas = priorizar(con).fetchall()
    assert [(f[0], f[4], f[5]) for f in filas] == [
        ("dos_alertas", 2, "plazo_corto, unico_oferente"),
        ("una_alerta", 1, "unico_oferente"),
    ]


def test_por_entidad(con):
    mc = "Mínima cuantía"
    con.executemany(
        "INSERT INTO procesos (id_del_portafolio, entidad, codigo_entidad, modalidad_de_contratacion, adjudicado, "
        "proveedores_unicos_con, valor_total_adjudicacion, fecha_de_publicacion_del, fecha_de_recepcion_de, nit_entidad) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'mismo_nit')", [
            # Entidad A: 20 procesos, 1 con dos alertas. El nombre cambia entre filas; la llave es el código de
            # entidad, y se muestra el nombre más frecuente. A y B comparten NIT, pero son entidades distintas.
            *[(f"a_{i}", "Alcaldía A", "1", mc, "Si", 2, 1e6, "2026-01-01", "2026-01-11") for i in range(19)],
            ("a_dos_alertas", "ALCALDIA A", "1", mc, "Si", 1, 1e6, "2026-01-01", "2026-01-02"),
            # Entidad B: 2 procesos, 1 con una alerta.
            ("b_una_alerta", "Hospital B", "2", mc, "Si", 1, 1e6, "2026-01-01", "2026-01-11"),
            ("b_normal", "Hospital B", "2", mc, "Si", 3, 1e6, "2026-01-01", "2026-01-11"),
            # No adjudicado: no cuenta en el denominador.
            ("b_no_adjudicado", "Hospital B", "2", mc, "No", 3, 1e6, "2026-01-01", "2026-01-11"),
        ])
    filas = por_entidad(con, minimo=2).fetchall()
    assert [f[:5] for f in filas] == [("1", "Alcaldía A", 20, 1, 1), ("2", "Hospital B", 2, 1, 0)]
    assert filas[0][7].startswith("1 de 20 procesos competitivos (5,0%) tienen 2 alertas")
    # Con el mínimo por defecto (20), la entidad B no aparece.
    assert [f[0] for f in por_entidad(con).fetchall()] == ["1"]


def test_ganador_recurrente(con):
    mc = "Mínima cuantía"
    procesos = [
        # Entidad 1, 2025: el proveedor X gana 5 procesos de un solo oferente -> se marcan los 5.
        *[(f"e1_2025_{i}", "1", mc, "Si", 1, "2025-03-01") for i in range(5)],
        # Entidad 1, 2024: X gana 1 -> otro año, no cuenta con los de 2025.
        ("e1_2024", "1", mc, "Si", 1, "2024-03-01"),
        # Entidad 1, 2025: X gana con 2 oferentes -> hubo competencia, ni se marca ni suma.
        ("e1_competido", "1", mc, "Si", 2, "2025-03-01"),
        # Entidad 2, 2025: X gana 4 -> no llega a 5 en esa entidad, aunque comparte NIT con la entidad 1
        # (como la Alcaldía y la Personería de un municipio): se cuenta por código de entidad, no por NIT.
        *[(f"e2_2025_{i}", "2", mc, "Si", 1, "2025-03-01") for i in range(4)],
        # Entidad 3, 2025: X gana 4 solo y un quinto proceso por lotes compartido con Z -> X llega a 5.
        *[(f"e3_2025_{i}", "3", mc, "Si", 1, "2025-03-01") for i in range(4)],
        ("e3_lotes", "3", mc, "Si", 1, "2025-03-01"),
        # Entidad 4, 2025: X gana 5 solo, pero la entidad adjudicó 51 procesos -> menos del 10%, no se marca.
        *[(f"e4_2025_{i}", "4", mc, "Si", 1, "2025-03-01") for i in range(5)],
    ]
    otros = [(f"e4_otro_{i}", "4", mc, "Si", 3, "2025-03-01") for i in range(46)]
    con.executemany(
        "INSERT INTO procesos (id_del_portafolio, codigo_entidad, modalidad_de_contratacion, adjudicado, "
        "proveedores_unicos_con, fecha_de_publicacion_del, nit_entidad) VALUES (?, ?, ?, ?, ?, ?, 'mismo_nit')", procesos + otros)
    con.executemany("INSERT INTO contratos (id_contrato, proceso_de_compra, documento_proveedor) VALUES (?, ?, '1000001')",
                    [(f"c_{p[0]}", p[0]) for p in procesos])
    con.execute("INSERT INTO contratos (id_contrato, proceso_de_compra, documento_proveedor) VALUES ('c_lote_z', 'e3_lotes', '1000002')")
    filas = ejecutar(con, "ganador_recurrente").fetchall()
    assert {f[0] for f in filas} == {f"e1_2025_{i}" for i in range(5)} | {f"e3_2025_{i}" for i in range(4)} | {"e3_lotes"}
    assert filas[0][5] == ("El ganador de este proceso ganó, como único oferente, 5 de los 6 procesos competitivos "
                           "que esta entidad adjudicó en 2025")


def test_junto_al_tope_mismo_ganador(con):
    mc = "Mínima cuantía"
    tope = 28 * 1_750_905  # tramo de 28 SMMLV en 2026
    procesos = [
        # Entidad 1 (demuestra su tope: adjudicó exactamente 28 SMMLV).
        ("demuestra_tope", "1", "1000003", tope, "2026-01-15"),
        ("x_marzo_1", "1", "1000001", 0.97 * tope, "2026-03-01"),
        ("x_marzo_20", "1", "1000001", 0.99 * tope, "2026-03-20"),  # mismo ganador, 19 días después: ambos se marcan
        ("x_junio", "1", "1000001", 0.97 * tope, "2026-06-01"),     # más de 30 días de los otros
        ("z_solo", "1", "1000002", 0.98 * tope, "2026-03-05"),      # otro ganador, solo
        ("x_lejos_del_tope", "1", "1000001", 0.50 * tope, "2026-03-10"),
        # Entidad 2: X tiene uno junto al tope, pero solo uno en esa entidad.
        ("e2_demuestra", "2", "1000003", tope, "2026-01-15"),
        ("e2_x", "2", "1000001", 0.97 * tope, "2026-03-02"),
        # Entidad 3: nunca llega a un tramo (máximo ~17 SMMLV), así que no se deduce su tope.
        ("e3_a", "3", "1000001", 30_000_000, "2026-03-01"),
        ("e3_b", "3", "1000001", 30_000_000, "2026-03-05"),
        # Entidad 4: proceso por lotes con ganadores Q y X; X tiene otro junto al tope 10 días después.
        ("e4_demuestra", "4", "1000003", tope, "2026-01-15"),
        ("e4_lotes", "4", "1000004", 0.98 * tope, "2026-04-01"),
        ("e4_x", "4", "1000001", 0.97 * tope, "2026-04-11"),
    ]
    con.executemany(
        "INSERT INTO procesos (id_del_portafolio, codigo_entidad, modalidad_de_contratacion, adjudicado, "
        "valor_total_adjudicacion, fecha_de_publicacion_del) VALUES (?, ?, ?, 'Si', ?, ?)",
        [(p, nit, mc, v, f) for p, nit, _, v, f in procesos])
    con.executemany("INSERT INTO contratos (id_contrato, proceso_de_compra, documento_proveedor) VALUES (?, ?, ?)",
                    [(f"c_{p}", p, g) for p, _, g, _, _ in procesos])
    con.execute("INSERT INTO contratos (id_contrato, proceso_de_compra, documento_proveedor) VALUES ('c_lote_x', 'e4_lotes', '1000001')")
    filas = ejecutar(con, "junto_al_tope_mismo_ganador").fetchall()
    assert {f[0] for f in filas} == {"x_marzo_1", "x_marzo_20", "e4_lotes", "e4_x"}
    assert "97% del tope de mínima cuantía de la entidad (28 SMMLV)" in dict((f[0], f[4]) for f in filas)["x_marzo_1"]


def test_verificar_referencias(con):
    con.execute("INSERT INTO contratos (id_contrato, fecha_de_firma) VALUES ('hoy', '2026-06-01')")
    verificar_referencias(con)  # 2026 está cubierto: no falla
    con.execute("INSERT INTO contratos (id_contrato, fecha_de_firma) VALUES ('futuro', '2031-01-15')")
    with pytest.raises(SystemExit, match="smmlv.csv, festivos.csv no cubre"):
        verificar_referencias(con)


@pytest.mark.parametrize("documento, esperado", [
    ("900123456", "900123456"),
    ("900.123.456-7", "900123456"),
    ("9001234567", "900123456"),
    # Una cédula de 10 dígitos no trae dígito de verificación.
    ("1053123456", "1053123456"),
    ("No Definido", None),
    ("0000", None),
    (None, None),
])
def test_proveedor_escrito_de_varias_formas(con, documento, esperado):
    assert con.execute("SELECT proveedor(?)", [documento]).fetchall() == [(esperado,)]
