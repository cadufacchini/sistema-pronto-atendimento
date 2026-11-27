# Sistema de Pronto-Atendimento — Projeto Integrador (Estruturas Lineares)

- **Universidade:** UMC — Disciplina: Estruturas Lineares — Prof. Leonardo Torres
- **Integrantes (trio): Carlos Eduardo Sato Facchini
- **Linguagem:** Python 3.9+ 
- **Banco de dados:** SQLite (relacional) arquivo `hospital.db` 

## 1. Problema

Um pronto-atendimento precisa receber pacientes, atendê-los na ordem de chegada, corrigir erros de
operação e consultar o prontuário de cada paciente.

## 2. Como executar

```bash
python main.py                                  # abre o menu no terminal
python -m unittest discover -s tests -v         # roda os testes automáticos
```

## 3. Estruturas lineares e por que cada uma é uma necessidade técnica

| Módulo | Estrutura | Regra | Justificativa |
|---|---|---|---|
| Fila de atendimento | **Fila** (lista encadeada com ponteiros início e fim) | FIFO | Quem chegou primeiro deve ser atendido primeiro; enfileirar e desenfileirar custam O(1). |
| Histórico de ações / desfazer | **Pilha** (lista encadeada com topo) | LIFO | Desfazer deve reverter sempre a ação **mais recente**; a ordem inversa mantém o estado consistente. |
| Linha do tempo do prontuário | **Lista duplamente encadeada** com cursor | navegação nos dois sentidos | Avançar e voltar entre registros em O(1), sem recalcular índices. |

Nenhuma delas usa `list.pop(0)`, `collections.deque` ou similares: os nós e ponteiros foram escritos à mão.

## 4. Ordenação (consulta de pacientes e do prontuário)

- Algoritmo: **Merge Sort** escrito à mão em `ordenacao.py`.
- Não há `.sort()`, `sorted()` nem `ORDER BY` no código da aplicação (os testes usam `sorted()` apenas para conferir a resposta).
- O banco devolve os dados **sem ordem**; a aplicação ordena antes de exibir.
- Chaves disponíveis: nome (sem acento e sem diferenciar maiúsculas), idade, id; crescente ou decrescente.

## 5. Complexidade

| Operação | Tempo | Espaço |
|---|---|---|
| Fila: enfileirar / desenfileirar / espiar | O(1) | O(1) |
| Fila: remover elemento arbitrário (usado só ao desfazer) | O(n) | O(1) |
| Pilha: empilhar / desempilhar / topo | O(1) | O(1) |
| Lista dupla: inserir no fim / avançar / voltar | O(1) | O(1) |
| Merge Sort | O(n log n) (melhor, médio e pior caso) | O(n) |
| Restaurar a fila ao abrir o sistema | O(n log n) | O(n) |

**Por que Merge Sort?** Tem O(n log n) garantido (Bubble, Selection e Insertion são O(n²)), é estável
(pacientes com mesma idade mantêm a ordem anterior) e o pior caso não degrada como no Quick Sort
(O(n²) com pivô ruim). O custo é memória extra O(n).

## 6. Banco de dados

Esquema em `schema.sql`: `pacientes`, `fila` (id cresce na ordem de chegada, então a fila sobrevive
ao fechar o programa) e `registros` (prontuário). Chaves estrangeiras com `ON DELETE CASCADE`.
Todas as consultas usam parâmetros (`?`) para evitar SQL injection.

## 7. Estrutura do repositório

```
main.py              interface de terminal (menu)
hospital.py          regras de negócio (liga banco + estruturas)
banco.py             acesso ao SQLite
schema.sql           criação das tabelas
ordenacao.py         Merge Sort
estruturas/          Fila, Pilha, ListaDupla
tests/               testes automáticos
EXPLICACAO.md        explicação didática de cada arquivo
```

## 8. Roteiro de demonstração (apresentação)

1. Cadastrar 3 pacientes (opção 1) e registrar a chegada de todos (opção 2).
2. Ver a fila (opção 3) e chamar o próximo duas vezes (opção 4): sai na ordem de chegada.
3. Listar ordenado por nome e por idade decrescente (opção 5).
4. Abrir a linha do tempo de um paciente e usar P/A/I/F (opção 6).
5. Ver o histórico (opção 8) e desfazer ações (opção 7), mostrando a fila voltando ao estado anterior.
6. Fechar e reabrir o programa: pacientes, fila e prontuários continuam lá.

## 9. Limitações conhecidas

- O histórico de desfazer fica só na memória (zera ao fechar o programa).
- Sem prioridade de triagem: a fila é puramente FIFO.
