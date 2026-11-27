
class NoDuplo:
    def __init__(self, valor):
        self.valor = valor
        self.anterior = None
        self.proximo = None


class ListaDupla:
    def __init__(self):
        self._inicio = None
        self._fim = None
        self._atual = None  # cursor: onde o usuário está "parado"
        self._indice = -1   # posição do cursor (0 = primeiro); -1 se vazia
        self._tamanho = 0

    def __len__(self):
        return self._tamanho

    def esta_vazia(self):
        return self._tamanho == 0

    def inserir_no_fim(self, valor):
    
        novo = NoDuplo(valor)
        if self._fim is None:
            self._inicio = novo
            self._fim = novo
            self._atual = novo
            self._indice = 0
        else:
            novo.anterior = self._fim
            self._fim.proximo = novo
            self._fim = novo
        self._tamanho += 1

    def atual(self):
        if self._atual is None:
            raise IndexError("A lista está vazia.")
        return self._atual.valor

    def posicao(self):
        
        return self._indice + 1, self._tamanho

    def avancar(self):
        
        if self._atual is None or self._atual.proximo is None:
            return False
        self._atual = self._atual.proximo
        self._indice += 1
        return True

    def voltar(self):
        
        if self._atual is None or self._atual.anterior is None:
            return False
        self._atual = self._atual.anterior
        self._indice -= 1
        return True

    def ir_para_inicio(self):
        self._atual = self._inicio
        self._indice = 0 if self._inicio else -1

    def ir_para_fim(self):
        self._atual = self._fim
        self._indice = self._tamanho - 1

    def __iter__(self):
        atual = self._inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo
