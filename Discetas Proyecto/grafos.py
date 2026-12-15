# Integrante 1: Alejandro Galeano Castro - 2477228
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import json
import random


def obtener_grafo_base() -> dict:
    """
    Descripción de la función: Construye y retorna el grafo académico no dirigido
    y ponderado de 8 nodos entre Príncipe (P) y Villa Campestre (V).
    Parámetros de entrada:
        Ninguno.
    Resultado esperado:
        dict con la lista de adyacencia {nodo: [(vecino, peso), ...]}.
    """
    aristas = [
        ("P", "A", 350),
        ("P", "B", 520),
        ("A", "C", 400),
        ("A", "D", 600),
        ("B", "D", 220),
        ("B", "E", 500),
        ("C", "D", 250),
        ("C", "F", 450),
        ("D", "F", 180),
        ("D", "E", 300),
        ("E", "F", 250),
        ("E", "V", 350),
        ("F", "V", 390),
    ]

    nodos = ["P", "A", "B", "C", "D", "E", "F", "V"]
    grafo = {n: [] for n in nodos}

    for u, v, peso in aristas:
        grafo[u].append((v, peso))
        grafo[v].append((u, peso))

    return grafo


def generar_grafo_conexo(num_nodos: int, peso_min: int = 50, peso_max: int = 1000, extra_aristas: int = 2, semilla: int = 42) -> dict:
    """
    Descripción de la función: Genera un grafo no dirigido, conexo y con pesos
    positivos del tamaño indicado mediante un árbol generador inicial y conexiones extra.
    Parámetros de entrada:
        num_nodos (int): Cantidad de vértices del grafo (>= 2).
        peso_min (int): Peso mínimo positivo de cada arista.
        peso_max (int): Peso máximo de cada arista.
        extra_aristas (int): Aristas adicionales por nodo para aumentar densidad.
        semilla (int): Semilla aleatoria para reproducibilidad.
    Resultado esperado:
        dict con la lista de adyacencia del grafo generado.
    """
    if num_nodos < 2:
        raise ValueError("El grafo debe tener al menos 2 nodos.")
    if peso_min <= 0 or peso_max < peso_min:
        raise ValueError("Los pesos deben ser positivos y peso_max >= peso_min.")

    rng = random.Random(semilla + num_nodos)
    nodos = [f"N{i}" for i in range(num_nodos)]
    grafo = {n: [] for n in nodos}
    aristas_existentes = set()

    def agregar_arista(u: str, v: str, peso: int) -> None:
        if u == v:
            return
        par = tuple(sorted((u, v)))
        if par not in aristas_existentes:
            aristas_existentes.add(par)
            grafo[u].append((v, peso))
            grafo[v].append((u, peso))

    # Conectar secuencialmente para garantizar conectividad
    for i in range(1, num_nodos):
        u = nodos[i - 1]
        v = nodos[i]
        agregar_arista(u, v, rng.randint(peso_min, peso_max))

    # Agregar aristas extra controladas
    for i in range(num_nodos):
        for _ in range(extra_aristas):
            j = rng.randrange(0, num_nodos)
            if i != j:
                agregar_arista(nodos[i], nodos[j], rng.randint(peso_min, peso_max))

    return grafo


def guardar_grafo_json(grafo: dict, ruta_archivo: str) -> None:
    """
    Descripción de la función: Guarda un grafo en formato JSON en disco.
    Parámetros de entrada:
        grafo (dict): Grafo representado como lista de adyacencia.
        ruta_archivo (str): Ruta de salida del archivo JSON.
    Resultado esperado:
        None (escribe el archivo en disco).
    """
    with open(ruta_archivo, "w", encoding="utf-8") as f:
        json.dump(grafo, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    base = obtener_grafo_base()
    guardar_grafo_json(base, "grafo_8_nodos.json")
    for tam in (50, 100, 500):
        g = generar_grafo_conexo(tam)
        guardar_grafo_json(g, f"grafo_{tam}_nodos.json")
    print("Grafos generados y guardados correctamente.")