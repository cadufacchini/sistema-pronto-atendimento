
class NoPilha:
    def __init__(self, valor, abaixo):
        self.valor = valor
        self.abaixo = abaixo  # elemento que está logo abaixo no empilhamento


class Pilha:
    def __init__(self):
        self._topo = None
        self._tamanho = 0

    def __len__(self):
        return self._tamanho

    def esta_vazia(self):
        return self._tamanho == 0

    def empilhar(self, valor):
        
        self._topo = NoPilha(valor, self._topo)
        self._tamanho += 1

    def desempilhar(self):
        
        if self._topo is None:
            raise IndexError("A pilha está vazia.")
        no = self._topo
        self._topo = no.abaixo
        self._tamanho -= 1
        return no.valor

    def topo(self):
        
        if self._topo is None:
            raise IndexError("A pilha está vazia.")
        return self._topo.valor

    def __iter__(self):
       
        atual = self._topo
        while atual is not None:
            yield atual.valor
            atual = atual.abaixo
