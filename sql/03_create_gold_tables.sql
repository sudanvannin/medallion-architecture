-- Tabela de métricas de usuários por estado
CREATE TABLE IF NOT EXISTS gold.user_metrics_by_state (
    uf VARCHAR(2) PRIMARY KEY,
    total_usuarios INTEGER,
    idade_media DECIMAL(5,2),
    usuarios_masculinos INTEGER,
    usuarios_femininos INTEGER,
    percentual_masculino DECIMAL(5,2),
    percentual_feminino DECIMAL(5,2),
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de métricas de produtos por categoria
CREATE TABLE IF NOT EXISTS gold.product_metrics_by_category (
    categoria VARCHAR(100) PRIMARY KEY,
    total_produtos INTEGER,
    preco_medio DECIMAL(10,2),
    preco_minimo DECIMAL(10,2),
    preco_maximo DECIMAL(10,2),
    avaliacao_media DECIMAL(3,2),
    produtos_disponiveis INTEGER,
    produtos_indisponiveis INTEGER,
    percentual_disponibilidade DECIMAL(5,2),
    estoque_total INTEGER,
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de análise de faixa etária vs consumo
CREATE TABLE IF NOT EXISTS gold.age_consumption_analysis (
    faixa_etaria VARCHAR(20),
    regiao VARCHAR(50),
    total_usuarios INTEGER,
    categoria_preferida VARCHAR(100),
    ticket_medio DECIMAL(10,2),
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (faixa_etaria, regiao)
);

-- Tabela de ranking de marcas
CREATE TABLE IF NOT EXISTS gold.brand_ranking (
    rank_position INTEGER,
    marca VARCHAR(100),
    total_produtos INTEGER,
    preco_medio DECIMAL(10,2),
    avaliacao_media DECIMAL(3,2),
    receita_potencial DECIMAL(15,2),
    categoria_principal VARCHAR(100),
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (rank_position)
);

-- Tabela de métricas gerais do negócio
CREATE TABLE IF NOT EXISTS gold.business_metrics (
    metric_date DATE PRIMARY KEY,
    total_usuarios INTEGER,
    total_produtos INTEGER,
    total_categorias INTEGER,
    total_marcas INTEGER,
    valor_inventario DECIMAL(15,2),
    produtos_sem_estoque INTEGER,
    usuarios_por_regiao JSONB,
    produtos_por_faixa_preco JSONB,
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para performance
CREATE INDEX IF NOT EXISTS idx_user_metrics_uf ON gold.user_metrics_by_state(uf);
CREATE INDEX IF NOT EXISTS idx_product_metrics_categoria ON gold.product_metrics_by_category(categoria);
CREATE INDEX IF NOT EXISTS idx_age_analysis_faixa ON gold.age_consumption_analysis(faixa_etaria);
CREATE INDEX IF NOT EXISTS idx_brand_ranking_position ON gold.brand_ranking(rank_position);
CREATE INDEX IF NOT EXISTS idx_business_metrics_date ON gold.business_metrics(metric_date);

-- Comentários nas tabelas
COMMENT ON TABLE gold.user_metrics_by_state IS 'Métricas agregadas de usuários por estado';
COMMENT ON TABLE gold.product_metrics_by_category IS 'Métricas agregadas de produtos por categoria';
COMMENT ON TABLE gold.age_consumption_analysis IS 'Análise de consumo por faixa etária e região';
COMMENT ON TABLE gold.brand_ranking IS 'Ranking de marcas por performance';
COMMENT ON TABLE gold.business_metrics IS 'Métricas gerais do negócio por data';
