"""Descarga SECOP II de Caldas desde datos.gov.co a data/secop2_<dataset>_caldas.parquet.

Guarda también una copia fechada en data/cortes/<fecha>/, para poder repetir un análisis con los datos de ese día.

Uso: uv run descargar.py [contratos|procesos]   (sin argumento descarga ambos)
"""
import csv
import datetime
import io
import json
import pathlib
import shutil
import sys
import urllib.parse
import urllib.request

import duckdb

PAGINA = 50000

# Se omiten a propósito cuentas bancarias y documentos de representantes, supervisores y ordenadores del gasto:
# no se necesitan para las alertas y son datos personales (Ley 1581 de 2012).
DATASETS = {
    "contratos": ("jbjy-vk9h", "departamento='Caldas'", [
        "id_contrato", "proceso_de_compra", "nombre_entidad", "nit_entidad", "ciudad", "orden", "sector",
        "estado_contrato", "codigo_de_categoria_principal", "descripcion_del_proceso", "objeto_del_contrato",
        "tipo_de_contrato", "modalidad_de_contratacion", "justificacion_modalidad_de",
        "fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato", "duraci_n_del_contrato",
        "tipodocproveedor", "documento_proveedor", "proveedor_adjudicado", "es_grupo", "es_pyme",
        "valor_del_contrato", "valor_pagado", "dias_adicionados", "origen_de_los_recursos", "destino_gasto",
        "ultima_actualizacion", "urlproceso",
    ]),
    # Un portafolio (id_del_portafolio = contratos.proceso_de_compra) puede tener varias filas, una por fase.
    "procesos": ("p6dx-8zbt", "departamento_entidad='Caldas'", [
        "id_del_proceso", "id_del_portafolio", "entidad", "nit_entidad", "codigo_entidad", "ciudad_entidad",
        "modalidad_de_contratacion", "fase", "estado_del_procedimiento", "adjudicado",
        "fecha_de_publicacion_del", "fecha_de_ultima_publicaci", "fecha_de_recepcion_de",
        "precio_base", "valor_total_adjudicacion", "proveedores_invitados", "proveedores_que_manifestaron",
        "respuestas_al_procedimiento", "conteo_de_respuestas_a_ofertas", "proveedores_unicos_con",
        "nit_del_proveedor_adjudicado", "nombre_del_proveedor", "urlproceso",
    ]),
}


def pedir(recurso, filtro, ext, **params):
    params["$where"] = filtro
    url = f"https://www.datos.gov.co/resource/{recurso}.{ext}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=300) as r:
        return r.read().decode("utf-8")


def descargar(nombre):
    recurso, filtro, columnas = DATASETS[nombre]
    total = int(json.loads(pedir(recurso, filtro, "json", **{"$select": "count(*)"}))[0]["count"])
    salida = pathlib.Path(__file__).parent / "data" / f"secop2_{nombre}_caldas.csv"
    salida.parent.mkdir(exist_ok=True)
    filas = 0
    with salida.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(columnas)
        for offset in range(0, total, PAGINA):
            texto = pedir(recurso, filtro, "csv", **{"$select": ",".join(columnas), "$order": ":id",
                                                     "$limit": PAGINA, "$offset": offset})
            lector = csv.reader(io.StringIO(texto))
            next(lector)  # encabezado de cada página
            for fila in lector:
                escritor.writerow(fila)
                filas += 1
            print(f"{nombre}: {filas}/{total}")
    assert filas == total, f"{nombre}: se esperaban {total} filas y llegaron {filas}"

    parquet = salida.with_suffix(".parquet")
    duckdb.execute(f"COPY (SELECT * FROM read_csv('{salida.as_posix()}', sample_size=-1)) "
                   f"TO '{parquet.as_posix()}' (FORMAT parquet)")
    salida.unlink()
    # No se publican: traen nombre y documento de proveedores, muchos de ellos personas naturales.
    corte = parquet.parent / "cortes" / datetime.date.today().isoformat()
    corte.mkdir(parents=True, exist_ok=True)
    shutil.copy2(parquet, corte)
    print(f"Listo: {parquet}")


if __name__ == "__main__":
    for nombre in sys.argv[1:] or DATASETS:
        descargar(nombre)
