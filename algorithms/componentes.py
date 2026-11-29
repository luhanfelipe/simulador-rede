"""Componentes conectados: detecta se a rede ficou dividida/isolada."""


def componentes_conectados(grafo):
    """Lista de componentes (cada um é uma lista de ids) entre nós ATIVOS.

    Para isolamento usamos a conectividade FRACA: ignoramos o sentido dos
    cabos. Complexidade: O(V + E), com DFS iterativa (pilha).
    """
    ativos = [n.id for n in grafo.nos if n.ativo]
    vizinhos = {i: set() for i in ativos}
    for a in grafo.arestas:
        if a.origem in vizinhos and a.destino in vizinhos:
            vizinhos[a.origem].add(a.destino)
            vizinhos[a.destino].add(a.origem)

    visitados = set()
    componentes = []
    for inicio in ativos:
        if inicio in visitados:
            continue
        componente = []
        pilha = [inicio]
        visitados.add(inicio)
        while pilha:
            u = pilha.pop()
            componente.append(u)
            for v in vizinhos[u]:
                if v not in visitados:
                    visitados.add(v)
                    pilha.append(v)
        componentes.append(sorted(componente))
    return componentes


def analisar_conectividade(grafo):
    """Resumo pronto para a API: a rede está isolada (dividida)?"""
    componentes = componentes_conectados(grafo)
    derrubados = [n.id for n in grafo.nos if not n.ativo]

    if not componentes:
        return {
            "componentes": [], "total_componentes": 0, "isolada": False,
            "nos_derrubados": derrubados, "nos_isolados": [],
            "mensagem": "Nenhum dispositivo ativo na rede.",
        }

    maior = max(componentes, key=len)
    isolados = [i for c in componentes if c is not maior for i in c]
    isolada = len(componentes) > 1

    if isolada:
        nomes = ", ".join(grafo.obter_no(i).nome for i in isolados)
        mensagem = (f"ATENÇÃO: a rede ficou dividida em {len(componentes)} "
                    f"sub-redes. Dispositivos fora da maior sub-rede: {nomes}.")
    else:
        mensagem = "A rede continua totalmente conectada (1 sub-rede)."

    return {
        "componentes": componentes,
        "total_componentes": len(componentes),
        "isolada": isolada,
        "nos_derrubados": derrubados,
        "nos_isolados": isolados,
        "mensagem": mensagem,
    }
