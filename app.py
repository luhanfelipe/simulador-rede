"""Servidor Flask: expõe o grafo (em memória) por uma API JSON."""

import json

from flask import Flask, Response, jsonify, render_template, request

from algorithms.bfs import menos_saltos
from algorithms.componentes import analisar_conectividade
from algorithms.dijkstra import menor_latencia
from models.grafo import Grafo

app = Flask(__name__)
grafo = Grafo()   # estado da rede: fica em memória enquanto o servidor roda


def carregar_exemplo(g):
    """Topologia de demonstração (evita cadastrar tudo do zero na apresentação)."""
    g.limpar()
    pc1 = g.adicionar_no("PC-01", "PC", 90, 90)
    pc2 = g.adicionar_no("PC-02", "PC", 90, 510)
    gw = g.adicionar_no("Gateway", "Roteador", 190, 300)
    r1 = g.adicionar_no("R1", "Roteador", 380, 140)
    r2 = g.adicionar_no("R2", "Roteador", 380, 460)
    r3 = g.adicionar_no("R3", "Roteador", 580, 300)
    web = g.adicionar_no("Servidor Web", "Servidor", 800, 130)
    bd = g.adicionar_no("Servidor BD", "Servidor", 800, 470)
    for o, d, lat in [
        (pc1, gw, 2), (pc2, gw, 3), (gw, r1, 10), (gw, r2, 15),
        (r1, r2, 4), (r1, r3, 12), (r2, r3, 5), (r3, web, 8),
        (r3, bd, 6), (r1, web, 30),
    ]:
        g.adicionar_aresta(o.id, d.id, lat, bidirecional=True)
    g.adicionar_aresta(web.id, bd.id, 3)   # cabo de mão única (exemplo de direção)


carregar_exemplo(grafo)


def dados_json():
    return request.get_json(silent=True) or {}


# ---------------------------------------------------------------------- #
# Erros: qualquer validação do modelo vira uma resposta 400 com mensagem
# ---------------------------------------------------------------------- #
def tratar_erro(erro):
    if isinstance(erro, KeyError):
        return jsonify({"erro": f"Campo obrigatório ausente: {erro.args[0]}."}), 400
    return jsonify({"erro": str(erro)}), 400


for tipo_erro in (ValueError, KeyError, TypeError):
    app.register_error_handler(tipo_erro, tratar_erro)


# ---------------------------------------------------------------------- #
# Página
# ---------------------------------------------------------------------- #
@app.route("/")
def index():
    return render_template("index.html")


# ---------------------------------------------------------------------- #
# Estado e nós
# ---------------------------------------------------------------------- #
@app.get("/api/grafo")
def obter_grafo():
    return jsonify(grafo.to_dict())


@app.post("/api/nos")
def adicionar_no():
    d = dados_json()
    grafo.adicionar_no(d["nome"], d["tipo"], d.get("x", 0), d.get("y", 0))
    return jsonify(grafo.to_dict())


@app.delete("/api/nos/<int:id_no>")
def remover_no(id_no):
    grafo.remover_no(id_no)
    return jsonify(grafo.to_dict())


@app.patch("/api/nos/<int:id_no>/posicao")
def mover_no(id_no):
    d = dados_json()
    grafo.mover_no(id_no, d["x"], d["y"])
    return jsonify({"ok": True})


# ---------------------------------------------------------------------- #
# Arestas
# ---------------------------------------------------------------------- #
@app.post("/api/arestas")
def adicionar_aresta():
    d = dados_json()
    grafo.adicionar_aresta(d["origem"], d["destino"], d["latencia"],
                           bool(d.get("bidirecional", False)))
    return jsonify(grafo.to_dict())


@app.delete("/api/arestas")
def remover_aresta():
    d = dados_json()
    grafo.remover_aresta(d["origem"], d["destino"],
                         bool(d.get("bidirecional", False)))
    return jsonify(grafo.to_dict())


# ---------------------------------------------------------------------- #
# Rotas
# ---------------------------------------------------------------------- #
@app.post("/api/rota")
def calcular_rota():
    d = dados_json()
    metodo = d.get("metodo", "latencia")
    if metodo == "latencia":
        resultado = menor_latencia(grafo, d["origem"], d["destino"])
    elif metodo == "saltos":
        resultado = menos_saltos(grafo, d["origem"], d["destino"])
    else:
        raise ValueError("Método inválido. Use 'latencia' ou 'saltos'.")

    if resultado is None:
        return jsonify({
            "encontrada": False,
            "mensagem": "Não existe rota entre esses dispositivos "
                        "(pode haver falha ou isolamento na rede).",
        })

    resultado["encontrada"] = True
    resultado["metodo"] = metodo
    resultado["nomes"] = [grafo.obter_no(i).nome for i in resultado["caminho"]]
    return jsonify(resultado)


# ---------------------------------------------------------------------- #
# Falhas e conectividade
# ---------------------------------------------------------------------- #
@app.post("/api/nos/<int:id_no>/falha")
def derrubar_no(id_no):
    grafo.derrubar_no(id_no)
    return jsonify({"grafo": grafo.to_dict(),
                    "conectividade": analisar_conectividade(grafo)})


@app.post("/api/nos/<int:id_no>/recuperar")
def recuperar_no(id_no):
    grafo.recuperar_no(id_no)
    return jsonify({"grafo": grafo.to_dict(),
                    "conectividade": analisar_conectividade(grafo)})


@app.get("/api/conectividade")
def conectividade():
    return jsonify(analisar_conectividade(grafo))


# ---------------------------------------------------------------------- #
# Exportar / importar / reiniciar
# ---------------------------------------------------------------------- #
@app.get("/api/exportar")
def exportar():
    conteudo = json.dumps(grafo.to_dict(), ensure_ascii=False, indent=2)
    return Response(conteudo, mimetype="application/json", headers={
        "Content-Disposition": "attachment; filename=rede.json"})


@app.post("/api/importar")
def importar():
    grafo.carregar_dict(dados_json())
    return jsonify(grafo.to_dict())


@app.post("/api/exemplo")
def exemplo():
    carregar_exemplo(grafo)
    return jsonify(grafo.to_dict())


@app.post("/api/limpar")
def limpar():
    grafo.limpar()
    return jsonify(grafo.to_dict())


if __name__ == "__main__":
    app.run(debug=True)
