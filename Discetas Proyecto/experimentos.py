# Integrante 1: Alejandro Galeano Castro - 2477228
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import csv
import os
import platform
import statistics
import sys
import time
import matplotlib.pyplot as plt

from algoritmos import bfs, cargar_grafo_json, dfs, dijkstra, dijkstra_lineal


def contar_aristas_no_dirigidas(grafo: dict) -> int:
    """
    Descripción de la función: Calcula la cantidad de aristas únicas en un grafo
    no dirigido representado como lista de adyacencia.
    Parámetros de entrada:
        grafo (dict): Lista de adyacencia {nodo: [(vecino, peso), ...]}.
    Resultado esperado:
        int con el número de aristas no dirigidas.
    """
    total = sum(len(vecinos) for vecinos in grafo.values())
    return total // 2


def medir_algoritmo(fn, grafo: dict, origen: str, destino: str, repeticiones: int = 15) -> dict:
    """
    Descripción de la función: Ejecuta un calentamiento inicial y mide el tiempo
    de ejecución de una función de grafo en nanosegundos usando time.perf_counter_ns().
    Parámetros de entrada:
        fn (callable): Función del algoritmo a evaluar.
        grafo (dict): Grafo cargado en memoria.
        origen (str): Nodo inicial.
        destino (str): Nodo destino.
        repeticiones (int): Número de mediciones válidas a registrar (>= 10).
    Resultado esperado:
        dict con muestras_ns, promedio_ns, mediana_ns, min_ns y max_ns.
    """
    # Ejecución de calentamiento fuera del cronómetro
    fn(grafo, origen, destino)

    muestras_ns = []
    for _ in range(repeticiones):
        inicio = time.perf_counter_ns()
        fn(grafo, origen, destino)
        fin = time.perf_counter_ns()
        muestras_ns.append(fin - inicio)

    return {
        "muestras_ns": muestras_ns,
        "promedio_ns": statistics.mean(muestras_ns),
        "mediana_ns": statistics.median(muestras_ns),
        "min_ns": min(muestras_ns),
        "max_ns": max(muestras_ns),
    }


def ejecutar_experimentos(repeticiones: int = 15, archivo_csv: str = "resultados_tiempos.csv") -> list:
    """
    Descripción de la función: Evalúa los algoritmos sobre grafos de 8, 50, 100 y 500
    vértices y guarda los resultados estadísticos en un archivo CSV.
    Parámetros de entrada:
        repeticiones (int): Cantidad de repeticiones por configuración.
        archivo_csv (str): Nombre del archivo CSV de salida.
    Resultado esperado:
        list de diccionarios con los resúmenes de rendimiento.
    """
    escenarios = [
        ("grafo_8_nodos.json", "P", "V"),
        ("grafo_50_nodos.json", "N0", "N49"),
        ("grafo_100_nodos.json", "N0", "N99"),
        ("grafo_500_nodos.json", "N0", "N499"),
    ]

    algoritmos_a_medir = [
        ("dijkstra_heapq", dijkstra),
        ("dijkstra_lineal", dijkstra_lineal),
        ("bfs", bfs),
        ("dfs", dfs),
    ]

    info_entorno = {
        "so": f"{platform.system()} {platform.release()}",
        "procesador": platform.processor() or platform.machine(),
        "python": sys.version.split()[0],
    }

    filas = []

    for ruta_json, origen, destino in escenarios:
        if not os.path.exists(ruta_json):
            raise FileNotFoundError(f"No se encontró {ruta_json}. Ejecuta primero grafos.py.")

        grafo = cargar_grafo_json(ruta_json)
        n = len(grafo)
        m = contar_aristas_no_dirigidas(grafo)
        max_aristas = n * (n - 1) / 2
        densidad = m / max_aristas if max_aristas > 0 else 0.0

        for nombre_alg, fn in algoritmos_a_medir:
            stats = medir_algoritmo(fn, grafo, origen, destino, repeticiones=repeticiones)
            filas.append({
                "archivo_grafo": ruta_json,
                "vertices": n,
                "aristas": m,
                "densidad": round(densidad, 6),
                "algoritmo": nombre_alg,
                "origen": origen,
                "destino": destino,
                "repeticiones": repeticiones,
                "mediana_ns": round(stats["mediana_ns"], 2),
                "promedio_ns": round(stats["promedio_ns"], 2),
                "min_ns": stats["min_ns"],
                "max_ns": stats["max_ns"],
                "estructura": "lista_adyacencia",
                "so": info_entorno["so"],
                "procesador": info_entorno["procesador"],
                "python": info_entorno["python"],
            })

    campos = list(filas[0].keys())
    with open(archivo_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(filas)

    print(f"CSV generado en: {archivo_csv}")
    return filas


def generar_graficas(filas: list) -> None:
    """
    Descripción de la función: Genera gráficas comparativas de mediana de tiempo de
    ejecución según el tamaño del grafo (en milisegundos).
    Parámetros de entrada:
        filas (list): Registros de resultados obtenidos en ejecutar_experimentos.
    Resultado esperado:
        None (guarda comparativa_tiempos.png y dijkstra_comparativa.png).
    """
    algoritmos_unicos = ["dijkstra_heapq", "dijkstra_lineal", "bfs", "dfs"]
    vertices_ordenados = sorted(list({fila["vertices"] for fila in filas}))

    plt.figure(figsize=(9, 5))
    for alg in algoritmos_unicos:
        y_ms = []
        for v in vertices_ordenados:
            dato = next(x for x in filas if x["vertices"] == v and x["algoritmo"] == alg)
            y_ms.append(dato["mediana_ns"] / 1_000_000.0)
        plt.plot(vertices_ordenados, y_ms, marker="o", label=alg)

    plt.title("Mediana de tiempo de ejecución vs. número de vértices")
    plt.xlabel("Número de vértices (|V|)")
    plt.ylabel("Tiempo mediano (ms)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("comparativa_tiempos.png", dpi=150)
    plt.close()

    plt.figure(figsize=(8, 4.5))
    for alg in ("dijkstra_heapq", "dijkstra_lineal"):
        y_ms = []
        for v in vertices_ordenados:
            dato = next(x for x in filas if x["vertices"] == v and x["algoritmo"] == alg)
            y_ms.append(dato["mediana_ns"] / 1_000_000.0)
        plt.plot(vertices_ordenados, y_ms, marker="s", label=alg)

    plt.title("Dijkstra con heapq vs. selección lineal")
    plt.xlabel("Número de vértices (|V|)")
    plt.ylabel("Tiempo mediano (ms)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig("dijkstra_comparativa.png", dpi=150)
    plt.close()

    print("Gráficas guardadas: comparativa_tiempos.png y dijkstra_comparativa.png")


if __name__ == "__main__":
    resultados = ejecutar_experimentos(repeticiones=15, archivo_csv="resultados_tiempos.csv")
    generar_graficas(resultados)