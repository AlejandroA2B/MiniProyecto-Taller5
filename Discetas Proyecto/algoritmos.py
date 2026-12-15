# Integrante 1: Alejandro Galeano Castro - 2477228
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

from collections import deque
import heapq
import json


def cargar_grafo_json(ruta_archivo: str) -> dict:
    """
    Descripción de la función: Carga un grafo desde un archivo JSON.
    Parámetros de entrada:
        ruta_archivo (str): Ruta del archivo JSON.
    Resultado esperado:
        dict con la lista de adyacencia del grafo.
    """
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        return json.load(f)


def dijkstra(grafo: dict, origen: str, destino: str) -> dict:
    """
    Descripción de la función: Calcula la ruta de costo mínimo entre origen y destino
    usando el algoritmo de Dijkstra desde cero con cola de prioridad (heapq).
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia {nodo: [(vecino, peso), ...]}.
        origen (str): Nodo inicial.
        destino (str): Nodo objetivo.
    Resultado esperado:
        dict con existe_ruta, ruta, costo_total, distancias, predecesores,
        nodos_seleccionados y relajaciones_exitosas.
    """
    if origen not in grafo or destino not in grafo:
        raise ValueError("El nodo de origen o destino no existe en el grafo.")

    for u, vecinos in grafo.items():
        for v, peso in vecinos:
            if peso < 0:
                raise ValueError(f"Dijkstra no admite pesos negativos: arista {u}-{v} ({peso}).")

    distancias = {nodo: float("inf") for nodo in grafo}
    predecesores = {nodo: None for nodo in grafo}
    visitados = set()
    distancias[origen] = 0

    cola = [(0, origen)]
    nodos_seleccionados = 0
    relajaciones_exitosas = 0

    while cola:
        costo_actual, actual = heapq.heappop(cola)
        if actual in visitados:
            continue

        visitados.add(actual)
        nodos_seleccionados += 1

        if actual == destino:
            break

        for vecino, peso in grafo[actual]:
            if vecino in visitados:
                continue
            nuevo_costo = costo_actual + peso
            if nuevo_costo < distancias[vecino]:
                distancias[vecino] = nuevo_costo
                predecesores[vecino] = actual
                relajaciones_exitosas += 1
                heapq.heappush(cola, (nuevo_costo, vecino))

    if distancias[destino] == float("inf"):
        return {
            "existe_ruta": False,
            "ruta": [],
            "costo_total": None,
            "distancias": distancias,
            "predecesores": predecesores,
            "nodos_seleccionados": nodos_seleccionados,
            "relajaciones_exitosas": relajaciones_exitosas,
        }

    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        actual = predecesores[actual]
    ruta.reverse()

    return {
        "existe_ruta": True,
        "ruta": ruta,
        "costo_total": distancias[destino],
        "distancias": distancias,
        "predecesores": predecesores,
        "nodos_seleccionados": nodos_seleccionados,
        "relajaciones_exitosas": relajaciones_exitosas,
    }


def dijkstra_lineal(grafo: dict, origen: str, destino: str) -> dict:
    """
    Descripción de la función: Implementación de Dijkstra desde cero usando
    selección lineal del mínimo (sin cola de prioridad) para comparar rendimiento.
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia {nodo: [(vecino, peso), ...]}.
        origen (str): Nodo inicial.
        destino (str): Nodo objetivo.
    Resultado esperado:
        dict con existe_ruta, ruta, costo_total, nodos_seleccionados y relajaciones_exitosas.
    """
    if origen not in grafo or destino not in grafo:
        raise ValueError("El nodo de origen o destino no existe en el grafo.")

    for u, vecinos in grafo.items():
        for v, peso in vecinos:
            if peso < 0:
                raise ValueError(f"Dijkstra no admite pesos negativos: arista {u}-{v} ({peso}).")

    distancias = {nodo: float("inf") for nodo in grafo}
    predecesores = {nodo: None for nodo in grafo}
    no_visitados = set(grafo.keys())
    distancias[origen] = 0

    nodos_seleccionados = 0
    relajaciones_exitosas = 0

    while no_visitados:
        actual = min(no_visitados, key=lambda n: distancias[n])
        if distancias[actual] == float("inf"):
            break

        no_visitados.remove(actual)
        nodos_seleccionados += 1

        if actual == destino:
            break

        for vecino, peso in grafo[actual]:
            if vecino in no_visitados:
                nuevo_costo = distancias[actual] + peso
                if nuevo_costo < distancias[vecino]:
                    distancias[vecino] = nuevo_costo
                    predecesores[vecino] = actual
                    relajaciones_exitosas += 1

    if distancias[destino] == float("inf"):
        return {
            "existe_ruta": False,
            "ruta": [],
            "costo_total": None,
            "nodos_seleccionados": nodos_seleccionados,
            "relajaciones_exitosas": relajaciones_exitosas,
        }

    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        actual = predecesores[actual]
    ruta.reverse()

    return {
        "existe_ruta": True,
        "ruta": ruta,
        "costo_total": distancias[destino],
        "nodos_seleccionados": nodos_seleccionados,
        "relajaciones_exitosas": relajaciones_exitosas,
    }


