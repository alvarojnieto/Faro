"""Descarga los procesos competitivos de todo el país para estudio/competencia.md a data/estudio/competencia.parquet.

Uso: uv run estudio/datos_competencia.py   (tarda unos 30 minutos)
"""
from datos import CARPETA, COLUMNAS, descargar_procesos, modalidades

if __name__ == "__main__":
    CARPETA.mkdir(parents=True, exist_ok=True)
    descargar_procesos(CARPETA / "competencia.parquet", modalidades(), [*COLUMNAS, "proveedores_unicos_con", "precio_base"])
