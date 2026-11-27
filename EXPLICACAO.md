# Explicação de cada código

Leia nesta ordem: **estruturas → ordenação → banco → hospital → main**. Cada parte só depende das anteriores.

---

## 1. `estruturas/fila.py` — Fila (FIFO)

**Ideia:** fila de banco. Quem entra primeiro sai primeiro.

**Como é feita:** uma *lista encadeada*. Cada `NoFila` guarda um `valor` e um ponteiro `proximo`.
A `Fila` guarda dois ponteiros:
- `_inicio`: quem sai primeiro;
- `_fim`: quem entrou por último.

**Método a método**
- `enfileirar(valor)`: cria um nó. Se a fila estava vazia, ele vira início e fim. Senão, o antigo último passa a apontar para ele e `_fim` anda para ele. **O(1)**, porque não percorremos nada: temos `_fim`.
- `desenfileirar()`: pega o nó do `_inicio`, move `_inicio` para o próximo. Se a fila ficou vazia, zera também `_fim` (senão ele apontaria para um nó "fantasma"). **O(1)**.
- `espiar()`: olha o primeiro sem tirar.
- `inserir_no_inicio(valor)`: coloca alguém **na frente**. Só serve para *desfazer um atendimento* (a pessoa volta ao lugar de onde saiu). **O(1)**.
- `remover(predicado)`: percorre a fila procurando o primeiro elemento que satisfaz a condição e "pula" esse nó (`anterior.proximo = atual.proximo`). Precisa percorrer, então **O(n)**. Usado só no desfazer.
- `__iter__`: permite `for item in fila` sem remover nada (usa `yield`).

**Por que lista encadeada e não `list`?** Com `list.pop(0)` o Python desloca todos os elementos: O(n). Com a lista encadeada e dois ponteiros, tudo é O(1).

---

## 2. `estruturas/pilha.py` — Pilha (LIFO)

**Ideia:** pilha de pratos. O último que entra é o primeiro que sai.

**Como é feita:** cada `NoPilha` guarda `valor` e `abaixo` (o nó de baixo). A pilha só guarda `_topo`.
- `empilhar(valor)`: cria um nó cujo `abaixo` é o topo atual e passa a ser o novo topo. **O(1)**.
- `desempilhar()`: devolve o topo e move `_topo` para `abaixo`. **O(1)**.
- `topo()`: espia sem remover.
- `__iter__`: percorre do topo para a base (mais recente → mais antigo).

**Para que serve aqui:** guardar as ações do usuário. Ao desfazer, a ação **mais recente** sai primeiro. Isso é uma necessidade, não um gosto: desfazer fora de ordem deixaria o sistema inconsistente (ex.: desfazer o cadastro de um paciente que ainda está na fila).

---

## 3. `estruturas/lista_dupla.py` — Lista duplamente encadeada

**Ideia:** cada nó conhece o **anterior** e o **próximo**, então dá para andar nos dois sentidos.

**Peças**
- `NoDuplo`: `valor`, `anterior`, `proximo`.
- `ListaDupla`: `_inicio`, `_fim`, `_atual` (o **cursor**, onde o usuário está parado), `_indice` e `_tamanho`.

**Métodos**
- `inserir_no_fim`: liga o novo nó ao último (`novo.anterior = _fim`, `_fim.proximo = novo`). O primeiro nó inserido também vira o cursor.
- `avancar()` / `voltar()`: movem o cursor para `proximo` / `anterior`. Devolvem `False` se já estiver na ponta. **O(1)**.
- `ir_para_inicio()` / `ir_para_fim()`: pulam o cursor para as pontas.
- `atual()` e `posicao()`: devolvem o registro atual e "registro X de Y".

**Para que serve aqui:** a linha do tempo do prontuário. O usuário vai e volta entre atendimentos sem reconstruir nada.

---

## 4. `ordenacao.py` — Merge Sort

**Ideia (dividir para conquistar):**
1. Divida a lista ao meio.
2. Ordene cada metade (recursivamente).
3. **Intercale** as duas metades já ordenadas.

**`merge_sort(itens, chave, decrescente)`**
- *Caso base:* lista com 0 ou 1 elemento já está ordenada.
- Calcula o `meio`, chama a si mesma para `itens[:meio]` e `itens[meio:]` e junta com `_intercalar`.
- `chave` é uma função que diz **por qual campo** comparar (ex.: `lambda p: p["idade"]`). Assim o mesmo algoritmo ordena por nome, idade ou id.
- Devolve uma lista **nova**; a original fica intacta.

**`_intercalar(esquerda, direita, ...)`**
- Dois índices, `i` e `j`, um em cada lista. Compara os elementos das duas frentes e copia o menor para `resultado`, avançando o índice dele.
- Quando uma lista acaba, copia o resto da outra (já está ordenado).
- Em empate (`<=`), pega da **esquerda**: isso torna o algoritmo **estável**.
- Para decrescente, troca `<=` por `>=`.

**Complexidade (pergunta certa na defesa!)**
- Tempo **O(n log n)**: a lista é dividida ao meio ~log n vezes e cada nível faz O(n) de intercalação.
- Espaço **O(n)**: as listas auxiliares.
- Bubble/Selection/Insertion são O(n²). Quick Sort é O(n log n) na média, mas O(n²) no pior caso. O Merge Sort garante O(n log n) sempre.

