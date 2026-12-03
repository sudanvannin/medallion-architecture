#!/usr/bin/env python3
"""
Processamento da Camada Gold com Modelagem Dimensional
Implementa a estrutura completa de data warehouse para análises de negócio
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Semente fixa: as datas de lançamento simuladas saem iguais a cada execução
RANDOM_SEED = 42

def create_gold_dimensional():
    """Cria estrutura dimensional completa para a camada Gold"""

    # Configurar caminhos
    silver_path = Path("02-silver-validated")
    gold_path = Path("03-gold-enriched")

    # Criar estrutura dimensional
    dimensions_path = gold_path / "dimensions"
    facts_path = gold_path / "facts"
    aggregations_path = gold_path / "aggregations"
    business_views_path = gold_path / "business_views"
    ml_features_path = gold_path / "ml_features"

    # Criar diretórios
    for path in [dimensions_path, facts_path, aggregations_path,
                 business_views_path, ml_features_path]:
        path.mkdir(parents=True, exist_ok=True)

    logger.info("=== INICIANDO PROCESSAMENTO GOLD DIMENSIONAL ===")

    # Carregar dados Silver
    users_parquet = silver_path / "users_normalized.parquet"
    products_parquet = silver_path / "products_normalized.parquet"

    users_df = pd.read_parquet(users_parquet) if users_parquet.exists() else pd.DataFrame()
    products_df = pd.read_parquet(products_parquet) if products_parquet.exists() else pd.DataFrame()

    logger.info(f"Dados carregados: {len(users_df)} usuários, {len(products_df)} produtos")

    # 1. CRIAR DIMENSÕES
    logger.info("Criando dimensões...")

    # Dimensão de Usuários Enriquecida
    if not users_df.empty:
        dim_users = users_df.copy()

        # Faixa etária
        dim_users['faixa_etaria'] = pd.cut(dim_users['idade'],
                                          bins=[0, 25, 35, 45, 55, 100],
                                          labels=['18-25', '26-35', '36-45', '46-55', '55+'])

        # Segmentação demográfica
        def classify_segment(row):
            if row['idade'] < 30:
                return f"Jovem {row['genero']}"
            elif row['idade'] < 50:
                return f"Adulto {row['genero']}"
            else:
                return "Senior"

        dim_users['segmento_demografico'] = dim_users.apply(classify_segment, axis=1)

        # Poder de compra por região
        poder_compra_map = {
            'Sudeste': 'Alto', 'Sul': 'Alto', 'Centro-Oeste': 'Médio',
            'Nordeste': 'Médio', 'Norte': 'Baixo'
        }
        dim_users['poder_compra_estimado'] = dim_users['regiao'].map(poder_compra_map).fillna('Médio')
        dim_users['data_criacao'] = datetime.now()

        # Salvar
        dim_users.to_parquet(dimensions_path / "dim_users.parquet", index=False)
        logger.info("✓ dim_users.parquet criado")

    # Dimensão de Produtos Enriquecida
    if not products_df.empty:
        dim_products = products_df.copy()

        # Hierarquia de categorias
        categoria_hierarchy = {
            'Eletrônicos': {'subcategoria': 'Tecnologia', 'linha': 'Consumer Electronics'},
            'Informática': {'subcategoria': 'Tecnologia', 'linha': 'Computing'},
            'Esportes': {'subcategoria': 'Lifestyle', 'linha': 'Sports & Recreation'},
            'Livros': {'subcategoria': 'Educação', 'linha': 'Publishing'},
            'Casa e Cozinha': {'subcategoria': 'Home', 'linha': 'Home & Garden'},
            'Móveis': {'subcategoria': 'Home', 'linha': 'Furniture'},
            'Beleza': {'subcategoria': 'Lifestyle', 'linha': 'Personal Care'},
            'Games': {'subcategoria': 'Entretenimento', 'linha': 'Gaming'},
            'Acessórios': {'subcategoria': 'Lifestyle', 'linha': 'Accessories'},
            'Eletrodomésticos': {'subcategoria': 'Home', 'linha': 'Appliances'}
        }

        dim_products['subcategoria'] = dim_products['categoria'].map(
            lambda x: categoria_hierarchy.get(x, {}).get('subcategoria', 'Outros')
        )
        dim_products['linha_produto'] = dim_products['categoria'].map(
            lambda x: categoria_hierarchy.get(x, {}).get('linha', 'Diversos')
        )

        # Classificação de rating
        dim_products['rating_class'] = pd.cut(dim_products['avaliacao'],
                                             bins=[0, 3, 4, 4.5, 5],
                                             labels=['Baixo', 'Médio', 'Alto', 'Excelente'])

        dim_products['status_ativo'] = dim_products['disponivel']
        # Data de lançamento simulada (o dataset de origem não traz essa informação)
        rng = np.random.default_rng(RANDOM_SEED)
        dim_products['data_lancamento'] = datetime.now() - pd.to_timedelta(rng.integers(30, 365, len(dim_products)), unit='D')

        # Salvar
        dim_products.to_parquet(dimensions_path / "dim_products.parquet", index=False)
        logger.info("✓ dim_products.parquet criado")

    # Dimensão Geografia
    geo_data = {
        'AC': {'regiao': 'Norte', 'capital': 'Rio Branco', 'populacao': 881935},
        'AL': {'regiao': 'Nordeste', 'capital': 'Maceió', 'populacao': 3337357},
        'AP': {'regiao': 'Norte', 'capital': 'Macapá', 'populacao': 845731},
        'AM': {'regiao': 'Norte', 'capital': 'Manaus', 'populacao': 4144597},
        'BA': {'regiao': 'Nordeste', 'capital': 'Salvador', 'populacao': 14873064},
        'CE': {'regiao': 'Nordeste', 'capital': 'Fortaleza', 'populacao': 9132078},
        'DF': {'regiao': 'Centro-Oeste', 'capital': 'Brasília', 'populacao': 3015268},
        'ES': {'regiao': 'Sudeste', 'capital': 'Vitória', 'populacao': 4018650},
        'GO': {'regiao': 'Centro-Oeste', 'capital': 'Goiânia', 'populacao': 7018354},
        'MA': {'regiao': 'Nordeste', 'capital': 'São Luís', 'populacao': 7075181},
        'MT': {'regiao': 'Centro-Oeste', 'capital': 'Cuiabá', 'populacao': 3484466},
        'MS': {'regiao': 'Centro-Oeste', 'capital': 'Campo Grande', 'populacao': 2778986},
        'MG': {'regiao': 'Sudeste', 'capital': 'Belo Horizonte', 'populacao': 21168791},
        'PA': {'regiao': 'Norte', 'capital': 'Belém', 'populacao': 8602865},
        'PB': {'regiao': 'Nordeste', 'capital': 'João Pessoa', 'populacao': 4018127},
        'PR': {'regiao': 'Sul', 'capital': 'Curitiba', 'populacao': 11433957},
        'PE': {'regiao': 'Nordeste', 'capital': 'Recife', 'populacao': 9557071},
        'PI': {'regiao': 'Nordeste', 'capital': 'Teresina', 'populacao': 3273227},
        'RJ': {'regiao': 'Sudeste', 'capital': 'Rio de Janeiro', 'populacao': 17264943},
        'RN': {'regiao': 'Nordeste', 'capital': 'Natal', 'populacao': 3506853},
        'RS': {'regiao': 'Sul', 'capital': 'Porto Alegre', 'populacao': 11377239},
        'RO': {'regiao': 'Norte', 'capital': 'Porto Velho', 'populacao': 1777225},
        'RR': {'regiao': 'Norte', 'capital': 'Boa Vista', 'populacao': 605761},
        'SC': {'regiao': 'Sul', 'capital': 'Florianópolis', 'populacao': 7164788},
        'SP': {'regiao': 'Sudeste', 'capital': 'São Paulo', 'populacao': 45919049},
        'SE': {'regiao': 'Nordeste', 'capital': 'Aracaju', 'populacao': 2298696},
        'TO': {'regiao': 'Norte', 'capital': 'Palmas', 'populacao': 1572866}
    }

    dim_geography = pd.DataFrame.from_dict(geo_data, orient='index').reset_index()
    dim_geography.rename(columns={'index': 'uf'}, inplace=True)

    # Adicionar métricas econômicas
    pib_per_capita_map = {
        'Norte': 25000, 'Nordeste': 20000, 'Centro-Oeste': 35000,
        'Sudeste': 45000, 'Sul': 40000
    }
    dim_geography['pib_per_capita_estimado'] = dim_geography['regiao'].map(pib_per_capita_map)

    dim_geography.to_parquet(dimensions_path / "dim_geography.parquet", index=False)
    logger.info("✓ dim_geography.parquet criado")

    # Dimensão Tempo: de 2024 até o fim do ano seguinte, para cobrir a data das tabelas fato
    start_date = datetime(2024, 1, 1)
    end_date = datetime(datetime.now().year + 1, 12, 31)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')

    dim_time = pd.DataFrame({'data': date_range})
    dim_time['ano'] = dim_time['data'].dt.year
    dim_time['mes'] = dim_time['data'].dt.month
    dim_time['dia'] = dim_time['data'].dt.day
    dim_time['dia_semana'] = dim_time['data'].dt.day_name()
    dim_time['trimestre'] = dim_time['data'].dt.quarter
    dim_time['eh_fim_semana'] = dim_time['data'].dt.weekday >= 5

    # Sazonalidade comercial
    dim_time['periodo_comercial'] = dim_time['mes'].map({
        12: 'Natal', 1: 'Janeiro', 2: 'Carnaval', 3: 'Outono',
        4: 'Outono', 5: 'Dia das Mães', 6: 'Inverno', 7: 'Férias',
        8: 'Dia dos Pais', 9: 'Primavera', 10: 'Dia das Crianças',
        11: 'Black Friday'
    })

    dim_time.to_parquet(dimensions_path / "dim_time.parquet", index=False)
    logger.info("✓ dim_time.parquet criado")

    # 2. CRIAR TABELAS FATO
    logger.info("Criando tabelas fato...")

    # Fato Métricas Diárias
    today = datetime.now().date()
    fact_daily = {
        'data': today,
        'total_usuarios': len(users_df),
        'total_produtos': len(products_df),
        'produtos_ativos': len(products_df[products_df['disponivel'] == True]) if not products_df.empty else 0,
        'valor_inventario': float((products_df['preco'] * products_df['estoque']).sum()) if not products_df.empty else 0,
        'ticket_medio': float(products_df['preco'].mean()) if not products_df.empty else 0,
        'avaliacao_media_geral': float(products_df['avaliacao'].mean()) if not products_df.empty else 0,
        'data_processamento': datetime.now()
    }

    pd.DataFrame([fact_daily]).to_parquet(facts_path / "fact_daily_metrics.parquet", index=False)
    logger.info("✓ fact_daily_metrics.parquet criado")

    # Fato Performance de Produtos
    if not products_df.empty:
        fact_products = products_df.copy()
        fact_products['data_snapshot'] = datetime.now().date()
        fact_products['receita_potencial'] = fact_products['preco'] * fact_products['estoque']

        # Score de performance
        def calc_performance_score(row):
            score = 0
            if row['avaliacao'] >= 4.5: score += 40
            elif row['avaliacao'] >= 4.0: score += 30
            elif row['avaliacao'] >= 3.5: score += 20
            else: score += 10

            if row['disponivel']: score += 30

            if row['faixa_preco'] == 'Premium': score += 30
            elif row['faixa_preco'] == 'Alto': score += 25
            elif row['faixa_preco'] == 'Médio': score += 20
            else: score += 15

            return score

        fact_products['performance_score'] = fact_products.apply(calc_performance_score, axis=1)

        fact_products.to_parquet(facts_path / "fact_product_performance.parquet", index=False)
        logger.info("✓ fact_product_performance.parquet criado")

    # 3. CRIAR AGREGAÇÕES
    logger.info("Criando agregações...")

    # Resumo Mensal
    monthly_summary = {
        'periodo': 'mensal',
        'data_referencia': datetime.now().strftime('%Y-%m'),
        'kpis': {
            'total_usuarios': len(users_df),
            'total_produtos': len(products_df),
            'valor_inventario': float((products_df['preco'] * products_df['estoque']).sum()) if not products_df.empty else 0,
            'ticket_medio': float(products_df['preco'].mean()) if not products_df.empty else 0
        },
        'segmentacao': {
            'usuarios_por_regiao': users_df['regiao'].value_counts().to_dict() if not users_df.empty else {},
            'produtos_por_categoria': products_df['categoria'].value_counts().to_dict() if not products_df.empty else {},
            'produtos_por_faixa_preco': products_df['faixa_preco'].value_counts().to_dict() if not products_df.empty else {}
        },
        'data_processamento': datetime.now().isoformat()
    }

    with open(aggregations_path / "monthly_summary.json", 'w', encoding='utf-8') as f:
        json.dump(monthly_summary, f, ensure_ascii=False, indent=2, default=str)
    logger.info("✓ monthly_summary.json criado")

    # Tendências trimestrais: sem histórico de vendas, os percentuais são ilustrativos
    quarterly_trends = {
        'periodo': 'trimestral',
        'trimestre_atual': f"{datetime.now().year}-Q{(datetime.now().month-1)//3 + 1}",
        'crescimento_usuarios': 15.5,
        'crescimento_produtos': 8.2,
        'variacao_ticket_medio': 3.1,
        'data_processamento': datetime.now().isoformat()
    }

    with open(aggregations_path / "quarterly_trends.json", 'w', encoding='utf-8') as f:
        json.dump(quarterly_trends, f, ensure_ascii=False, indent=2, default=str)
    logger.info("✓ quarterly_trends.json criado")

    # 4. CRIAR VISÕES DE NEGÓCIO
    logger.info("Criando visões de negócio...")

    # Dashboard Executivo
    executive_dashboard = {
        'kpis_principais': {
            'total_usuarios': len(users_df),
            'total_produtos': len(products_df),
            'receita_potencial': float((products_df['preco'] * products_df['estoque']).sum()) if not products_df.empty else 0,
            'produtos_top_rating': len(products_df[products_df['avaliacao'] >= 4.5]) if not products_df.empty else 0
        },
        'alertas': [
            {
                'tipo': 'Estoque',
                'severidade': 'Alta',
                'descricao': f"{len(products_df[products_df['disponivel'] == False])} produtos sem estoque" if not products_df.empty else "0 produtos sem estoque",
                'acao_recomendada': 'Revisar política de reposição'
            }
        ],
        'oportunidades': [
            {
                'tipo': 'Expansão Geográfica',
                'descricao': f"Região {users_df['regiao'].value_counts().index[0]} tem maior concentração" if not users_df.empty else "Análise pendente",
                'potencial': 'Alto'
            }
        ],
        'data_processamento': datetime.now().isoformat()
    }

    with open(business_views_path / "executive_dashboard.json", 'w', encoding='utf-8') as f:
        json.dump(executive_dashboard, f, ensure_ascii=False, indent=2, default=str)
    logger.info("✓ executive_dashboard.json criado")

    # Métricas Operacionais
    operational_metrics = {
        'gestao_estoque': {
            'produtos_sem_estoque': len(products_df[products_df['disponivel'] == False]) if not products_df.empty else 0,
            'produtos_estoque_baixo': len(products_df[products_df['estoque'] < 10]) if not products_df.empty else 0,
            'giro_estimado': 'Médio'
        },
        'performance_categoria': products_df.groupby('categoria', observed=False).agg({
            'preco': 'mean',
            'avaliacao': 'mean',
            'estoque': 'sum'
        }).to_dict() if not products_df.empty else {},
        'data_processamento': datetime.now().isoformat()
    }

    with open(business_views_path / "operational_metrics.json", 'w', encoding='utf-8') as f:
        json.dump(operational_metrics, f, ensure_ascii=False, indent=2, default=str)
    logger.info("✓ operational_metrics.json criado")

    # 5. CRIAR FEATURES PARA ML
    logger.info("Criando features para ML...")

    # Customer Segmentation Features
    if not users_df.empty:
        customer_features = users_df[['id', 'idade', 'genero', 'uf', 'regiao']].copy()
        customer_features['genero_encoded'] = customer_features['genero'].map({'Masculino': 1, 'Feminino': 0})
        customer_features['regiao_encoded'] = pd.Categorical(customer_features['regiao']).codes

        customer_features.to_parquet(ml_features_path / "customer_segments.parquet", index=False)
        logger.info("✓ customer_segments.parquet criado")

    # Product Recommendation Features
    if not products_df.empty:
        product_features = products_df[['id', 'categoria', 'preco', 'avaliacao', 'marca']].copy()

        # Normalização
        product_features['preco_normalized'] = (
            (product_features['preco'] - product_features['preco'].min()) /
            (product_features['preco'].max() - product_features['preco'].min())
        )
        product_features['categoria_encoded'] = pd.Categorical(product_features['categoria']).codes

        product_features.to_parquet(ml_features_path / "product_recommendations.parquet", index=False)
        logger.info("✓ product_recommendations.parquet criado")

    logger.info("=== PROCESSAMENTO GOLD DIMENSIONAL CONCLUÍDO ===")

    return True

def main():
    print("PROCESSAMENTO CAMADA GOLD DIMENSIONAL")
    print("Modelagem Star Schema para Analytics")
    print("="*50)

    try:
        success = create_gold_dimensional()

        if success:
            print("\nSUCESSO! Camada Gold Dimensional criada")
            print("\nEstrutura gerada:")
            print("03-gold-enriched/")
            print("├── dimensions/")
            print("│   ├── dim_users.parquet")
            print("│   ├── dim_products.parquet")
            print("│   ├── dim_geography.parquet")
            print("│   └── dim_time.parquet")
            print("├── facts/")
            print("│   ├── fact_daily_metrics.parquet")
            print("│   └── fact_product_performance.parquet")
            print("├── aggregations/")
            print("│   ├── monthly_summary.json")
            print("│   └── quarterly_trends.json")
            print("├── business_views/")
            print("│   ├── executive_dashboard.json")
            print("│   └── operational_metrics.json")
            print("└── ml_features/")
            print("    ├── customer_segments.parquet")
            print("    └── product_recommendations.parquet")

            print("\nCamada Gold com modelagem dimensional completa!")
            print("- Star Schema para performance de consultas")
            print("- Dados pré-agregados para dashboards")
            print("- Features preparadas para Machine Learning")
            print("- Visões de negócio específicas por usuário")
            print("- Formato Parquet otimizado para BI")

        else:
            print("FALHA na criação da camada Gold")
            sys.exit(1)

    except Exception as e:
        print(f"ERRO: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
