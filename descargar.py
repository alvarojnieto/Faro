"""Descarga los contratos SECOP II de Caldas desde datos.gov.co a data/secop2_contratos_caldas.parquet.

Uso: uv run descargar.py
"""
import csv
import io
import json
import pathlib
import urllib.parse
import urllib.request

import duckdb

URL = "https://www.datos.gov.co/resource/jbjy-vk9h"
FILTRO = "departamento='Caldas'"
PAGINA = 50000

# Se omiten a propósito cuentas bancarias y documentos de representantes, supervisores y ordenadores del gasto:
# no se necesitan para las alertas y son datos personales (Ley 1581 de 2012).
COLUMNAS = [
    "id_contrato", "proceso_de_compra", "nombre_entidad", "nit_entidad", "ciudad", "orden", "sector",
    "estado_contrato", "codigo_de_categoria_principal", "descripcion_del_proceso", "objeto_del_contrato",
    "tipo_de_contrato", "modalidad_de_contratacion", "justificacion_modalidad_de",
    "fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato", "duraci_n_del_contrato",
    "tipodocproveedor", "documento_proveedor", "proveedor_adjudicado", "es_grupo", "es_pyme",
    "valor_del_contrato", "valor_pagado", "dias_adicionados", "origen_de_los_recursos", "destino_gasto",
    "ultima_actualizacion", "urlproceso",
]


def pedir(ext, **params):
    params["$where"] = FILTRO
    with urllib.request.urlopen(f"{URL}.{ext}?{urllib.parse.urlencode(params)}", timeout=300) as r:
        return r.read().decode("utf-8")


def main():
    total = int(json.loads(pedir("json", **{"$select": "count(*)"}))[0]["count"])
    salida = pathlib.Path(__file__).parent / "data" / "secop2_contratos_caldas.csv"
    salida.parent.mkdir(exist_ok=True)
    filas = 0
    with salida.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(COLUMNAS)
        for offset in range(0, total, PAGINA):
            texto = pedir("csv", **{"$select": ",".join(COLUMNAS), "$order": ":id",
                                    "$limit": PAGINA, "$offset": offset})
            lector = csv.reader(io.StringIO(texto))
            next(lector)  # encabezado de cada página
            for fila in lector:
                escritor.writerow(fila)
                filas += 1
            print(f"{filas}/{total}")
    assert filas == total, f"Se esperaban {total} filas y llegaron {filas}"

    parquet = salida.with_suffix(".parquet")
    duckdb.execute(f"COPY (SELECT * FROM read_csv('{salida.as_posix()}', sample_size=-1)) "
                   f"TO '{parquet.as_posix()}' (FORMAT parquet)")
    salida.unlink()
    print(f"Listo: {parquet}")


if __name__ == "__main__":
    main()
