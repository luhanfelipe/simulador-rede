"""Modelo de aresta (cabo/conexão) da rede."""

import math


class Aresta:
    """Conexão DIRECIONADA de `origem` para `destino`, com latência (peso).

    Para um cabo "mão dupla" o Grafo cria duas arestas, uma em cada sentido.
    """

    def __init__(self, origem, destino, latencia):
        origem, destino = int(origem), int(destino)
        if origem == destino:
            raise ValueError("Não é possível ligar um dispositivo a ele mesmo.")
        self._origem = origem
        self._destino = destino
        self._latencia = 0.0
        self.latencia = latencia  # passa pelo setter (validação)

    @property
    def origem(self):
        return self._origem

    @property
    def destino(self):
        return self._destino

    @property
    def latencia(self):
        return self._latencia

    @latencia.setter
    def latencia(self, valor):
        valor = float(valor)
        if not math.isfinite(valor) or valor <= 0:
            raise ValueError("A latência deve ser um número maior que zero.")
        self._latencia = valor

    def to_dict(self):
        return {
            "origem": self._origem,
            "destino": self._destino,
            "latencia": self._latencia,
        }

    def __repr__(self):
        return f"Aresta({self._origem} -> {self._destino}, {self._latencia} ms)"