def bfs(grafo: dict, origen: str, destino: str) -> dict:
    """
    Descripción de la función: Realiza búsqueda en anchura (BFS) desde cero para
    encontrar el camino con menor número de aristas entre origen y destino.
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia {nodo: [(vecino, peso), ...]}.
        origen (str): Nodo inicial.
        destino (str): Nodo objetivo.
    Resultado esperado:
        dict con existe_ruta, ruta, costo_ponderado y orden_exploracion.
    """
    if origen not in grafo or destino not in grafo:
        raise ValueError("El nodo de origen o destino no existe en el grafo.")

    visitados = {origen}
    predecesores = {origen: None}
    cola = deque([origen])
    orden_exploracion = []

    while cola:
        actual = cola.popleft()
        orden_exploracion.append(actual)

        if actual == destino:
            break

        for vecino, _ in grafo[actual]:
            if vecino not in visitados:
                visitados.add(vecino)
                predecesores[vecino] = actual
                cola.append(vecino)

    if destino not in predecesores:
        return {
            "existe_ruta": False,
            "ruta": [],
            "costo_ponderado": None,
            "orden_exploracion": orden_exploracion,
        }

    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        actual = predecesores[actual]
    ruta.reverse()

    costo = calcular_costo_ruta(grafo, ruta)
    return {
        "existe_ruta": True,
        "ruta": ruta,
        "costo_ponderado": costo,
        "orden_exploracion": orden_exploracion,
    }


def dfs(grafo: dict, origen: str, destino: str) -> dict:
    """
    Descripción de la función: Realiza búsqueda en profundidad (DFS) desde cero
    entre origen y destino.
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia {nodo: [(vecino, peso), ...]}.
        origen (str): Nodo inicial.
        destino (str): Nodo objetivo.
    Resultado esperado:
        dict con existe_ruta, ruta, costo_ponderado y orden_exploracion.
    """
    if origen not in grafo or destino not in grafo:
        raise ValueError("El nodo de origen o destino no existe en el grafo.")

    visitados = set()
    predecesores = {origen: None}
    pila = [origen]
    orden_exploracion = []

    while pila:
        actual = pila.pop()
        if actual in visitados:
            continue
        visitados.add(actual)
        orden_exploracion.append(actual)

        if actual == destino:
            break

        for vecino, _ in reversed(grafo[actual]):
            if vecino not in visitados:
                if vecino not in predecesores:
                    predecesores[vecino] = actual
                pila.append(vecino)

    if destino not in visitados:
        return {
            "existe_ruta": False,
            "ruta": [],
            "costo_ponderado": None,
            "orden_exploracion": orden_exploracion,
        }

    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        actual = predecesores[actual]
    ruta.reverse()

    costo = calcular_costo_ruta(grafo, ruta)
    return {
        "existe_ruta": True,
        "ruta": ruta,
        "costo_ponderado": costo,
        "orden_exploracion": orden_exploracion,
    }


def calcular_costo_ruta(grafo: dict, ruta: list) -> int:
    """
    Descripción de la función: Suma los pesos de las aristas de una ruta dada.
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia del grafo.
        ruta (list): Lista ordenada de nodos que conforman la ruta.
    Resultado esperado:
        int con el costo acumulado de la ruta.
    """
    costo_total = 0
    for i in range(len(ruta) - 1):
        u, v = ruta[i], ruta[i + 1]
        for vecino, peso in grafo[u]:
            if vecino == v:
                costo_total += peso
                break
    return costo_total


if __name__ == "__main__":
    g = cargar_grafo_json("grafo_8_nodos.json")

    print("=== 1. Prueba P -> V ===")
    res_d = dijkstra(g, "P", "V")
    res_bfs = bfs(g, "P", "V")
    res_dfs = dfs(g, "P", "V")
    print(f"Dijkstra: {res_d['ruta']} | Costo: {res_d['costo_total']} | Seleccionados: {res_d['nodos_seleccionados']} | Relajaciones: {res_d['relajaciones_exitosas']}")
    print(f"BFS:      {res_bfs['ruta']} | Costo ponderado: {res_bfs['costo_ponderado']}")
    print(f"DFS:      {res_dfs['ruta']} | Costo ponderado: {res_dfs['costo_ponderado']}")

    print("\n=== 2. Prueba otro par: A -> E ===")
    res_ae = dijkstra(g, "A", "E")
    print(f"Dijkstra A -> E: {res_ae['ruta']} | Costo: {res_ae['costo_total']}")

    print("\n=== 3. Prueba destino inalcanzable ===")
    g_desconectado = {**g, "Z": []}
    res_inalcanzable = dijkstra(g_desconectado, "P", "Z")
    print(f"P -> Z existe_ruta: {res_inalcanzable['existe_ruta']}")

    print("\n=== 4. Prueba rechazo de peso negativo ===")
    g_neg = {"X": [("Y", -10)], "Y": [("X", -10)]}
    try:
        dijkstra(g_neg, "X", "Y")
    except ValueError as e:
        print(f"Validación correcta: {e}")