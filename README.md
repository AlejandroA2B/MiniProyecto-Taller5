# Taller 5 / Laboratorio 5 — Optimización de Rutas mediante Algoritmos de Grafos e Inteligencia Artificial Local

**Universidad del Valle — Sede Tuluá**  
**Facultad de Ingeniería — Escuela de Ingeniería de Sistemas y Computación**  
**Asignatura:** Matemáticas Discretas II  
**Docente:** Luis Germán Toro Pareja  
**Número de grupo:** `[Número de grupo]`  
**Fecha de entrega:** 15 de diciembre de 2026 (10:00 a. m.)  
**Fecha de sustentación:** 16 de diciembre de 2026 (10:00 a. m. – 12:00 p. m.)

---

## Integrantes del grupo (máx. 3)

* **Integrante 1:** Alejandro Galeano Castro — Código: `2477228-3743`
---

## Descripción del proyecto

Este proyecto estudia la optimización de rutas de costo mínimo entre el **Campus Príncipe (`P`)** y el **Campus Villa Campestre (`V`)** de la Universidad del Valle (sede Tuluá), modelado como un grafo no dirigido, conexo y ponderado con pesos positivos $G = (V, E)$, donde los pesos representan distancias/costos simulados en metros y $A\text{--}F$ son puntos intermedios.

El trabajo integra:
1. **Modelamiento y solución manual de Dijkstra** (`P -> V` con costo mínimo de `1310` por la ruta `P -> B -> D -> F -> V`), además del análisis conceptual comparativo frente a **BFS, DFS, Kruskal, Prim, Fleury y Flujo Máximo**.
2. **Implementación desde cero en Python** de Dijkstra (con cola de prioridad `heapq` y con selección lineal), BFS y DFS sobre listas de adyacencia, incluyendo pruebas de conectividad, destinos inalcanzables y rechazo de pesos negativos.
3. **Experimentación y escalabilidad** sobre grafos conexos de **8, 50, 100 y 500 vértices**, midiendo tiempos con `time.perf_counter_ns()`, guardando resultados en CSV y generando gráficas con `matplotlib`.
4. **Agente de inteligencia artificial local** conectado a **Ollama** (`qwen2.5:0.5b-instruct` en `http://localhost:11434`) para interpretar origen y destino en lenguaje natural, invocar la implementación de Python, explicar los resultados sin alterar el cálculo matemático y analizar código fuente.

> **Nota importante:** Todos los algoritmos de grafos están implementados desde cero sin librerías que resuelvan directamente la ruta óptima. La IA local explica y analiza, pero **no sustituye ni modifica el cálculo matemático de Python**.

---

## Estructura del repositorio

* `grafos.py` — Construcción del grafo base de 8 nodos y generación reproducible de grafos conexos con pesos positivos de 50, 100 y 500 nodos en formato JSON.
* `algoritmos.py` — Implementación propia de `dijkstra` (`heapq`), `dijkstra_lineal`, `bfs` y `dfs`, junto con pruebas mínimas.
* `experimentos.py` — Protocolo de medición de tiempos (`time.perf_counter_ns()`), calentamiento, repeticiones, estadísticas (mediana y promedio), exportación a CSV y generación de gráficas.
* `agente_local.py` — Cliente HTTP hacia Ollama (`qwen2.5:0.5b-instruct`) para extracción de nodos, explicación basada en la salida de Python y análisis de código.
* `prueba_consistencia.py` — Evaluación de al menos 10 consultas (incluyendo variaciones de pares de nodos y cambios controlados de peso en aristas) y cálculo de precisión.
* `grafo_8_nodos.json`, `grafo_50_nodos.json`, `grafo_100_nodos.json`, `grafo_500_nodos.json` — Grafos utilizados en las pruebas y experimentos.
* `resultados_tiempos.csv` — Mediciones y estadísticas de rendimiento por algoritmo y tamaño de grafo.
* `consistencia_agente.csv` — Registro comparativo entre Python y el agente local.
* `comparativa_tiempos.png` y `dijkstra_comparativa.png` — Gráficas comparativas de tiempos de ejecución.
* `informe_final_taller5.pdf` — Informe final del laboratorio.

---

## Requisitos e instalación

### 1. Python y `matplotlib`
Asegúrate de tener **Python 3** instalado. Si trabajas con un entorno virtual (`.venv`), actívalo primero y luego instala `matplotlib`:

```powershell
# En Windows (PowerShell) dentro de la carpeta del proyecto:
.\.venv\Scripts\Activate.ps1
pip install matplotlib