---

## 5. `schema.sql` e `banco.py` — Persistência (SQLite)

**`schema.sql`**: três tabelas.
- `pacientes(id, nome, idade)`
- `fila(id, paciente_id)`: o `id` cresce na ordem de chegada, então guarda a ordem da fila. `UNIQUE` impede o mesmo paciente de entrar duas vezes.
- `registros(id, paciente_id, data_hora, descricao)`: o prontuário.
- `ON DELETE CASCADE`: apagar um paciente apaga a fila e os registros dele.

**`banco.py`** (classe `Banco`)
- `__init__`: abre o arquivo `.db`, usa `row_factory = sqlite3.Row` (acessar `linha["nome"]`), liga `PRAGMA foreign_keys` e executa o `schema.sql`.
- `with self.conexao:` nas escritas = *commit* automático (ou *rollback* se der erro).
- Os `?` nas consultas são **parâmetros**: protegem contra SQL injection.
- **Nenhuma consulta tem `ORDER BY`** (exigência do professor). `listar_*` devolve os dados sem ordem garantida; quem ordena é o Merge Sort.
- `adicionar_fila(paciente_id, fila_id=None)`: o `fila_id` opcional existe para o desfazer devolver o paciente ao **mesmo lugar** (mesmo id).

---

## 6. `hospital.py` — Regras de negócio

Aqui as estruturas se juntam ao banco. A classe `Hospital` tem `self.fila` (Fila) e `self.auditoria` (Pilha).

- `_sem_acento`: tira acentos (`unicodedata`) e usa `casefold`, para "álvaro" ficar junto do "A".
- `_restaurar_fila()`: ao abrir o sistema, lê a fila do banco, ordena pelo `fila_id` com **nosso** merge sort e enfileira em memória. Por isso a fila sobrevive ao fechar o programa.
- `cadastrar_paciente`: valida, grava no banco e **empilha** a ação `CADASTRO`.
- `registrar_chegada`: grava em `fila` no banco, **enfileira** na memória e empilha `CHEGADA`.
- `atender_proximo`: **desenfileira** (FIFO), tira do banco, grava o registro no prontuário e empilha `ATENDIMENTO` (guardando `fila_id` e `registro_id` para poder desfazer).
- `desfazer`: **desempilha** a ação mais recente e faz o inverso:
  - `CADASTRO` → apaga o paciente;
  - `CHEGADA` → tira da fila (memória e banco);
  - `ATENDIMENTO` → apaga o registro e devolve o paciente ao **início** da fila com o mesmo id.
- `listar_pacientes_ordenados(campo, decrescente)`: pega do banco e chama `merge_sort` com a chave do campo escolhido.
- `linha_do_tempo(paciente_id)`: pega os registros, ordena por `(data_hora, id)` com merge sort e coloca na **ListaDupla**. A data em formato ISO (`2026-11-25T15:16:18`) ordena corretamente mesmo comparada como texto.

---

## 7. `main.py` — Terminal (CLI)

- `MENU`: texto do menu.
- `ler_inteiro`: repete a pergunta até o usuário digitar um número válido.
- Uma função por opção (`cadastrar`, `chegada`, `ver_fila`, `atender`, `listar`, `linha_do_tempo`, `desfazer`, `historico`).
- `ACOES`: um dicionário `{"1": cadastrar, ...}` que evita um `if/elif` gigante.
- `linha_do_tempo`: laço que mostra o registro atual e lê P/A/I/F/S, chamando `avancar`, `voltar`, `ir_para_inicio`, `ir_para_fim`.
- `main`: cria `Banco` e `Hospital`, repete o menu e trata `ValueError` (mensagem amigável em vez de erro feio). O `finally` garante fechar o banco.

---

## 8. `tests/test_sistema.py`

Testes automáticos (`unittest`): FIFO, LIFO, navegação da lista, merge sort comparado com `sorted()` em 200 listas aleatórias (só no teste, para conferir) e o fluxo completo do hospital com banco em memória (`:memory:`), incluindo desfazer e restaurar a fila.

---

## 9. Perguntas prováveis na defesa

1. **Por que fila e não lista comum?** Para ter enfileirar/desenfileirar O(1) e a regra FIFO garantida pela própria estrutura.
2. **Por que pilha para desfazer?** Porque a ação mais recente deve ser revertida primeiro (LIFO).
3. **Por que lista dupla na linha do tempo?** Navegar nos dois sentidos em O(1).
4. **Por que Merge Sort?** O(n log n) garantido, estável; custo de O(n) de memória.
5. **Qual a complexidade de remover alguém do meio da fila?** O(n): precisa percorrer. Só acontece no desfazer.
6. **O que acontece se fechar o programa?** Pacientes, fila e prontuários estão no SQLite; a fila é reconstruída ao abrir. O histórico de desfazer (pilha) se perde.
7. **Por que não usar `ORDER BY`/`sorted`?** Exigência do enunciado: o objetivo é implementar a lógica do algoritmo.
