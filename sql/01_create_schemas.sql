-- Criação dos schemas para organizar as camadas
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

-- Comentários nos schemas
COMMENT ON SCHEMA silver IS 'Camada Silver - Dados limpos e validados';
COMMENT ON SCHEMA gold IS 'Camada Gold - Dados agregados e enriquecidos para análise';


