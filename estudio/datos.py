"""Descarga los datos del estudio sobre el plazo para ofertar (ver estudio/README.md) a data/estudio/.

1. procesos.parquet: filas de SECOP II de todo el país en modalidades competitivas con varias fases (sin mínima cuantía).
2. documentos.csv: fecha de carga de los documentos de apertura de una muestra: todos los procesos de Caldas y hasta
   POR_DEPARTAMENTO de cada uno de los demás. El orden es un hash del id: reproducible con los mismos datos.

La fecha de carga es la fuente con la que se valida la medición. Criterio fijado antes de ver los resultados: el nombre
del archivo contiene "apertura" y no habla de abrir ofertas, sobres o propuestas, ni del cierre.

Uso: uv run estudio/datos.py   (tarda unos 30 minutos)
"""
import csv
import io
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import duckdb

RAIZ = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(RAIZ))
from descargar import PAGINA, pedir  # noqa: E402

CARPETA = RAIZ / "data" / "estudio"
COLUMNAS = ["id_del_portafolio", "entidad", "codigo_entidad", "departamento_entidad", "modalidad_de_contratacion", "fase",
            "adjudicado", "fecha_de_publicacion_del", "fecha_de_recepcion_de"]
# Año de carga del archivo -> conjunto de datos.gov.co (el de 2021 incluye los anteriores)
ARCHIVOS = {2021: "f8va-cf4m", 2022: "kgcd-kt7i", 2023: "3skv-9na7", 2024: "nbae-kzan", 2025: "h4m3-b4e2", 2026: "dmgg-8hin"}
POR_DEPARTAMENTO = 150
LOTE = 80
EXCLUIR = re.compile(r"ofert|sobre|propuest|cierre|acta|econ[oó]mic|cuenta|caja", re.I)


def es_apertura(nombre):
    """True si el nombre parece el acto de apertura del proceso (no la apertura de ofertas o sobres)."""
    return "apertura" in nombre.lower() and not EXCLUIR.search(nombre)


def reintentar(funcion, *args, **kwargs):
    for intento in range(5):
        try:
            return funcion(*args, **kwargs)
        except OSError:
            if intento == 4:
                raise
            time.sleep(5 * 2 ** intento)


def modalidades():
    with (RAIZ / "referencias" / "modalidades_competitivas.csv").open(encoding="utf-8") as f:
        return [m["modalidad"] for m in csv.DictReader(f)]


def descargar_procesos(salida, modalidades, columnas):
    filtro = f"modalidad_de_contratacion in ({','.join(repr(m) for m in modalidades)})"
    total = int(json.loads(reintentar(pedir, "p6dx-8zbt", filtro, "json", **{"$select": "count(*)"}))[0]["count"])
    temporal = salida.with_suffix(".csv")
    filas = 0
    with temporal.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(columnas)
        for offset in range(0, total, PAGINA):
            texto = reintentar(pedir, "p6dx-8zbt", filtro, "csv", **{
                "$select": ",".join(columnas), "$order": ":id", "$limit": PAGINA, "$offset": offset})
            lector = csv.reader(io.StringIO(texto))
            next(lector)
            pagina = list(lector)
            escritor.writerows(pagina)
            filas += len(pagina)
            print(f"procesos: {filas}/{total}", flush=True)
    assert filas == total, f"se esperaban {total} filas y llegaron {filas}"
    duckdb.execute(f"COPY (SELECT * FROM read_csv('{temporal.as_posix()}', sample_size=-1)) "
                   f"TO '{salida.as_posix()}' (FORMAT parquet)")
    temporal.unlink()


def pedir_documentos(conjunto, ids):
    filtro = f"proceso in ({','.join(repr(i) for i in ids)}) AND upper(nombre_archivo) like '%APERTURA%'"
    return json.loads(reintentar(pedir, conjunto, filtro, "json",
                                 **{"$select": "proceso,nombre_archivo,fecha_carga", "$limit": 50000}))


def descargar_documentos(procesos, salida):
    por_anio = {}
    # Un archivo de apertura se carga entre la primera publicación y el cierre: se buscan solo esos años.
    for id_, desde, hasta in duckdb.execute(f"""
        SELECT id_del_portafolio, year(min(fecha_de_publicacion_del)) AS desde,
               year(max(fecha_de_recepcion_de)) AS hasta
        FROM '{procesos.as_posix()}'
        GROUP BY id_del_portafolio
        HAVING count(*) > 1 AND bool_or(adjudicado = 'Si') AND desde IS NOT NULL
        QUALIFY any_value(departamento_entidad) = 'Caldas' OR row_number() OVER (
            PARTITION BY any_value(departamento_entidad) ORDER BY hash(id_del_portafolio)) <= {POR_DEPARTAMENTO}
        """).fetchall():
        for anio in range(desde, max(desde, min(hasta or desde, 2026)) + 1):
            por_anio.setdefault(max(anio, 2021), set()).add(id_)
    tareas = [(ARCHIVOS[a], sorted(ids)[i:i + LOTE]) for a, ids in sorted(por_anio.items())
              for i in range(0, len(ids), LOTE)]
    print(f"documentos: {len(tareas)} consultas", flush=True)
    with ThreadPoolExecutor(4) as hilos:
        filas = {(d["proceso"], d["nombre_archivo"], d["fecha_carga"])
                 for lote in hilos.map(lambda t: pedir_documentos(*t), tareas) for d in lote}
    buscados = sorted(set().union(*por_anio.values()))
    with salida.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["id_del_portafolio", "archivo", "fecha_carga", "es_apertura"])
        # Los procesos buscados sin ningún archivo quedan con una fila vacía: hacen falta para saber la cobertura.
        con_archivo = {fila[0] for fila in filas}
        escritor.writerows([id_, "", "", False] for id_ in buscados if id_ not in con_archivo)
        escritor.writerows([id_, nombre, fecha, es_apertura(nombre)] for id_, nombre, fecha in sorted(filas))
    print(f"Listo: {len(buscados)} procesos buscados, {len(con_archivo)} con algún archivo de apertura -> {salida}")


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    descargar_procesos(CARPETA / "procesos.parquet", [m for m in modalidades() if m != "Mínima cuantía"], COLUMNAS)
    descargar_documentos(CARPETA / "procesos.parquet", CARPETA / "documentos.csv")
