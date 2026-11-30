# Simulador de Infraestrutura de Rede

Trabalho de Algoritmos e Estruturas de Dados (grafos). A rede é um **grafo
direcionado e ponderado**: nós são dispositivos (Roteador, PC, Servidor) e
arestas são cabos com latência em ms.

- Backend: Python 3.10+ com Flask. A lógica usa só a biblioteca padrão
  (`heapq`, `collections`, `json`), sem `networkx`.
- Frontend: HTML, CSS e JavaScript puro. O grafo é desenhado à mão em `<canvas>`.
- Estado em memória no servidor (sem banco de dados). Exportar/importar em JSON.

# 🌐 Simulador de Infraestrutura de Rede

Trabalho prático da disciplina de **Algoritmos e Estruturas de Dados** (IFPE - Campus Igarassu), focado na implementação de **Grafos** como estrutura central da aplicação.

O projeto simula a topologia de uma rede de computadores, permitindo modelar dispositivos, criar conexões físicas com latência, calcular a melhor rota (por menor latência ou menor número de saltos) e simular falhas de rede (isolamento de sub-redes).

## 🧠 Estruturas de Dados e Algoritmos

O foco principal do trabalho é a implementação do zero (sem bibliotecas prontas como `networkx`):
- **Lista de Adjacências:** O grafo é representado por um dicionário de dicionários (`_adj[origem][destino]`), otimizando a busca por conexões diretas.
- **Algoritmo de Dijkstra:** Encontra a rota de menor latência entre dois dispositivos. Utiliza uma fila de prioridade (`heapq`), com complexidade `O((V + E) log V)`.
- **Busca em Largura (BFS):** Encontra a rota com o menor número de saltos (arestas). Utiliza uma fila simples (`collections.deque`), com complexidade `O(V + E)`.
- **Componentes Conectados (DFS):** Identifica se a rede foi dividida após uma falha. Utiliza uma busca em profundidade iterativa sobre os nós ativos, ignorando o sentido dos cabos (conectividade fraca).

## 🏗️ Arquitetura do Projeto

O código segue o padrão de Orientação a Objetos, com responsabilidades bem separadas:

- **`models/`**: Contém as classes de domínio. `No` e `Aresta` validam seus próprios dados (encapsulamento com `@property`). `Grafo` gerencia a estrutura de dados e os algoritmos de busca.
- **`algorithms/`**: Isola a lógica de cada algoritmo (Dijkstra, BFS, Componentes) para facilitar a manutenção e os testes.
- **`app.py`**: A camada HTTP (Flask). Ela apenas traduz as requisições da API em chamadas para os métodos do `Grafo`.
- **`static/` e `templates/`**: Interface do usuário em HTML, CSS e JavaScript puro. O grafo é desenhado à mão no `<canvas>`, com suporte a arrastar os nós com o mouse (posição salva no servidor).

**Não há banco de dados:** O estado da rede fica inteiramente na memória RAM do servidor. Para persistir, use os botões de "Exportar" e "Importar" JSON.

## 🚀 Como rodar

### Pré-requisitos
- Python 3.10 ou superior
- pip

### Passo a passo

# 1. Clone o repositório e entre na pasta
git clone <link-do-repositorio>
cd simulador-rede

# 2. Crie e ative um ambiente virtual
python3 -m venv .venv
source .venv/bin/activate   # No Windows: .venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Inicie o servidor
python3 app.py


# Caso seja Windows com WSL integrado:

# 1. Atualizar o sistema (pra garantir que o venv tá instalado):
sudo apt update
sudo apt install python3-venv -y

# 2. Criar o ambiente virtual:
python3 -m venv .venv

# 3. Ativar o ambiente virtual:
source .venv/bin/activate

(O terminal deve mostrar um (.venv) no começo da linha).

# 4. Instalar o Flask:
pip install -r requirements.txt

# 5. Rodar o projeto:
python3 app.py

# 6. Abrir no navegador do Windows:
Como você tá no WSL, o navegador do Windows consegue acessar o localhost do WSL normalmente. Só abrir o Chrome/Edge e ir em:
text

http://127.0.0.1:5000

Abra http://127.0.0.1:5000 no navegador. A rede de exemplo já vem carregada.

> Com `debug=True` o Flask reinicia ao salvar um arquivo, e a rede volta ao
> exemplo. Use "Exportar JSON" antes de editar o código se quiser guardar o mapa.


## Estrutura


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
