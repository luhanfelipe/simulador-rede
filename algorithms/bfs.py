"""BFS: caminho com MENOR NÚMERO DE SALTOS."""

from collections import deque

from algorithms import reconstruir_caminho, validar_extremos


def menos_saltos(grafo, origem, destino):
    """Retorna {'caminho', 'latencia_total', 'saltos'} ou None se não há rota.

    A BFS visita o grafo "em camadas", então a primeira vez que alcança o
    destino é pelo caminho com menos arestas. Complexidade: O(V + E).
    A latência total é apenas informativa (soma das arestas do caminho).
    """
    origem, destino = validar_extremos(grafo, origem, destino)

    anterior = {}
    visitados = {origem}
    fila = deque([origem])

    while fila:
        u = fila.popleft()
        if u == destino:
            break
        for aresta in grafo.vizinhos(u):
            v = aresta.destino
            if v not in visitados:
                visitados.add(v)
                anterior[v] = u
                fila.append(v)

    if destino not in visitados:
        return None

    caminho = reconstruir_caminho(anterior, origem, destino)
    latencia = sum(
        grafo.obter_aresta(caminho[i], caminho[i + 1]).latencia
        for i in range(len(caminho) - 1)
    )
    return {
        "caminho": caminho,
        "latencia_total": latencia,
        "saltos": len(caminho) - 1,
    }
