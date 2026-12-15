# Integrante 1: Alejandro Galeano Castro - 2477228
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import copy
import csv
import re

from agente_local import explicar_resultado_dijkstra, extraer_origen_destino
from algoritmos import cargar_grafo_json, dijkstra


def modificar_peso_arista(grafo: dict, u: str, v: str, nuevo_peso: int) -> dict:
    """
    Descripción de la función: Crea una copia del grafo con el peso actualizado
    para la arista no dirigida u-v (en ambos sentidos).
    Parámetros de entrada:
        grafo (dict): Grafo original.
        u (str): Primer extremo de la arista.
        v (str): Segundo extremo de la arista.
        nuevo_peso (int): Nuevo peso positivo para la arista.
    Resultado esperado:
        dict con el nuevo grafo actualizado.
    """
    g_mod = copy.deepcopy(grafo)
    for x, y in ((u, v), (v, u)):
        g_mod[x] = [(vecino, nuevo_peso if vecino == y else peso) for vecino, peso in g_mod[x]]
    return g_mod


def _validar_respuesta_agente(respuesta: str, ruta_py: list[str], costo_py: int | None) -> bool:
    """
    Descripción de la función: Comprueba si la respuesta del agente contiene
    la secuencia de nodos de la ruta óptima y el costo total calculado por Python.
    Parámetros de entrada:
        respuesta (str): Texto generado por el agente.
        ruta_py (list[str]): Lista de nodos de la ruta de Python.
        costo_py (int | None): Costo total calculado por Python.
    Resultado esperado:
        bool indicando si coincide ruta y costo.
    """
    if not respuesta or respuesta.startswith("[Error"):
        return False

    tokens_resp = re.findall(r"\b[A-Za-z0-9]+\b", respuesta)
    idx = 0
    for nodo in ruta_py:
        try:
            pos = tokens_resp.index(nodo, idx)
            idx = pos + 1
        except ValueError:
            return False

    costo_ok = costo_py is not None and str(costo_py) in respuesta
    return costo_ok


def ejecutar_pruebas_consistencia(archivo_salida: str = "consistencia_agente.csv") -> None:
    """
    Descripción de la función: Ejecuta 10 consultas de prueba sobre el grafo base y
    con cambios controlados de peso, comparando Python vs. agente y guardando el CSV.
    Parámetros de entrada:
        archivo_salida (str): Nombre del archivo CSV de resultados.
    Resultado esperado:
        None (genera el CSV y muestra el porcentaje de precisión).
    """
    grafo_base = cargar_grafo_json("grafo_8_nodos.json")
    grafo_df_800 = modificar_peso_arista(grafo_base, "D", "F", 800)
    grafo_pb_900 = modificar_peso_arista(grafo_base, "P", "B", 900)

    casos = [
        (1, grafo_base, "Grafo original", "¿Cuál es la ruta de menor costo entre P y V?"),
        (2, grafo_base, "Grafo original", "Calcula el camino más corto desde A hasta V"),
        (3, grafo_base, "Grafo original", "Quiero ir de B a F con el menor costo"),
        (4, grafo_base, "Grafo original", "Ruta mínima de C a E"),
        (5, grafo_base, "Grafo original", "¿Cuál es el menor costo entre P y D?"),
        (6, grafo_base, "Grafo original", "Encuentra la ruta óptima de F a A"),
        (7, grafo_base, "Grafo original", "Menor distancia de B a V"),
        (8, grafo_df_800, "Peso D-F = 800", "Con el nuevo peso en D-F, ¿cuál es la ruta de menor costo entre P y V?"),
        (9, grafo_df_800, "Peso D-F = 800", "¿Cuál es ahora la ruta mínima de B a V si D-F vale 800?"),
        (10, grafo_pb_900, "Peso P-B = 900", "Si P-B sube a 900, ¿cuál es la ruta de menor costo entre P y V?"),
    ]

    nodos_validos = list(grafo_base.keys())
    registros = []
    correctas = 0

    for num, g_actual, escenario, consulta in casos:
        try:
            orig, dest = extraer_origen_destino(consulta, nodos_validos)
            res_py = dijkstra(g_actual, orig, dest)
            resp_agente = explicar_resultado_dijkstra(consulta, res_py, orig, dest)

            ruta_str = " -> ".join(res_py["ruta"])
            costo_py = res_py["costo_total"]
            es_correcto = _validar_respuesta_agente(resp_agente, res_py["ruta"], costo_py)
        except Exception as e:
            orig, dest = None, None
            ruta_str = ""
            costo_py = None
            resp_agente = f"[Error en consulta]: {e}"
            es_correcto = False

        if es_correcto:
            correctas += 1

        registros.append({
            "num_consulta": num,
            "escenario": escenario,
            "origen": orig,
            "destino": dest,
            "ruta_python": ruta_str,
            "costo_python": costo_py,
            "respuesta_agente": resp_agente.replace("\n", " "),
            "validacion": "correcto" if es_correcto else "incorrecto",
        })
        print(
            f"Consulta {num:02d} [{escenario}] ({orig}->{dest}): "
            f"{'correcto' if es_correcto else 'incorrecto'} | Py: {ruta_str} ({costo_py})"
        )

    precision = (correctas / len(casos)) * 100
    print(f"\nPrecisión del agente: {correctas}/{len(casos)} = {precision:.1f}%")

    with open(archivo_salida, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(registros[0].keys()))
        writer.writeheader()
        writer.writerows(registros)


if __name__ == "__main__":
    ejecutar_pruebas_consistencia()