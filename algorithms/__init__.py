"""Algoritmos de grafos usados pelo simulador (todos feitos à mão)."""


def validar_extremos(grafo, origem, destino):
    """Garante que origem e destino existem e estão no ar. Devolve os ids."""
    o = grafo.obter_no(origem)
    d = grafo.obter_no(destino)
    if not o.ativo:
        raise ValueError(f"A origem '{o.nome}' está fora do ar.")
    if not d.ativo:
        raise ValueError(f"O destino '{d.nome}' está fora do ar.")
    return o.id, d.id


def reconstruir_caminho(anterior, origem, destino):
    """Volta do destino até a origem seguindo o mapa de 'anteriores'."""
    caminho = [destino]
    while caminho[-1] != origem:
        caminho.append(anterior[caminho[-1]])
    caminho.reverse()
    return caminho
