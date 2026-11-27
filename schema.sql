-- Esquema do banco (SQLite). É executado automaticamente ao iniciar o sistema.

CREATE TABLE IF NOT EXISTS pacientes (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  TEXT    NOT NULL,
    idade INTEGER NOT NULL CHECK (idade >= 0)
);

-- Fila de atendimento persistida: o id cresce na ordem de chegada (FIFO).
CREATE TABLE IF NOT EXISTS fila (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL UNIQUE
                REFERENCES pacientes(id) ON DELETE CASCADE
);

-- Prontuário: um registro por atendimento.
CREATE TABLE IF NOT EXISTS registros (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    paciente_id INTEGER NOT NULL
                REFERENCES pacientes(id) ON DELETE CASCADE,
    data_hora   TEXT    NOT NULL,
    descricao   TEXT    NOT NULL
);
