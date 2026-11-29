# Simulador de Infraestrutura de Rede

Trabalho de Algoritmos e Estruturas de Dados (grafos). A rede é um **grafo
direcionado e ponderado**: nós são dispositivos (Roteador, PC, Servidor) e
arestas são cabos com latência em ms.

- Backend: Python 3.10+ com Flask. A lógica usa só a biblioteca padrão
  (`heapq`, `collections`, `json`), sem `networkx`.
- Frontend: HTML, CSS e JavaScript puro. O grafo é desenhado à mão em `<canvas>`.
- Estado em memória no servidor (sem banco de dados). Exportar/importar em JSON.

## Como rodar

```bash
# 1. (opcional) ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. dependências
pip install -r requirements.txt

# 3. iniciar o servidor
python app.py
```

Abra http://127.0.0.1:5000 no navegador. A rede de exemplo já vem carregada.

> Com `debug=True` o Flask reinicia ao salvar um arquivo, e a rede volta ao
> exemplo. Use "Exportar JSON" antes de editar o código se quiser guardar o mapa.

## Estrutura

```
simulador-rede/
├── app.py                  # rotas Flask e API JSON
├── requirements.txt
├── models/
│   ├── no.py               # classe No (dispositivo)
│   ├── aresta.py           # classe Aresta (cabo direcionado + latência)
│   └── grafo.py            # classe Grafo (lista de adjacências)
├── algorithms/
│   ├── dijkstra.py         # menor latência
│   ├── bfs.py              # menos saltos
│   └── componentes.py      # componentes conectados / isolamento
├── templates/index.html
└── static/
    ├── css/style.css
    └── js/script.js
```

## Como usar

1. **Novo dispositivo**: nome, tipo e "Adicionar dispositivo".
2. **Conexão**: escolha "De", "Para" e a latência. Com "Mão dupla" marcado são
   criadas duas arestas (uma em cada sentido); desmarcado, o cabo é de mão única.
3. **Calcular rota**: escolha origem, destino e critério (Dijkstra ou BFS). O
   caminho fica em verde, com latência total e número de saltos.
4. **Simular falha**: o dispositivo fica vermelho, as buscas passam a ignorá-lo
   e o sistema avisa se a rede ficou dividida em sub-redes.
5. **Arrastar**: clique e arraste qualquer nó no canvas; a posição é salva no servidor.

## API

| Método | Rota | Função |
|---|---|---|
| GET | `/api/grafo` | estado atual (nós e arestas) |
| POST | `/api/nos` | adiciona nó `{nome, tipo, x, y}` |
| DELETE | `/api/nos/<id>` | remove nó e suas arestas |
| PATCH | `/api/nos/<id>/posicao` | atualiza posição `{x, y}` |
| POST | `/api/arestas` | cria/atualiza aresta `{origem, destino, latencia, bidirecional}` |
| DELETE | `/api/arestas` | remove aresta `{origem, destino, bidirecional}` |
| POST | `/api/rota` | `{origem, destino, metodo: "latencia"\|"saltos"}` |
| POST | `/api/nos/<id>/falha` | derruba nó e devolve análise de conectividade |
| POST | `/api/nos/<id>/recuperar` | recupera nó |
| GET | `/api/conectividade` | componentes conectados atuais |
| GET / POST | `/api/exportar`, `/api/importar` | JSON da rede |
| POST | `/api/exemplo`, `/api/limpar` | carrega exemplo / esvazia |

## Notas para a apresentação

- **Tipo de grafo**: direcionado, ponderado (latência) e simples (no máximo uma
  aresta por par origem → destino, sem laços).
- **Representação**: lista de adjacências em dicionário, `_adj[origem][destino]`.
- **Dijkstra**: fila de prioridade (`heapq`), O((V + E) log V). Exige pesos positivos.
- **BFS**: fila (`deque`), O(V + E), minimiza o número de arestas.
- **Componentes conectados**: DFS iterativa, O(V + E), sobre os nós ativos e
  ignorando o sentido das arestas (conectividade fraca). Mais de um componente
  significa rede dividida.
- **Falha**: `No.derrubar()` só marca o nó como inativo. `Grafo.vizinhos()` filtra
  nós inativos, então todos os algoritmos respeitam a falha sem código extra.
- **OO**: `No` e `Aresta` validam seus próprios dados (propriedades/setters);
  `Grafo` cuida da estrutura; `algorithms/` cuida das buscas; `app.py` só
  traduz HTTP para chamadas ao grafo.
