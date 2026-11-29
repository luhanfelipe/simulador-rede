"""Dijkstra: caminho de MENOR LATÊNCIA total."""

import heapq

from algorithms import reconstruir_caminho, validar_extremos


def menor_latencia(grafo, origem, destino):
    """Retorna {'caminho', 'latencia_total', 'saltos'} ou None se não há rota.

    Complexidade: O((V + E) log V) com fila de prioridade (heap binário).
    Pesos precisam ser positivos (a classe Aresta garante isso).
    """
    origem, destino = validar_extremos(grafo, origem, destino)

    dist = {origem: 0.0}
    anterior = {}
    visitados = set()
    heap = [(0.0, origem)]   # (distância acumulada, nó)

    while heap:
        d, u = heapq.heappop(heap)
        if u in visitados:       # entrada velha do heap, ignora
            continue
        visitados.add(u)
        if u == destino:         # já achamos o caminho mínimo até o destino
            break
        for aresta in grafo.vizinhos(u):
            v = aresta.destino
            nova = d + aresta.latencia
            if nova < dist.get(v, float("inf")):
                dist[v] = nova
                anterior[v] = u
                heapq.heappush(heap, (nova, v))

    if destino not in dist:
        return None

    caminho = reconstruir_caminho(anterior, origem, destino)
    return {
        "caminho": caminho,
        "latencia_total": dist[destino],
        "saltos": len(caminho) - 1,
    }
