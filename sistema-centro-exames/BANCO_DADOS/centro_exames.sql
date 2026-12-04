-- ============================================================
--  Sistema de Gestão de Centro de Exames Médicos
--  Script de criação do banco de dados MySQL (com dados de teste)
--
--  Banco:   centro_exames
--  Usuário: centro_user
--  Senha:   centro123
--
--  Login de teste do sistema:  admin / admin123
-- ============================================================

DROP DATABASE IF EXISTS centro_exames;
CREATE DATABASE centro_exames CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE centro_exames;

-- Usuário do banco usado pela aplicação (JDBC)
CREATE USER IF NOT EXISTS 'centro_user'@'localhost' IDENTIFIED BY 'centro123';
GRANT ALL PRIVILEGES ON centro_exames.* TO 'centro_user'@'localhost';
FLUSH PRIVILEGES;

-- ------------------------------------------------------------
--  Tabelas
-- ------------------------------------------------------------
CREATE TABLE usuario (
    IdUsuario  INT          NOT NULL AUTO_INCREMENT,
    nome       VARCHAR(100) NOT NULL,
    username   VARCHAR(30)  NOT NULL,
    senha_hash CHAR(64)     NOT NULL,   -- SHA2-256 da senha
    ativo      TINYINT(1)   NOT NULL DEFAULT 1,
    PRIMARY KEY (IdUsuario),
    UNIQUE KEY uk_usuario_username (username)
) ENGINE=InnoDB;

CREATE TABLE especialidade (
    IdEspecialidade   INT          NOT NULL AUTO_INCREMENT,
    NomeEspecialidade VARCHAR(100) NOT NULL,
    descricao         VARCHAR(255) NULL,
    PRIMARY KEY (IdEspecialidade),
    UNIQUE KEY uk_especialidade_nome (NomeEspecialidade)
) ENGINE=InnoDB;

CREATE TABLE medico (
    id               INT           NOT NULL AUTO_INCREMENT,
    nome             VARCHAR(100)  NOT NULL,
    email            VARCHAR(100)  NOT NULL,
    valor_consulta   DECIMAL(8,2)  NOT NULL,
    crm              INT           NOT NULL,
    cpf              CHAR(11)      NOT NULL,
    especialidade_id INT           NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_medico_cpf (cpf),
    UNIQUE KEY uk_medico_crm (crm),
    CONSTRAINT fk_medico_especialidade FOREIGN KEY (especialidade_id)
        REFERENCES especialidade (IdEspecialidade)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  Dados de teste
-- ------------------------------------------------------------
INSERT INTO usuario (nome, username, senha_hash, ativo) VALUES
('Administrador do Sistema', 'admin',  SHA2('admin123', 256), 1),
('Recepcionista Maria',      'maria',  SHA2('maria123', 256), 1),
('Usuário Inativo (teste)',  'inativo', SHA2('inativo1', 256), 0);

INSERT INTO especialidade (NomeEspecialidade, descricao) VALUES
('Cardiologia', 'Exames do coração: eletrocardiograma, ecocardiograma e teste ergométrico'),
('Radiologia', 'Exames de imagem: raio-X, tomografia e ressonância magnética'),
('Ortopedia', 'Avaliação de ossos, músculos e articulações'),
('Dermatologia', 'Exames da pele, dermatoscopia e biópsias'),
('Neurologia', 'Eletroencefalograma e avaliação do sistema nervoso'),
('Oftalmologia', 'Exames de vista, fundo de olho e tonometria');

INSERT INTO medico (nome, email, valor_consulta, crm, cpf, especialidade_id) VALUES
('Dr. Carlos Eduardo Almeida', 'carlos.almeida@centroexames.com', 350.00, 10234, '44771278202', 1),
('Dra. Fernanda Lima Souza', 'fernanda.souza@centroexames.com', 420.00, 20871, '26197306948', 2),
('Dr. Ricardo Nogueira', 'ricardo.nogueira@centroexames.com', 280.00, 31542, '52393849912', 3),
('Dra. Juliana Prado Ramos', 'juliana.ramos@centroexames.com', 300.00, 45678, '79893557283', 4),
('Dr. Marcelo Teixeira', 'marcelo.teixeira@centroexames.com', 500.00, 52390, '15184715606', 5),
('Dra. Patrícia Mendes', 'patricia.mendes@centroexames.com', 260.00, 61025, '17777786890', 6),
('Dr. André Luiz Barbosa', 'andre.barbosa@centroexames.com', 380.00, 73418, '98183655343', 1),
('Dra. Camila Rocha Duarte', 'camila.duarte@centroexames.com', 450.00, 84763, '67539892269', 2);
