# Integrante 1: Alejandro Galeano Castro - 2477228
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5

import json
import re
import urllib.error
import urllib.request

from algoritmos import cargar_grafo_json, dijkstra


def consultar_ollama(
    prompt: str,
    modelo: str = "qwen2.5:0.5b-instruct",
    url: str = "http://localhost:11434/api/generate",
    timeout: int = 180,
) -> str:
    """
    Descripción de la función: Envía un prompt al servicio local de Ollama y retorna
    la respuesta textual generada por el modelo.
    Parámetros de entrada:
        prompt (str): Instrucción o consulta enviada al modelo local.
        modelo (str): Nombre del modelo instalado en Ollama.
        url (str): Endpoint HTTP local de generación de Ollama.
        timeout (int): Tiempo máximo de espera en segundos por petición.
    Resultado esperado:
        str con el texto generado por el modelo local.
    """
    payload = {
        "model": modelo,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 220,
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            cuerpo = json.loads(resp.read().decode("utf-8"))
            return cuerpo.get("response", "").strip()
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        return f"[Error de conexión con Ollama en {url}]: {e}"


def _respaldo_nodos(consulta: str, nodos_validos: list[str]) -> tuple[str | None, str | None]:
    """
    Descripción de la función: Extrae origen y destino de forma determinística
    a partir de conectores ('de X a Y', 'desde X hasta Y', 'entre X y Y') o nodos válidos.
    Parámetros de entrada:
        consulta (str): Consulta en lenguaje natural.
        nodos_validos (list[str]): Lista de nodos válidos del grafo.
    Resultado esperado:
        tuple (origen, destino) o (None, None).
    """
    mapa = {n.upper(): n for n in nodos_validos}

    # Evitar que "y" en "de X a Y" o "entre X y Y" se confunda si no es un nodo
    patron = re.search(
        r"\b(?:de|desde|entre)\s+([A-Za-z0-9]+)\s+(?:a|hasta|y)\s+([A-Za-z0-9]+)\b",
        consulta,
        re.IGNORECASE,
    )
    if patron:
        n1, n2 = patron.group(1).upper(), patron.group(2).upper()
        if n1 in mapa and n2 in mapa:
            return mapa[n1], mapa[n2]

    # Buscar tokens aislados que coincidan con algún nodo válido (ignorando la conjunción 'y')
    encontrados = []
    for token in re.findall(r"\b[A-Za-z0-9]+\b", consulta):
        up = token.upper()
        if up == "Y":
            continue
        if up in mapa and mapa[up] not in encontrados:
            encontrados.append(mapa[up])

    if len(encontrados) >= 2:
        return encontrados[0], encontrados[1]
    return None, None


def extraer_origen_destino(
    consulta: str,
    nodos_validos: list[str],
    modelo: str = "qwen2.5:0.5b-instruct",
) -> tuple[str | None, str | None]:
    """
    Descripción de la función: Interpreta una consulta en lenguaje natural para extraer
    los nodos de origen y destino pertenecientes al grafo.
    Parámetros de entrada:
        consulta (str): Texto ingresado por el usuario.
        nodos_validos (list[str]): Lista de nodos existentes en el grafo.
        modelo (str): Modelo local en Ollama.
    Resultado esperado:
        tuple (origen, destino) con identificadores válidos del grafo o (None, None).
    """
    orig_det, dest_det = _respaldo_nodos(consulta, nodos_validos)
    if orig_det and dest_det:
        return orig_det, dest_det

    nodos_str = ", ".join(nodos_validos)
    prompt = (
        f"Nodos permitidos: [{nodos_str}].\n"
        f"Frase: \"{consulta}\"\n"
        "Identifica el nodo inicial y el nodo final y responde solo en JSON: "
        '{"origen": "<nodo_inicial>", "destino": "<nodo_final>"}'
    )
    respuesta = consultar_ollama(prompt, modelo=modelo, timeout=120)

    match = re.search(r"\{.*?\}", respuesta, re.DOTALL)
    if match:
        try:
            datos = json.loads(match.group(0))
            orig = datos.get("origen")
            dest = datos.get("destino")
            if orig in nodos_validos and dest in nodos_validos:
                return orig, dest
        except json.JSONDecodeError:
            pass

    return None, None


def explicar_resultado_dijkstra(
    consulta: str,
    resultado_python: dict,
    origen: str,
    destino: str,
    modelo: str = "qwen2.5:0.5b-instruct",
) -> str:
    """
    Descripción de la función: Solicita al agente local explicar los resultados calculados
    por Python sin modificar la ruta ni el costo óptimo.
    Parámetros de entrada:
        consulta (str): Pregunta original del usuario.
        resultado_python (dict): Salida estructurada de la función dijkstra().
        origen (str): Nodo inicial.
        destino (str): Nodo objetivo.
        modelo (str): Modelo local en Ollama.
    Resultado esperado:
        str con la explicación en lenguaje natural basada exclusivamente en resultado_python.
    """
    resumen = {
        "existe_ruta": resultado_python.get("existe_ruta"),
        "ruta": resultado_python.get("ruta"),
        "costo_total": resultado_python.get("costo_total"),
        "nodos_seleccionados": resultado_python.get("nodos_seleccionados"),
        "relajaciones_exitosas": resultado_python.get("relajaciones_exitosas"),
    }
    datos_json = json.dumps(resumen, ensure_ascii=False)
    prompt = (
        "Explica en español breve usando EXCLUSIVAMENTE estos datos de Python "
        "(no cambies ruta ni costo):\n"
        f"{datos_json}\n"
        f"Pregunta: {consulta} (origen={origen}, destino={destino}).\n"
        "Incluye la ruta exacta, el costo total, nodos seleccionados y relajaciones."
    )
    return consultar_ollama(prompt, modelo=modelo, timeout=180)


def analizar_codigo_fuente(ruta_archivo: str, modelo: str = "qwen2.5:0.5b-instruct") -> str:
    """
    Descripción de la función: Envía un archivo de código Python al agente local para
    evaluar su estructura, lógica, condiciones de borde y posibles errores.
    Parámetros de entrada:
        ruta_archivo (str): Ruta del archivo .py a analizar.
        modelo (str): Modelo local en Ollama.
    Resultado esperado:
        str con observaciones técnicas sobre el código analizado.
    """
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        codigo = f.read()

    fragmento = codigo[:2500]
    prompt = (
        "Revisa brevemente este código Python de Dijkstra y señala estructura, lógica, "
        f"validación de pesos/nodos y mejoras:\n```python\n{fragmento}\n```"
    )
    return consultar_ollama(prompt, modelo=modelo, timeout=180)


if __name__ == "__main__":
    grafo = cargar_grafo_json("grafo_8_nodos.json")
    nodos = list(grafo.keys())

    consulta_prueba = "¿Cuál es la ruta de menor costo entre P y V?"
    origen, destino = extraer_origen_destino(consulta_prueba, nodos)
    print(f"Nodos detectados -> origen: {origen}, destino: {destino}")

    if origen and destino:
        res = dijkstra(grafo, origen, destino)
        print("Salida estructurada Python -> ruta:", res["ruta"], "| costo:", res["costo_total"])
        explicacion = explicar_resultado_dijkstra(consulta_prueba, res, origen, destino)
        print("\n--- Explicación del agente ---")
        print(explicacion)

    print("\n--- Análisis de código (algoritmos.py) ---")
    print(analizar_codigo_fuente("algoritmos.py"))