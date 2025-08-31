-- Tabela de usuários na camada Silver
CREATE TABLE IF NOT EXISTS silver.users (
    id BIGINT PRIMARY KEY,
    nome VARCHAR(255),
    email VARCHAR(255),
    telefone VARCHAR(20),
    cep VARCHAR(10),
    data_nascimento DATE,
    idade INTEGER,
    genero VARCHAR(20),
    logradouro TEXT,
    bairro VARCHAR(255),
    cidade VARCHAR(255),
    uf VARCHAR(2),
    regiao VARCHAR(50),
    ddd VARCHAR(3),
    data_processamento TIMESTAMP
);

-- Tabela de produtos na camada Silver
CREATE TABLE IF NOT EXISTS silver.products (
    id BIGINT PRIMARY KEY,
    nome VARCHAR(255),
    categoria VARCHAR(100),
    preco DECIMAL(10,2),
    marca VARCHAR(100),
    descricao TEXT,
    estoque INTEGER,
    avaliacao DECIMAL(2,1),
    tags TEXT[], -- Array de tags
    disponivel BOOLEAN,
    faixa_preco VARCHAR(20),
    data_processamento TIMESTAMP
);

-- Índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_users_uf ON silver.users(uf);
CREATE INDEX IF NOT EXISTS idx_users_cidade ON silver.users(cidade);
CREATE INDEX IF NOT EXISTS idx_users_idade ON silver.users(idade);
CREATE INDEX IF NOT EXISTS idx_users_genero ON silver.users(genero);

CREATE INDEX IF NOT EXISTS idx_products_categoria ON silver.products(categoria);
CREATE INDEX IF NOT EXISTS idx_products_marca ON silver.products(marca);
CREATE INDEX IF NOT EXISTS idx_products_faixa_preco ON silver.products(faixa_preco);
CREATE INDEX IF NOT EXISTS idx_products_disponivel ON silver.products(disponivel);

-- Comentários nas tabelas
COMMENT ON TABLE silver.users IS 'Usuários normalizados e validados da camada Silver';
COMMENT ON TABLE silver.products IS 'Produtos normalizados e validados da camada Silver';
