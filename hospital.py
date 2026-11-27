
import unicodedata
from datetime import datetime

from estruturas import Fila, Pilha, ListaDupla
from ordenacao import merge_sort


def _sem_acento(texto):
    normalizado = unicodedata.normalize("NFD", texto)
    return "".join(c for c in normalizado if unicodedata.category(c) != "Mn").casefold()


class Hospital:
    def __init__(self, banco):
        self.banco = banco
        self.fila = Fila()
        self.auditoria = Pilha()
        self._restaurar_fila()

    def _restaurar_fila(self):
        
        linhas = merge_sort(self.banco.listar_fila(), chave=lambda l: l["fila_id"])
        for linha in linhas:
            self.fila.enfileirar(linha)

    # ---------- ações do usuário ----------
    def cadastrar_paciente(self, nome, idade):
        nome = nome.strip()
        if not nome:
            raise ValueError("O nome não pode ser vazio.")
        if idade < 0:
            raise ValueError("A idade não pode ser negativa.")
        paciente_id = self.banco.inserir_paciente(nome, idade)
        self.auditoria.empilhar({"tipo": "CADASTRO", "paciente_id": paciente_id, "nome": nome})
        return paciente_id

    def registrar_chegada(self, paciente_id):
        paciente = self.banco.buscar_paciente(paciente_id)
        if paciente is None:
            raise ValueError("Paciente não encontrado.")
        if self.banco.esta_na_fila(paciente_id):
            raise ValueError("Esse paciente já está na fila.")
        fila_id = self.banco.adicionar_fila(paciente_id)
        self.fila.enfileirar(
            {"fila_id": fila_id, "paciente_id": paciente_id, "nome": paciente["nome"]}
        )
        self.auditoria.empilhar(
            {"tipo": "CHEGADA", "paciente_id": paciente_id, "fila_id": fila_id, "nome": paciente["nome"]}
        )

    def atender_proximo(self, descricao):
        if self.fila.esta_vazia():
            raise ValueError("Não há pacientes na fila.")
        descricao = descricao.strip()
        if not descricao:
            raise ValueError("A descrição do atendimento não pode ser vazia.")
        item = self.fila.desenfileirar()                  # FIFO: sai o que chegou primeiro
        self.banco.remover_da_fila(item["paciente_id"])
        registro_id = self.banco.inserir_registro(
            item["paciente_id"], datetime.now().isoformat(timespec="seconds"), descricao
        )
        self.auditoria.empilhar(
            {
                "tipo": "ATENDIMENTO",
                "paciente_id": item["paciente_id"],
                "fila_id": item["fila_id"],
                "registro_id": registro_id,
                "nome": item["nome"],
            }
        )
        return item

    def desfazer(self):
       
        if self.auditoria.esta_vazia():
            raise ValueError("Não há ações para desfazer.")
        acao = self.auditoria.desempilhar()
        tipo = acao["tipo"]

        if tipo == "CADASTRO":
            self.fila.remover(lambda i: i["paciente_id"] == acao["paciente_id"])
            self.banco.remover_paciente(acao["paciente_id"])
            return f"Cadastro de '{acao['nome']}' desfeito."

        if tipo == "CHEGADA":
            self.fila.remover(lambda i: i["fila_id"] == acao["fila_id"])
            self.banco.remover_da_fila(acao["paciente_id"])
            return f"Chegada de '{acao['nome']}' desfeita (saiu da fila)."

        if tipo == "ATENDIMENTO":
            self.banco.remover_registro(acao["registro_id"])
            # devolve ao banco com o MESMO id e ao INÍCIO da fila em memória
            self.banco.adicionar_fila(acao["paciente_id"], acao["fila_id"])
            self.fila.inserir_no_inicio(
                {"fila_id": acao["fila_id"], "paciente_id": acao["paciente_id"], "nome": acao["nome"]}
            )
            return f"Atendimento de '{acao['nome']}' desfeito (voltou ao início da fila)."

        raise ValueError(f"Tipo de ação desconhecido: {tipo}")

    # ---------- consultas ----------
    def listar_pacientes_ordenados(self, campo="nome", decrescente=False):
        
        chaves = {
            "nome": lambda p: _sem_acento(p["nome"]),
            "idade": lambda p: p["idade"],
            "id": lambda p: p["id"],
        }
        if campo not in chaves:
            raise ValueError("Campo inválido. Use: nome, idade ou id.")
        return merge_sort(self.banco.listar_pacientes(), chave=chaves[campo], decrescente=decrescente)

    def linha_do_tempo(self, paciente_id):
        """Carrega o prontuário numa ListaDupla, em ordem cronológica."""
        if self.banco.buscar_paciente(paciente_id) is None:
            raise ValueError("Paciente não encontrado.")
        registros = merge_sort(
            self.banco.listar_registros(paciente_id),
            chave=lambda r: (r["data_hora"], r["id"]),  # data ISO ordena certo como texto
        )
        lista = ListaDupla()
        for r in registros:
            lista.inserir_no_fim(r)
        return lista
