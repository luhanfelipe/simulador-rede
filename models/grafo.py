"""Grafo direcionado e ponderado, implementado com lista de adjacências."""

from models.no import No
from models.aresta import Aresta


class Grafo:
    """Estrutura de dados central da aplicação.

    Representação: dicionário de adjacências
        _adj[origem][destino] -> Aresta
    Isso evita arestas duplicadas (no máximo uma por par origem->destino) e
    dá acesso O(1) a uma aresta específica.

    A classe só cuida da ESTRUTURA (inserir/remover/consultar). Os algoritmos
    (Dijkstra, BFS, componentes) ficam no pacote `algorithms`.
    """

    def __init__(self):
        self._nos = {}            # id -> No
        self._adj = {}            # id -> {id_destino: Aresta}
        self._proximo_id = 1

    # ------------------------------------------------------------------ #
    # Nós
    # ------------------------------------------------------------------ #
    def adicionar_no(self, nome, tipo, x=0.0, y=0.0):
        no = No(self._proximo_id, nome, tipo, x, y)
        self._proximo_id += 1
        self._nos[no.id] = no
        self._adj[no.id] = {}
        return no

    def obter_no(self, id_no):
        try:
            return self._nos[int(id_no)]
        except (KeyError, ValueError, TypeError):
            raise ValueError(f"O dispositivo {id_no} não existe.") from None

    def remover_no(self, id_no):
        id_no = self.obter_no(id_no).id
        del self._nos[id_no]
        del self._adj[id_no]                  # arestas que saem do nó
        for destinos in self._adj.values():   # arestas que chegam no nó
            destinos.pop(id_no, None)

    def derrubar_no(self, id_no):
        self.obter_no(id_no).derrubar()

    def recuperar_no(self, id_no):
        self.obter_no(id_no).recuperar()

    def mover_no(self, id_no, x, y):
        self.obter_no(id_no).mover(x, y)

    @property
    def nos(self):
        return list(self._nos.values())

    # ------------------------------------------------------------------ #
    # Arestas
    # ------------------------------------------------------------------ #
    def adicionar_aresta(self, origem, destino, latencia, bidirecional=False):
        """Cria (ou atualiza a latência de) a conexão origem -> destino."""
        o = self.obter_no(origem).id
        d = self.obter_no(destino).id
        self._adj[o][d] = Aresta(o, d, latencia)
        if bidirecional:
            self._adj[d][o] = Aresta(d, o, latencia)

    def remover_aresta(self, origem, destino, bidirecional=False):
        o = self.obter_no(origem).id
        d = self.obter_no(destino).id
        existia = False
        if d in self._adj[o]:
            del self._adj[o][d]
            existia = True
        if bidirecional and o in self._adj[d]:
            del self._adj[d][o]
            existia = True
        if not existia:
            raise ValueError("Essa conexão não existe.")

    def obter_aresta(self, origem, destino):
        return self._adj.get(origem, {}).get(destino)

    def vizinhos(self, id_no, somente_ativos=True):
        """Arestas que SAEM de `id_no`.

        Com somente_ativos=True, ignora nós derrubados (e não sai de um nó
        que está fora do ar) -- é assim que a falha afeta as buscas.
        """
        if somente_ativos and not self._nos[id_no].ativo:
            return
        for aresta in self._adj[id_no].values():
            if not somente_ativos or self._nos[aresta.destino].ativo:
                yield aresta

    @property
    def arestas(self):
        return [a for destinos in self._adj.values() for a in destinos.values()]

    # ------------------------------------------------------------------ #
    # Estado geral / serialização
    # ------------------------------------------------------------------ #
    def limpar(self):
        self._nos = {}
        self._adj = {}
        self._proximo_id = 1

    def to_dict(self):
        return {
            "nos": [n.to_dict() for n in self._nos.values()],
            "arestas": [a.to_dict() for a in self.arestas],
        }

    def carregar_dict(self, dados):
        """Substitui o grafo atual por um vindo de JSON (valida antes de trocar)."""
        novo = Grafo()
        for item in dados["nos"]:
            no = No(item["id"], item["nome"], item["tipo"],
                    item.get("x", 0), item.get("y", 0), item.get("ativo", True))
            if no.id in novo._nos:
                raise ValueError(f"Id de dispositivo repetido: {no.id}.")
            novo._nos[no.id] = no
            novo._adj[no.id] = {}
        for item in dados["arestas"]:
            novo.adicionar_aresta(item["origem"], item["destino"], item["latencia"])
        novo._proximo_id = max(list(novo._nos) + [0]) + 1
        self._nos, self._adj = novo._nos, novo._adj
        self._proximo_id = novo._proximo_id
