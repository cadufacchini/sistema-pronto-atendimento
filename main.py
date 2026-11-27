
from banco import Banco
from hospital import Hospital

MENU = """
========== PRONTO-ATENDIMENTO ==========
 1) Cadastrar paciente
 2) Registrar chegada (entrar na fila)
 3) Ver fila de atendimento
 4) Chamar próximo e registrar atendimento
 5) Listar pacientes (ordenados)
 6) Linha do tempo do prontuário
 7) Desfazer última ação
 8) Ver histórico de ações (pilha)
 0) Sair
========================================"""


def ler_inteiro(mensagem):
    while True:
        try:
            return int(input(mensagem).strip())
        except ValueError:
            print("Digite um número inteiro válido.")


def cadastrar(hospital):
    nome = input("Nome: ")
    idade = ler_inteiro("Idade: ")
    paciente_id = hospital.cadastrar_paciente(nome, idade)
    print(f"Paciente cadastrado com ID {paciente_id}.")


def chegada(hospital):
    hospital.registrar_chegada(ler_inteiro("ID do paciente: "))
    print("Paciente entrou no final da fila.")


def ver_fila(hospital):
    if hospital.fila.esta_vazia():
        print("Fila vazia.")
        return
    print("Fila (o 1º é o próximo a ser chamado):")
    for posicao, item in enumerate(hospital.fila, start=1):
        print(f"  {posicao}º  {item['nome']} (ID {item['paciente_id']})")


def atender(hospital):
    if hospital.fila.esta_vazia():
        print("Não há pacientes na fila.")
        return
    proximo = hospital.fila.espiar()
    print(f"Próximo: {proximo['nome']} (ID {proximo['paciente_id']})")
    descricao = input("Descrição do atendimento: ")
    item = hospital.atender_proximo(descricao)
    print(f"Atendimento de {item['nome']} registrado.")


def listar(hospital):
    campo = input("Ordenar por (nome/idade/id) [nome]: ").strip().lower() or "nome"
    ordem = input("Ordem (c = crescente, d = decrescente) [c]: ").strip().lower() or "c"
    pacientes = hospital.listar_pacientes_ordenados(campo, decrescente=(ordem == "d"))
    if not pacientes:
        print("Nenhum paciente cadastrado.")
        return
    print(f"{'ID':>4}  {'Nome':<30} Idade")
    for p in pacientes:
        print(f"{p['id']:>4}  {p['nome']:<30} {p['idade']}")


def linha_do_tempo(hospital):
    lista = hospital.linha_do_tempo(ler_inteiro("ID do paciente: "))
    if lista.esta_vazia():
        print("Esse paciente ainda não tem registros no prontuário.")
        return
    while True:
        registro = lista.atual()
        pos, total = lista.posicao()
        print(f"\n--- Registro {pos} de {total} ---")
        print(f"Data/hora: {registro['data_hora']}")
        print(f"Descrição: {registro['descricao']}")
        comando = input("[P]róximo  [A]nterior  [I]nício  [F]im  [S]air: ").strip().lower()
        if comando == "p":
            if not lista.avancar():
                print("Já está no último registro.")
        elif comando == "a":
            if not lista.voltar():
                print("Já está no primeiro registro.")
        elif comando == "i":
            lista.ir_para_inicio()
        elif comando == "f":
            lista.ir_para_fim()
        elif comando == "s":
            return
        else:
            print("Comando inválido.")


def desfazer(hospital):
    print(hospital.desfazer())


def historico(hospital):
    if hospital.auditoria.esta_vazia():
        print("Nenhuma ação registrada.")
        return
    print("Ações (da mais recente para a mais antiga):")
    for acao in hospital.auditoria:
        print(f"  - {acao['tipo']}: {acao['nome']}")


ACOES = {
    "1": cadastrar,
    "2": chegada,
    "3": ver_fila,
    "4": atender,
    "5": listar,
    "6": linha_do_tempo,
    "7": desfazer,
    "8": historico,
}


def main():
    banco = Banco("hospital.db")
    hospital = Hospital(banco)
    try:
        while True:
            print(MENU)
            try:
                opcao = input("Escolha: ").strip()
            except EOFError:
                break
            if opcao == "0":
                break
            acao = ACOES.get(opcao)
            if acao is None:
                print("Opção inválida.")
                continue
            try:
                acao(hospital)
            except ValueError as erro:
                print(f"Erro: {erro}")
    finally:
        banco.fechar()
    print("Até logo!")


if __name__ == "__main__":
    main()
