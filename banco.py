
import sqlite3
from pathlib import Path

CAMINHO_SCHEMA = Path(__file__).parent / "schema.sql"


class Banco:
    def __init__(self, caminho="hospital.db"):
        self.conexao = sqlite3.connect(caminho)
        self.conexao.row_factory = sqlite3.Row            # permite linha["nome"]
        self.conexao.execute("PRAGMA foreign_keys = ON")  # liga ON DELETE CASCADE
        self.conexao.executescript(CAMINHO_SCHEMA.read_text(encoding="utf-8"))

    def fechar(self):
        self.conexao.close()

    # ---------- pacientes ----------
    def inserir_paciente(self, nome, idade):
        with self.conexao:  # faz commit (ou rollback se der erro)
            cur = self.conexao.execute(
                "INSERT INTO pacientes (nome, idade) VALUES (?, ?)", (nome, idade)
            )
        return cur.lastrowid

    def remover_paciente(self, paciente_id):
        with self.conexao:
            self.conexao.execute("DELETE FROM pacientes WHERE id = ?", (paciente_id,))

    def buscar_paciente(self, paciente_id):
        linha = self.conexao.execute(
            "SELECT * FROM pacientes WHERE id = ?", (paciente_id,)
        ).fetchone()
        return dict(linha) if linha else None

    def listar_pacientes(self):
       
        return [dict(l) for l in self.conexao.execute("SELECT * FROM pacientes")]

    # ---------- fila ----------
    def adicionar_fila(self, paciente_id, fila_id=None):
       
        with self.conexao:
            if fila_id is None:
                cur = self.conexao.execute(
                    "INSERT INTO fila (paciente_id) VALUES (?)", (paciente_id,)
                )
            else:
                cur = self.conexao.execute(
                    "INSERT INTO fila (id, paciente_id) VALUES (?, ?)",
                    (fila_id, paciente_id),
                )
        return cur.lastrowid

    def remover_da_fila(self, paciente_id):
        with self.conexao:
            self.conexao.execute("DELETE FROM fila WHERE paciente_id = ?", (paciente_id,))

    def esta_na_fila(self, paciente_id):
        linha = self.conexao.execute(
            "SELECT 1 FROM fila WHERE paciente_id = ?", (paciente_id,)
        ).fetchone()
        return linha is not None

    def listar_fila(self):
        
        consulta = (
            "SELECT f.id AS fila_id, f.paciente_id AS paciente_id, p.nome AS nome "
            "FROM fila f JOIN pacientes p ON p.id = f.paciente_id"
        )
        return [dict(l) for l in self.conexao.execute(consulta)]

    # ---------- prontuário ----------
    def inserir_registro(self, paciente_id, data_hora, descricao):
        with self.conexao:
            cur = self.conexao.execute(
                "INSERT INTO registros (paciente_id, data_hora, descricao) VALUES (?, ?, ?)",
                (paciente_id, data_hora, descricao),
            )
        return cur.lastrowid

    def remover_registro(self, registro_id):
        with self.conexao:
            self.conexao.execute("DELETE FROM registros WHERE id = ?", (registro_id,))

    def listar_registros(self, paciente_id):
        
        return [
            dict(l)
            for l in self.conexao.execute(
                "SELECT * FROM registros WHERE paciente_id = ?", (paciente_id,)
            )
        ]
