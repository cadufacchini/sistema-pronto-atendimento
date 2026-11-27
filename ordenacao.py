


def merge_sort(itens, chave=None, decrescente=False):
   
    if chave is None:
        chave = lambda x: x

    if len(itens) <= 1:                 # caso base: 0 ou 1 elemento já está ordenado
        return list(itens)

    meio = len(itens) // 2
    esquerda = merge_sort(itens[:meio], chave, decrescente)
    direita = merge_sort(itens[meio:], chave, decrescente)
    return _intercalar(esquerda, direita, chave, decrescente)


def _intercalar(esquerda, direita, chave, decrescente):
    """Junta duas listas JÁ ordenadas em uma só, em O(n)."""
    resultado = []
    i = 0  # posição na esquerda
    j = 0  # posição na direita

    while i < len(esquerda) and j < len(direita):
        a = chave(esquerda[i])
        b = chave(direita[j])
        # Em empate, pega da esquerda (isso garante a estabilidade).
        pega_esquerda = (a >= b) if decrescente else (a <= b)
        if pega_esquerda:
            resultado.append(esquerda[i])
            i += 1
        else:
            resultado.append(direita[j])
            j += 1

    # Sobrou alguém em uma das listas? Já está ordenado, é só copiar.
    while i < len(esquerda):
        resultado.append(esquerda[i])
        i += 1
    while j < len(direita):
        resultado.append(direita[j])
        j += 1
    return resultado
