import pandas as pd
import json
from sqlalchemy import create_engine, text
from pathlib import Path
import logging
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PostgreSQLIngestor:
    """
    Classe para ingestão de dados da camada Silver para PostgreSQL
    """
    
    def __init__(self):
        self.silver_path = Path("02-silver-validated")
        
        # Configuração da conexão PostgreSQL
        self.db_config = {
            'host': 'localhost',
            'port': '5432',
            'database': 'medallion_db',
            'username': 'admin',
            'password': 'admin123'
        }
        
        # String de conexão
        self.connection_string = f"postgresql://{self.db_config['username']}:{self.db_config['password']}@{self.db_config['host']}:{self.db_config['port']}/{self.db_config['database']}"
        
        self.engine = None
    
    def connect_database(self):
        """Conecta ao banco PostgreSQL"""
        try:
            self.engine = create_engine(self.connection_string)
            # Testa a conexão
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Conexão com PostgreSQL estabelecida com sucesso")
            return True
        except Exception as e:
            logger.error(f"Erro ao conectar no PostgreSQL: {e}")
            return False
    
    def create_schemas_and_tables(self):
        """Cria schemas e tabelas se não existirem"""
        try:
            with self.engine.connect() as conn:
                # Criar schemas
                conn.execute(text("CREATE SCHEMA IF NOT EXISTS silver"))
                conn.execute(text("CREATE SCHEMA IF NOT EXISTS gold"))
                conn.commit()
                
                # Criar tabela de usuários
                users_table_sql = """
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
                )
                """
                
                # Criar tabela de produtos
                products_table_sql = """
                CREATE TABLE IF NOT EXISTS silver.products (
                    id BIGINT PRIMARY KEY,
                    nome VARCHAR(255),
                    categoria VARCHAR(100),
                    preco DECIMAL(10,2),
                    marca VARCHAR(100),
                    descricao TEXT,
                    estoque INTEGER,
                    avaliacao DECIMAL(2,1),
                    tags TEXT[],
                    disponivel BOOLEAN,
                    faixa_preco VARCHAR(20),
                    data_processamento TIMESTAMP
                )
                """
                
                conn.execute(text(users_table_sql))
                conn.execute(text(products_table_sql))
                conn.commit()
                
                logger.info("Schemas e tabelas criados/verificados com sucesso")
                
        except Exception as e:
            logger.error(f"Erro ao criar schemas e tabelas: {e}")
            raise
    
    def load_users_data(self):
        """Carrega dados de usuários para PostgreSQL"""
        try:
            logger.info("Iniciando ingestão de dados de usuários...")
            
            # Tentar carregar arquivo Parquet primeiro
            parquet_file = self.silver_path / "users_normalized.parquet"
            json_file = self.silver_path / "users_normalized.json"
            
            if parquet_file.exists():
                logger.info("Carregando dados de usuários do arquivo Parquet")
                df = pd.read_parquet(parquet_file)
            elif json_file.exists():
                logger.info("Carregando dados de usuários do arquivo JSON")
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Filtrar apenas registros válidos
                valid_data = [user for user in data if user.get('validacao_ok', False)]
                df = pd.DataFrame(valid_data)
                
                # Remover colunas de metadados
                columns_to_remove = ['validacao_ok', 'erros_validacao']
                df = df.drop(columns=[col for col in columns_to_remove if col in df.columns])
            else:
                logger.warning("Nenhum arquivo de usuários encontrado")
                return 0
            
            if df.empty:
                logger.warning("Nenhum dado de usuário válido encontrado")
                return 0
            
            # Preparar dados para inserção
            df = self.prepare_users_data(df)
            
            # Limpar tabela existente
            with self.engine.connect() as conn:
                conn.execute(text("TRUNCATE TABLE silver.users"))
                conn.commit()
            
            # Inserir dados
            df.to_sql('users', self.engine, schema='silver', if_exists='append', index=False, method='multi')
            
            logger.info(f"Ingestão de usuários concluída: {len(df)} registros inseridos")
            return len(df)
            
        except Exception as e:
            logger.error(f"Erro na ingestão de usuários: {e}")
            raise
    
    def load_products_data(self):
        """Carrega dados de produtos para PostgreSQL"""
        try:
            logger.info("Iniciando ingestão de dados de produtos...")
            
            # Tentar carregar arquivo Parquet primeiro
            parquet_file = self.silver_path / "products_normalized.parquet"
            json_file = self.silver_path / "products_normalized.json"
            
            if parquet_file.exists():
                logger.info("Carregando dados de produtos do arquivo Parquet")
                df = pd.read_parquet(parquet_file)
            elif json_file.exists():
                logger.info("Carregando dados de produtos do arquivo JSON")
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Filtrar apenas registros válidos
                valid_data = [product for product in data if product.get('validacao_ok', False)]
                df = pd.DataFrame(valid_data)
                
                # Remover colunas de metadados
                columns_to_remove = ['validacao_ok', 'erros_validacao']
                df = df.drop(columns=[col for col in columns_to_remove if col in df.columns])
            else:
                logger.warning("Nenhum arquivo de produtos encontrado")
                return 0
            
            if df.empty:
                logger.warning("Nenhum dado de produto válido encontrado")
                return 0
            
            # Preparar dados para inserção
            df = self.prepare_products_data(df)
            
            # Limpar tabela existente
            with self.engine.connect() as conn:
                conn.execute(text("TRUNCATE TABLE silver.products"))
                conn.commit()
            
            # Inserir dados
            df.to_sql('products', self.engine, schema='silver', if_exists='append', index=False, method='multi')
            
            logger.info(f"Ingestão de produtos concluída: {len(df)} registros inseridos")
            return len(df)
            
        except Exception as e:
            logger.error(f"Erro na ingestão de produtos: {e}")
            raise
    
    def prepare_users_data(self, df):
        """Prepara dados de usuários para inserção no PostgreSQL"""
        # Converter tipos de dados
        if 'id' in df.columns:
            df['id'] = pd.to_numeric(df['id'], errors='coerce')
        
        if 'idade' in df.columns:
            df['idade'] = pd.to_numeric(df['idade'], errors='coerce')
        
        if 'data_nascimento' in df.columns:
            df['data_nascimento'] = pd.to_datetime(df['data_nascimento'], errors='coerce')
        
        if 'data_processamento' in df.columns:
            df['data_processamento'] = pd.to_datetime(df['data_processamento'], errors='coerce')
        
        # Tratar valores nulos
        df = df.where(pd.notnull(df), None)
        
        return df
    
    def prepare_products_data(self, df):
        """Prepara dados de produtos para inserção no PostgreSQL"""
        # Converter tipos de dados
        if 'id' in df.columns:
            df['id'] = pd.to_numeric(df['id'], errors='coerce')
        
        if 'preco' in df.columns:
            df['preco'] = pd.to_numeric(df['preco'], errors='coerce')
        
        if 'estoque' in df.columns:
            df['estoque'] = pd.to_numeric(df['estoque'], errors='coerce')
        
        if 'avaliacao' in df.columns:
            df['avaliacao'] = pd.to_numeric(df['avaliacao'], errors='coerce')
        
        if 'disponivel' in df.columns:
            df['disponivel'] = df['disponivel'].astype('boolean')
        
        if 'data_processamento' in df.columns:
            df['data_processamento'] = pd.to_datetime(df['data_processamento'], errors='coerce')
        
        # Converter tags para array PostgreSQL se necessário
        if 'tags' in df.columns:
            df['tags'] = df['tags'].apply(lambda x: x if isinstance(x, list) else [])
        
        # Tratar valores nulos
        df = df.where(pd.notnull(df), None)
        
        return df
    
    def verify_data_integrity(self):
        """Verifica integridade dos dados inseridos"""
        try:
            with self.engine.connect() as conn:
                # Contar registros nas tabelas
                users_count = conn.execute(text("SELECT COUNT(*) FROM silver.users")).scalar()
                products_count = conn.execute(text("SELECT COUNT(*) FROM silver.products")).scalar()
                
                logger.info(f"Verificação de integridade:")
                logger.info(f"  - Usuários na tabela: {users_count}")
                logger.info(f"  - Produtos na tabela: {products_count}")
                
                # Verificar dados básicos
                if users_count > 0:
                    sample_user = conn.execute(text("SELECT nome, email, uf FROM silver.users LIMIT 1")).fetchone()
                    logger.info(f"  - Amostra usuário: {sample_user}")
                
                if products_count > 0:
                    sample_product = conn.execute(text("SELECT nome, categoria, preco FROM silver.products LIMIT 1")).fetchone()
                    logger.info(f"  - Amostra produto: {sample_product}")
                
                return users_count, products_count
                
        except Exception as e:
            logger.error(f"Erro na verificação de integridade: {e}")
            return 0, 0
    
    def run_ingestion(self):
        """Executa todo o processo de ingestão"""
        logger.info("=== INICIANDO INGESTÃO PARA POSTGRESQL ===")
        
        # Conectar ao banco
        if not self.connect_database():
            logger.error("Falha na conexão com o banco. Abortando ingestão.")
            return False
        
        try:
            # Criar schemas e tabelas
            self.create_schemas_and_tables()
            
            # Carregar dados
            users_inserted = self.load_users_data()
            products_inserted = self.load_products_data()
            
            # Verificar integridade
            self.verify_data_integrity()
            
            logger.info("=== INGESTÃO CONCLUÍDA COM SUCESSO ===")
            logger.info(f"Total de usuários inseridos: {users_inserted}")
            logger.info(f"Total de produtos inseridos: {products_inserted}")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro durante a ingestão: {e}")
            return False
        
        finally:
            if self.engine:
                self.engine.dispose()

if __name__ == "__main__":
    ingestor = PostgreSQLIngestor()
    ingestor.run_ingestion()
