

class NoFila:
    def __init__(self, valor):
        self.valor = valor
        self.proximo = None


class Fila:
    def __init__(self):
        self._inicio = None  # primeiro da fila (próximo a ser atendido)
        self._fim = None     # último da fila (último que chegou)
        self._tamanho = 0

    def __len__(self):
        return self._tamanho

    def esta_vazia(self):
        return self._tamanho == 0

    def enfileirar(self, valor):
        """Coloca no FIM da fila. O(1)."""
        novo = NoFila(valor)
        if self._fim is None:          # fila vazia: o novo é início e fim
            self._inicio = novo
            self._fim = novo
        else:
            self._fim.proximo = novo   # o antigo último aponta para o novo
            self._fim = novo
        self._tamanho += 1

    def desenfileirar(self):
        """Tira do INÍCIO da fila e devolve o valor. O(1)."""
        if self._inicio is None:
            raise IndexError("A fila está vazia.")
        no = self._inicio
        self._inicio = no.proximo
        if self._inicio is None:       # ficou vazia: fim também zera
            self._fim = None
        self._tamanho -= 1
        return no.valor

    def espiar(self):
        
        if self._inicio is None:
            raise IndexError("A fila está vazia.")
        return self._inicio.valor

    def inserir_no_inicio(self, valor):
        
        novo = NoFila(valor)
        novo.proximo = self._inicio
        self._inicio = novo
        if self._fim is None:
            self._fim = novo
        self._tamanho += 1

    def remover(self, predicado):
       
        anterior = None
        atual = self._inicio
        while atual is not None:
            if predicado(atual.valor):
                if anterior is None:
                    self._inicio = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                if atual is self._fim:
                    self._fim = anterior
                self._tamanho -= 1
                return True
            anterior = atual
            atual = atual.proximo
        return False

    def __iter__(self):
        
        atual = self._inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo
