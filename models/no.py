"""Modelo de nó (dispositivo) da rede."""


class No:
    """Dispositivo da rede: Roteador, PC ou Servidor.

    Os atributos são "privados" (prefixo _) e expostos por propriedades,
    para que toda alteração passe por validação (encapsulamento).
    """

    TIPOS_VALIDOS = ("Roteador", "PC", "Servidor")

    def __init__(self, id_no, nome, tipo, x=0.0, y=0.0, ativo=True):
        self._id = int(id_no)
        self._nome = ""
        self._tipo = ""
        self._x = float(x)
        self._y = float(y)
        self._ativo = bool(ativo)
        self.nome = nome   # passa pelo setter (validação)
        self.tipo = tipo   # passa pelo setter (validação)

    # ------------------------------------------------------------------ #
    # Propriedades
    # ------------------------------------------------------------------ #
    @property
    def id(self):
        return self._id

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, valor):
        valor = str(valor).strip()
        if not valor:
            raise ValueError("O nome do dispositivo não pode ser vazio.")
        self._nome = valor[:30]

    @property
    def tipo(self):
        return self._tipo

    @tipo.setter
    def tipo(self, valor):
        if valor not in self.TIPOS_VALIDOS:
            raise ValueError(
                f"Tipo inválido '{valor}'. Use: {', '.join(self.TIPOS_VALIDOS)}."
            )
        self._tipo = valor

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    @property
    def ativo(self):
        return self._ativo

    # ------------------------------------------------------------------ #
    # Comportamento
    # ------------------------------------------------------------------ #
    def mover(self, x, y):
        """Atualiza a posição visual do nó (usada ao arrastar no canvas)."""
        self._x = float(x)
        self._y = float(y)

    def derrubar(self):
        """Simula falha: o dispositivo sai do ar."""
        self._ativo = False

    def recuperar(self):
        """Dispositivo volta a operar."""
        self._ativo = True

    # ------------------------------------------------------------------ #
    # Serialização
    # ------------------------------------------------------------------ #
    def to_dict(self):
        return {
            "id": self._id,
            "nome": self._nome,
            "tipo": self._tipo,
            "x": self._x,
            "y": self._y,
            "ativo": self._ativo,
        }

    def __repr__(self):
        estado = "ativo" if self._ativo else "fora do ar"
        return f"No({self._id}, {self._nome!r}, {self._tipo}, {estado})"
