# Pipeline de Dados - Arquitetura Medallion

Este projeto implementa um pipeline de dados seguindo a arquitetura Medallion (Bronze -> Silver -> Gold) para processar dados de usuários e enriquecer com informações de endereço.

## 📁 Estrutura do Projeto

```
medallion-architecture/
├── 01-bronze-raw/              # Dados brutos
│   ├── users.csv              # Arquivo original de usuários
│   └── users_with_addresses.json  # Dados enriquecidos (gerado)
├── 02-silver-validated/        # Dados normalizados e validados
│   ├── users_normalized.json   # Usuários normalizados completos (gerado)
│   ├── users_normalized.parquet # Usuários válidos otimizados (gerado)
│   ├── users_quality_report.json # Relatório qualidade usuários (gerado)
│   ├── products_normalized.json # Produtos normalizados completos (gerado)
│   ├── products_normalized.parquet # Produtos válidos otimizados (gerado)
│   └── products_quality_report.json # Relatório qualidade produtos (gerado)
├── 03-gold-enriched/           # Dados agregados (futuro)
├── get_data.py                 # Script de coleta e enriquecimento
├── normalize_to_silver.py      # Script de normalização
├── run_pipeline.py             # Script principal do pipeline
└── requirements.txt            # Dependências do projeto
```

## 🚀 Como Usar

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Executar Pipeline Completo

```bash
python run_pipeline.py
```

### 3. Executar Scripts Individualmente

#### Script de Coleta de Dados (Bronze)
```bash
python get_data.py
```
- Lê o arquivo `01-bronze-raw/users.csv`
- Busca endereços via API ViaCEP para cada usuário
- Salva dados enriquecidos em `01-bronze-raw/users_with_addresses.json`

#### Script de Normalização (Silver)
```bash
python normalize_to_silver.py
```
- Lê dados enriquecidos da camada Bronze (usuários e produtos)
- Aplica validações e normalizações específicas para cada tipo
- Salva dados validados na camada Silver em formato Parquet otimizado

## 📊 O que cada script faz

### get_data.py - Coleta e Enriquecimento
- **Entrada**: `01-bronze-raw/users.csv`
- **Processo**: 
  - Lê dados dos usuários
  - Para cada CEP, busca dados de endereço na API ViaCEP
  - Combina dados do usuário com dados de endereço
- **Saída**: `01-bronze-raw/users_with_addresses.json`

### normalize_to_silver.py - Normalização e Validação
- **Entrada**: 
  - `01-bronze-raw/users_with_addresses.json`
  - `01-bronze-raw/products.json`
- **Processo**:
  - **Usuários**: Valida emails, CEPs, datas; normaliza telefones, gênero; calcula idade
  - **Produtos**: Valida preços, estoque, avaliações; normaliza categorias, tags; categoriza preços
  - Gera relatórios de qualidade específicos
- **Saída**: 
  - `02-silver-validated/users_normalized.json/parquet`
  - `02-silver-validated/products_normalized.json/parquet`
  - `02-silver-validated/users_quality_report.json`
  - `02-silver-validated/products_quality_report.json`

## 🔍 Validações Aplicadas

### Camada Silver - Usuários
- **Email**: Formato válido obrigatório
- **Nome**: Obrigatório, capitalizado
- **Telefone**: Normalizado com código do país
- **CEP**: Formato brasileiro válido (8 dígitos)
- **Data de Nascimento**: Formato válido entre 1900 e ano atual
- **Gênero**: Normalizado para "Masculino"/"Feminino"
- **Idade**: Calculada automaticamente

### Camada Silver - Produtos
- **Nome**: Obrigatório, capitalizado
- **Preço**: Obrigatório, valor positivo
- **Categoria**: Normalizada e padronizada
- **Estoque**: Valor não negativo
- **Avaliação**: Entre 0 e 5
- **Tags**: Normalizadas e limpas
- **Disponibilidade**: Calculada baseada no estoque
- **Faixa de Preço**: Categorizada (Baixo/Médio/Alto/Premium)

## 📈 Relatórios de Qualidade

### users_quality_report.json
- Total de usuários processados
- Número de registros válidos/inválidos
- Taxa de qualidade dos dados
- Erros por campo
- Distribuição por estado

### products_quality_report.json
- Total de produtos processados
- Número de registros válidos/inválidos
- Taxa de qualidade dos dados
- Erros por campo
- Distribuição por categoria
- Análise de faixas de preço
- Disponibilidade de estoque

## 🏗️ Arquitetura Medallion

### Bronze (Raw Data)
- Dados brutos como recebidos
- Mínima transformação
- Histórico completo mantido

### Silver (Validated Data)
- Dados limpos e validados
- Esquema consistente
- Qualidade de dados documentada

### Gold (Enriched Data)
- Dados agregados e otimizados
- Modelagem dimensional
- Pronto para análise e relatórios

## 🛠️ Tecnologias Utilizadas

- **Python 3.7+**
- **pandas**: Manipulação de dados
- **requests**: Chamadas para API ViaCEP
- **pyarrow**: Suporte a formato Parquet
- **pathlib**: Manipulação de caminhos
- **re**: Expressões regulares para validação

## 🚀 Vantagens do Formato Parquet

Os dados validados são salvos em formato Parquet, que oferece:
- **Compressão eficiente**: Arquivo menor que CSV/JSON
- **Tipos de dados otimizados**: Preserva tipos nativos (int, datetime, category)
- **Leitura rápida**: Acesso eficiente para análises
- **Compatibilidade**: Funciona com Spark, Dask, Pandas
- **Schema preservado**: Metadados dos tipos de dados inclusos

## 📝 Logs e Monitoramento

Os scripts fornecem logs detalhados:
- Progresso do processamento
- Erros de validação por usuário
- Estatísticas de qualidade
- Tempo de execução

## 🔄 Próximos Passos (Gold Layer)

- Agregações por estado/região
- Análise demográfica
- Métricas de qualidade histórica
- Dashboard de monitoramento
