# Arquitetura Medallion - Pipeline de Dados

> Os arquivos em `01-bronze-raw/`, `02-silver-validated/` e `03-gold-enriched/` são dados de exemplo versionados para que o resultado de cada camada possa ser inspecionado sem rodar o pipeline.

Pipeline de dados implementando a arquitetura Medallion (Bronze -> Silver -> Gold) para processamento de dados de usuários e produtos.

## Estrutura do Projeto

```
medallion-architecture/
├── 01-bronze-raw/                    # Camada Bronze - Dados Raw
│   ├── users.csv                     # Dados originais de usuários
│   ├── products.json                 # Dados originais de produtos
│   └── users_with_addresses.json     # Usuários enriquecidos com endereços
├── 02-silver-validated/              # Camada Silver - Dados Validados
│   ├── users_normalized.parquet      # Usuários validados (Parquet)
│   ├── users_normalized.json         # Usuários validados (JSON)
│   ├── users_quality_report.json     # Relatório de qualidade de usuários
│   ├── products_normalized.parquet   # Produtos validados (Parquet)
│   ├── products_normalized.json      # Produtos validados (JSON)
│   └── products_quality_report.json  # Relatório de qualidade de produtos
├── 03-gold-enriched/                 # Camada Gold - Dados Analíticos
│   ├── dimensions/                   # Tabelas Dimensionais
│   │   ├── dim_users.parquet        # Dimensão de usuários enriquecida
│   │   ├── dim_products.parquet     # Dimensão de produtos com hierarquias
│   │   ├── dim_geography.parquet    # Dimensão geográfica do Brasil
│   │   └── dim_time.parquet         # Dimensão temporal com sazonalidade
│   ├── facts/                       # Tabelas Fato
│   │   ├── fact_daily_metrics.parquet      # Métricas diárias
│   │   └── fact_product_performance.parquet # Performance de produtos
│   ├── aggregations/                # Dados Pré-agregados
│   │   ├── monthly_summary.json     # Resumo mensal
│   │   └── quarterly_trends.json    # Tendências trimestrais
│   ├── business_views/              # Visões de Negócio
│   │   ├── executive_dashboard.json # Dashboard executivo
│   │   └── operational_metrics.json # Métricas operacionais
│   └── ml_features/                 # Features para Machine Learning
│       ├── customer_segments.parquet # Segmentação de clientes
│       └── product_recommendations.parquet # Features de recomendação
├── src/                             # Código Fonte
│   ├── bronze/                      # Scripts da camada Bronze
│   │   └── get_data.py             # Extração e enriquecimento de dados
│   ├── silver/                      # Scripts da camada Silver
│   │   ├── normalize_to_silver.py  # Normalização e validação
│   │   └── ingest_to_postgres.py   # Ingestão no PostgreSQL
│   ├── gold/                        # Scripts da camada Gold
│   │   └── gold_ideal_standalone.py # Modelagem dimensional (versão standalone)
│   ├── config/                      # Configurações
│   │   └── settings.py             # Configurações centralizadas
│   └── utils/                       # Utilitários
├── sql/                             # Scripts SQL
│   ├── 01_create_schemas.sql        # Criação de schemas
│   ├── 02_create_silver_tables.sql  # Tabelas da camada Silver
│   └── 03_create_gold_tables.sql    # Tabelas da camada Gold
├── scripts/                         # Scripts de configuração
│   └── docker-compose.yml          # PostgreSQL e pgAdmin
├── docs/                            # Documentação da camada Gold
├── process_gold_dimensional.py     # Processamento Gold (script principal)
├── run_pipeline.py                 # Orquestrador completo do pipeline
└── requirements.txt                # Dependências Python
```

## Instalação e Configuração

### 1. Requisitos

- Python 3.8+
- Docker Desktop
- Git

### 2. Instalação das Dependências

```bash
pip install -r requirements.txt
```

### 3. Configuração do Banco de Dados

#### Iniciar PostgreSQL com Docker:
```bash
cd scripts
docker compose up -d
```

#### Acessos (credenciais apenas para desenvolvimento local):
- **PostgreSQL**: localhost:5432
  - Database: medallion_db
  - Usuario: admin
  - Senha: admin123
- **pgAdmin**: http://localhost:5050
  - Email: admin@admin.com
  - Senha: admin123

### 4. Configuração de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Caminhos dos dados
BRONZE_DATA_PATH=01-bronze-raw
SILVER_DATA_PATH=02-silver-validated
GOLD_DATA_PATH=03-gold-enriched

# Configuração do banco
DB_HOST=localhost
DB_PORT=5432
DB_NAME=medallion_db
DB_USER=admin
DB_PASSWORD=admin123

