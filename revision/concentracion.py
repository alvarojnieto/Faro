"""¿Los procesos con plazo corto y un solo oferente los ganan menos proveedores de lo que daría el azar?

Compara cada entidad consigo misma: toma al azar la misma cantidad de procesos de un solo oferente de esa entidad y mira
qué parte ganan los 5 proveedores que más ganan. Comparar una entidad con muchas juntas no sirve: entre muchas
entidades los ganadores siempre se ven más repartidos. No imprime proveedores.

Uso: uv run revision/concentracion.py
"""
import pathlib
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from faro import conectar, ejecutar  # noqa: E402

VECES = 5000


def top5(ganadores):
    return sum(n for _, n in Counter(ganadores).most_common(5)) / len(ganadores)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    random.seed(1)
    con = conectar()
    ejecutar(con, "plazo_corto").create_view("plazo_corto")
    # shortcut: en un proceso por lotes se toma un solo ganador; usar todos si los lotes llegan a pesar
    filas = con.execute("""
        SELECT mode(p.entidad), max(p.proveedores_unicos_con) = 1, p.id_del_portafolio IN (SELECT id_del_portafolio FROM plazo_corto),
               min(proveedor(c.documento_proveedor)) AS ganador
        FROM procesos p JOIN contratos c ON c.proceso_de_compra = p.id_del_portafolio
        WHERE p.modalidad_de_contratacion = 'Mínima cuantía'
        GROUP BY p.id_del_portafolio, p.codigo_entidad
        HAVING bool_or(p.adjudicado = 'Si') AND ganador IS NOT NULL
        ORDER BY p.id_del_portafolio""").fetchall()
    entidades = defaultdict(list)
    for fila in filas:
        entidades[fila[0]].append(fila)

    print("Plazo corto y un solo oferente (entidades con 8 procesos así o más)")
    for entidad, procesos in entidades.items():
        solos = [g for _, uno, _, g in procesos if uno]
        dos = [g for _, uno, corto, g in procesos if uno and corto]
        if len(dos) >= 8:
            azar = sorted(top5(random.sample(solos, len(dos))) for _ in range(VECES))
            p = sum(x >= top5(dos) for x in azar) / VECES
            print(f"  {entidad}: {len(dos)} de {len(solos)}; top 5 gana {top5(dos):.1%}, al azar {azar[VECES // 2]:.1%}, p={p:.3f}")

    print("\nTop 5 en 100 procesos al azar (entidades con 100 o más)")
    grandes = sorted(((sum(top5(random.sample([f[3] for f in ps], 100)) for _ in range(400)) / 400, e)
                      for e, ps in entidades.items() if len(ps) >= 100), reverse=True)
    for puesto, (valor, entidad) in enumerate(grandes, 1):
        print(f"  {puesto}. {entidad}: {valor:.1%}")
