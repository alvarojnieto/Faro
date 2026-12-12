"""Descarga los procesos competitivos de todo el país para estudio/competencia.md a data/estudio/competencia.parquet, y
los que tienen algún archivo de adenda a data/estudio/adendas.csv.

Uso: uv run estudio/datos_competencia.py   (tarda unos 30 minutos)
"""
import csv
import io

from datos import ARCHIVOS, CARPETA, COLUMNAS, descargar_procesos, modalidades, pedir, reintentar

LIMITE = 300000


def descargar_adendas(salida):
    procesos = set()
    for conjunto in ARCHIVOS.values():
        # Sin $group: agrupar en el servidor supera los 5 minutos de espera; las filas repetidas salen en el set.
        texto = reintentar(pedir, conjunto, "upper(nombre_archivo) like '%ADENDA%'", "csv",
                           **{"$select": "proceso", "$limit": LIMITE})
        filas = [fila[0] for fila in csv.reader(io.StringIO(texto))][1:]
        assert 0 < len(filas) < LIMITE, f"{conjunto}: {len(filas)} filas; hay que paginar"
        procesos.update(filas)
        print(f"adendas: {conjunto}, {len(filas)} archivos", flush=True)
    salida.write_text("id_del_portafolio\n" + "\n".join(sorted(procesos)) + "\n", encoding="utf-8")
    print(f"Listo: {len(procesos)} procesos con adenda -> {salida}")


if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    descargar_procesos(CARPETA / "competencia.parquet", modalidades(), [*COLUMNAS, "proveedores_unicos_con", "precio_base"])
    descargar_adendas(CARPETA / "adendas.csv")