# Logging
LOG_LEVEL=INFO
LOG_PATH=logs
```

## Execução do Pipeline

### Pipeline Completo (Bronze -> Silver -> Gold)

```bash
python run_pipeline.py
```

### Execução por Camadas

#### 1. Camada Bronze (Extração de Dados)
```bash
python src/bronze/get_data.py
```

#### 2. Camada Silver (Validação e Normalização)
```bash
python src/silver/normalize_to_silver.py
```

#### 3. Ingestão no PostgreSQL
```bash
python src/silver/ingest_to_postgres.py
```

#### 4. Camada Gold (Modelagem Dimensional)
```bash
python process_gold_dimensional.py
```

## Arquitetura de Dados

### Camada Bronze (Raw)
- **Objetivo**: Armazenar dados brutos sem transformação
- **Formatos**: CSV, JSON
- **Fontes**: 
  - Arquivo CSV de usuários
  - API ViaCEP para enriquecimento de endereços
  - Arquivo JSON de produtos

### Camada Silver (Validated)
- **Objetivo**: Dados limpos, validados e normalizados
- **Formatos**: Parquet (otimizado), JSON (compatibilidade)
- **Validações**:
  - **Usuários**: Email, telefone, CEP, data de nascimento, gênero
  - **Produtos**: Preço, estoque, avaliação, categoria, tags
- **Transformações**:
  - Normalização de telefones
  - Cálculo de idade
  - Categorização de preços
  - Validação de disponibilidade

### Camada Gold (Enriched)
- **Objetivo**: Dados analíticos otimizados para consumo
- **Estrutura**: Modelagem dimensional (Star Schema)
- **Componentes**:
  - **Dimensões**: Usuários, Produtos, Geografia, Tempo
  - **Fatos**: Métricas diárias, Performance de produtos
  - **Agregações**: Resumos mensais e trimestrais
  - **Visões de Negócio**: Dashboards executivos e operacionais
  - **ML Features**: Dados preparados para Machine Learning

## Validações e Qualidade de Dados

### Usuários
- **Email**: Formato válido
- **Telefone**: Normalização (11) 9XXXX-XXXX
- **CEP**: Formato 00000-000 e validação via ViaCEP
- **Data de Nascimento**: Formato válido e idade calculada
- **Gênero**: Normalização (Masculino/Feminino)

### Produtos
- **Preço**: Valores positivos
- **Estoque**: Números inteiros não negativos
- **Avaliação**: Escala 1-5
- **Categoria**: Padronização e hierarquia
- **Tags**: Normalização e limpeza

### Relatórios de Qualidade
- Taxa de validação por campo
- Distribuição de erros
- Estatísticas descritivas
- Recomendações de melhoria

## Métricas e KPIs

### KPIs Principais
- Total de usuários e produtos
- Receita potencial (preço × estoque)
- Ticket médio
- Avaliação média geral
- Taxa de produtos ativos

### Segmentações
- **Usuários**: Por região, faixa etária, gênero, poder de compra
- **Produtos**: Por categoria, faixa de preço, rating, disponibilidade

### Análises Dimensionais
- **Geografia**: Distribuição por estados e regiões
- **Temporal**: Sazonalidade comercial, tendências
- **Demográfica**: Perfis de usuários e comportamentos
- **Performance**: Produtos top e oportunidades

## Banco de Dados

### Schemas
- **Silver**: Dados validados espelhando os Parquets
- **Gold**: Agregações e métricas para consultas rápidas

### Tabelas Silver
- `silver.users`: Usuários validados
- `silver.products`: Produtos validados

### Tabelas Gold
- `gold.daily_metrics`: Métricas diárias consolidadas
- `gold.user_demographics`: Demografia de usuários
- `gold.product_summary`: Resumo de produtos

## Features para Machine Learning

### Segmentação de Clientes
- Encoding de variáveis categóricas
- Normalização de idades
- Features geográficas

### Recomendação de Produtos
- Normalização de preços
- Encoding de categorias
- Features de avaliação

## Logging e Monitoramento

### Níveis de Log
- **INFO**: Progresso normal do pipeline
- **WARNING**: Dados com problemas menores
- **ERROR**: Falhas que impedem processamento

### Localização
- Logs salvos em `logs/` por camada
- Formato timestamp + nível + mensagem

## Performance

### Otimizações Implementadas
- **Parquet**: Formato colunar comprimido
- **Tipos otimizados**: Int64, Int16, category, datetime
- **Indexação**: Colunas de chave para joins rápidos
- **Pré-agregação**: Métricas calculadas antecipadamente

