
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from banco import Banco
from estruturas import Fila, Pilha, ListaDupla
from hospital import Hospital
from ordenacao import merge_sort


class TestFila(unittest.TestCase):
    def test_fifo(self):
        f = Fila()
        for x in (1, 2, 3):
            f.enfileirar(x)
        self.assertEqual([f.desenfileirar() for _ in range(3)], [1, 2, 3])
        self.assertTrue(f.esta_vazia())

    def test_vazia_levanta_erro(self):
        with self.assertRaises(IndexError):
            Fila().desenfileirar()

    def test_remover_e_inserir_no_inicio(self):
        f = Fila()
        for x in (1, 2, 3):
            f.enfileirar(x)
        self.assertTrue(f.remover(lambda v: v == 3))   # remove o último
        f.enfileirar(9)                                # fim deve estar consistente
        f.inserir_no_inicio(0)
        self.assertEqual(list(f), [0, 1, 2, 9])
        self.assertEqual(len(f), 4)


class TestPilha(unittest.TestCase):
    def test_lifo(self):
        p = Pilha()
        for x in (1, 2, 3):
            p.empilhar(x)
        self.assertEqual([p.desempilhar() for _ in range(3)], [3, 2, 1])

    def test_vazia_levanta_erro(self):
        with self.assertRaises(IndexError):
            Pilha().desempilhar()


class TestListaDupla(unittest.TestCase):
    def test_navegacao(self):
        l = ListaDupla()
        for x in "abc":
            l.inserir_no_fim(x)
        self.assertEqual(l.atual(), "a")
        self.assertFalse(l.voltar())
        self.assertTrue(l.avancar())
        self.assertTrue(l.avancar())
        self.assertFalse(l.avancar())
        self.assertEqual(l.atual(), "c")
        self.assertEqual(l.posicao(), (3, 3))
        self.assertTrue(l.voltar())
        self.assertEqual(l.atual(), "b")
        l.ir_para_inicio()
        self.assertEqual(l.atual(), "a")
        l.ir_para_fim()
        self.assertEqual(l.atual(), "c")


class TestMergeSort(unittest.TestCase):
    def test_contra_sorted(self):  # sorted() só aqui, para conferir a resposta
        for _ in range(200):
            dados = [random.randint(-50, 50) for _ in range(random.randint(0, 40))]
            self.assertEqual(merge_sort(dados), sorted(dados))
            self.assertEqual(merge_sort(dados, decrescente=True), sorted(dados, reverse=True))

    def test_estavel_e_nao_altera_original(self):
        dados = [("b", 1), ("a", 1), ("c", 0)]
        saida = merge_sort(dados, chave=lambda t: t[1])
        self.assertEqual(saida, [("c", 0), ("b", 1), ("a", 1)])
        self.assertEqual(dados, [("b", 1), ("a", 1), ("c", 0)])


class TestHospital(unittest.TestCase):
    def setUp(self):
        self.banco = Banco(":memory:")
        self.h = Hospital(self.banco)

    def test_fluxo_completo_e_desfazer(self):
        a = self.h.cadastrar_paciente("Ana", 30)
        b = self.h.cadastrar_paciente("Bruno", 40)
        self.h.registrar_chegada(a)
        self.h.registrar_chegada(b)
        self.assertEqual(self.h.atender_proximo("Consulta")["nome"], "Ana")  # FIFO
        self.assertEqual(len(self.h.linha_do_tempo(a)), 1)
        self.h.desfazer()                                  # desfaz o atendimento
        self.assertEqual([i["nome"] for i in self.h.fila], ["Ana", "Bruno"])
        self.assertEqual(len(self.h.linha_do_tempo(a)), 0)
        self.h.desfazer()                                  # desfaz chegada do Bruno
        self.assertEqual([i["nome"] for i in self.h.fila], ["Ana"])
        self.h.desfazer()                                  # chegada da Ana
        self.h.desfazer()                                  # cadastro do Bruno
        self.assertEqual([p["nome"] for p in self.h.listar_pacientes_ordenados()], ["Ana"])

    def test_ordenacao_com_acento_e_idade(self):
        for nome, idade in [("Zélia", 20), ("álvaro", 50), ("Bia", 35)]:
            self.h.cadastrar_paciente(nome, idade)
        nomes = [p["nome"] for p in self.h.listar_pacientes_ordenados("nome")]
        self.assertEqual(nomes, ["álvaro", "Bia", "Zélia"])
        idades = [p["idade"] for p in self.h.listar_pacientes_ordenados("idade", decrescente=True)]
        self.assertEqual(idades, [50, 35, 20])

    def test_fila_restaurada_do_banco(self):
        a = self.h.cadastrar_paciente("Ana", 30)
        b = self.h.cadastrar_paciente("Bruno", 40)
        self.h.registrar_chegada(b)
        self.h.registrar_chegada(a)
        novo = Hospital(self.banco)  # simula reabrir o sistema
        self.assertEqual([i["nome"] for i in novo.fila], ["Bruno", "Ana"])

    def test_erros(self):
        with self.assertRaises(ValueError):
            self.h.atender_proximo("x")
        with self.assertRaises(ValueError):
            self.h.desfazer()
        with self.assertRaises(ValueError):
            self.h.registrar_chegada(99)
        a = self.h.cadastrar_paciente("Ana", 30)
        self.h.registrar_chegada(a)
        with self.assertRaises(ValueError):
            self.h.registrar_chegada(a)


if __name__ == "__main__":
    unittest.main()
