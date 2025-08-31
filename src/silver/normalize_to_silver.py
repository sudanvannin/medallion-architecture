import pandas as pd
import json
import re
from datetime import datetime
from pathlib import Path

class SilverNormalizer:
    """
    Classe para normalização e validação de dados para a camada Silver
    """
    
    def __init__(self):
        self.bronze_path = Path("01-bronze-raw")
        self.silver_path = Path("02-silver-validated")
        self.silver_path.mkdir(exist_ok=True)
    
    def validate_email(self, email):
        """Valida formato do email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def normalize_phone(self, phone):
        """Normaliza formato do telefone"""
        # Remove caracteres especiais
        phone_clean = re.sub(r'[^\d]', '', phone)
        
        # Adiciona código do país se não tiver
        if len(phone_clean) == 10:
            phone_clean = '55' + phone_clean
        elif len(phone_clean) == 11:
            phone_clean = '55' + phone_clean
        
        return phone_clean
    
    def validate_cep(self, cep):
        """Valida formato do CEP"""
        cep_clean = re.sub(r'[^\d]', '', cep)
        return len(cep_clean) == 8
    
    def validate_date(self, date_str):
        """Valida e normaliza data de nascimento"""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            # Verifica se a data é válida (não muito antiga ou futura)
            current_year = datetime.now().year
            if 1900 <= date_obj.year <= current_year:
                return date_obj.strftime('%Y-%m-%d')
            return None
        except ValueError:
            return None
    
    def normalize_gender(self, gender):
        """Normaliza gênero"""
        gender_map = {
            'M': 'Masculino',
            'F': 'Feminino',
            'Masculino': 'Masculino',
            'Feminino': 'Feminino'
        }
        return gender_map.get(gender, 'Não informado')
    
    def calculate_age(self, birth_date):
        """Calcula idade a partir da data de nascimento"""
        try:
            birth = datetime.strptime(birth_date, '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
            return age
        except:
            return None
    
    def normalize_address_data(self, address_data):
        """Normaliza dados de endereço da API"""
        if not address_data:
            return {
                'logradouro': None,
                'bairro': None,
                'cidade': None,
                'uf': None,
                'regiao': None,
                'ddd': None
            }
        
        return {
            'logradouro': address_data.get('logradouro'),
            'bairro': address_data.get('bairro'),
            'cidade': address_data.get('localidade'),
            'uf': address_data.get('uf'),
            'regiao': address_data.get('regiao'),
            'ddd': address_data.get('ddd')
        }
    
    def load_bronze_data(self):
        """Carrega dados da camada Bronze"""
        bronze_file = self.bronze_path / "users_with_addresses.json"
        
        if not bronze_file.exists():
            raise FileNotFoundError(f"Arquivo {bronze_file} não encontrado. Execute primeiro o get_data.py")
        
        with open(bronze_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Carregados {len(data)} registros da camada Bronze")
        return data
    
    def normalize_user_data(self, user_data):
        """Normaliza dados de um usuário"""
        normalized = {}
        validation_errors = []
        
        # ID
        normalized['id'] = user_data.get('id')
        
        # Nome (obrigatório)
        name = user_data.get('nome', '').strip()
        if not name:
            validation_errors.append("Nome é obrigatório")
        normalized['nome'] = name.title() if name else None
        
        # Email (obrigatório e válido)
        email = user_data.get('email', '').strip().lower()
        if not email:
            validation_errors.append("Email é obrigatório")
        elif not self.validate_email(email):
            validation_errors.append("Email inválido")
        normalized['email'] = email if email else None
        
        # Telefone (normalizado)
        phone = user_data.get('telefone', '')
        normalized['telefone'] = self.normalize_phone(phone) if phone else None
        
        # CEP (validado)
        cep = user_data.get('cep', '')
        if cep and not self.validate_cep(cep):
            validation_errors.append("CEP inválido")
        normalized['cep'] = cep
        
        # Data de nascimento (validada)
        birth_date = user_data.get('data_nascimento', '')
        normalized_date = self.validate_date(birth_date) if birth_date else None
        if birth_date and not normalized_date:
            validation_errors.append("Data de nascimento inválida")
        normalized['data_nascimento'] = normalized_date
        
        # Idade calculada
        normalized['idade'] = self.calculate_age(normalized_date) if normalized_date else None
        
        # Gênero (normalizado)
        gender = user_data.get('genero', '')
        normalized['genero'] = self.normalize_gender(gender)
        
        # Dados de endereço (normalizados)
        address_data = user_data.get('endereco_completo')
        address_normalized = self.normalize_address_data(address_data)
        normalized.update(address_normalized)
        
        # Metadados de qualidade
        normalized['data_processamento'] = datetime.now().isoformat()
        normalized['validacao_ok'] = len(validation_errors) == 0
        normalized['erros_validacao'] = validation_errors if validation_errors else None
        
        return normalized
    
    def process_to_silver(self):
        """Processa dados da Bronze para Silver (usuários e produtos)"""
        print("=== INICIANDO NORMALIZAÇÃO PARA CAMADA SILVER ===")
        
        # Processa usuários
        users_data = self.process_users_to_silver()
        
        # Processa produtos
        products_data = self.process_products_to_silver()
        
        print(f"\n=== NORMALIZAÇÃO CONCLUÍDA ===")
        print(f"Usuários processados: {len(users_data)}")
        print(f"Produtos processados: {len(products_data)}")
        
        return {'users': users_data, 'products': products_data}
    
    def process_users_to_silver(self):
        """Processa usuários da Bronze para Silver"""
        print("\n*** PROCESSANDO USUÁRIOS ***")
        
        # Carrega dados da Bronze
        bronze_data = self.load_bronze_data()
        
        if not bronze_data:
            print("AVISO: Nenhum usuário encontrado para processar")
            return []
        
        # Normaliza cada usuário
        silver_data = []
        valid_records = 0
        invalid_records = 0
        
        for user in bronze_data:
            normalized_user = self.normalize_user_data(user)
            silver_data.append(normalized_user)
            
            if normalized_user['validacao_ok']:
                valid_records += 1
            else:
                invalid_records += 1
                print(f"AVISO: Usuário {normalized_user['id']} - {normalized_user['nome']}: {normalized_user['erros_validacao']}")
        
        # Salva dados normalizados
        self.save_users_silver_data(silver_data)
        
        # Salva relatório de qualidade
        self.save_users_quality_report(silver_data, valid_records, invalid_records)
        
        print(f"Usuários válidos: {valid_records}")
        print(f"Usuários com problemas: {invalid_records}")
        print(f"Total de usuários processados: {len(silver_data)}")
        
        return silver_data
    
    def process_products_to_silver(self):
        """Processa produtos da Bronze para Silver"""
        print("\n*** PROCESSANDO PRODUTOS ***")
        
        # Carrega dados de produtos
        products_bronze_data = self.load_products_data()
        
        if not products_bronze_data:
            print("AVISO: Nenhum produto encontrado para processar")
            return []
        
        # Normaliza cada produto
        silver_data = []
        valid_records = 0
        invalid_records = 0
        
        for product in products_bronze_data:
            normalized_product = self.normalize_product_data(product)
            silver_data.append(normalized_product)
            
            if normalized_product['validacao_ok']:
                valid_records += 1
            else:
                invalid_records += 1
                print(f"AVISO: Produto {normalized_product['id']} - {normalized_product['nome']}: {normalized_product['erros_validacao']}")
        
        # Salva dados normalizados
        self.save_products_silver_data(silver_data)
        
        # Salva relatório de qualidade
        self.save_products_quality_report(silver_data, valid_records, invalid_records)
        
        print(f"Produtos válidos: {valid_records}")
        print(f"Produtos com problemas: {invalid_records}")
        print(f"Total de produtos processados: {len(silver_data)}")
        
        return silver_data
    
    def save_users_silver_data(self, data):
        """Salva dados de usuários normalizados na camada Silver"""
        # Salva como JSON (completo com metadados)
        json_path = self.silver_path / "users_normalized.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # Salva como Parquet (apenas registros válidos)
        valid_data = [user for user in data if user['validacao_ok']]
        if valid_data:
            df = pd.DataFrame(valid_data)
            # Remove colunas de metadados para o Parquet
            parquet_columns = [col for col in df.columns if col not in ['validacao_ok', 'erros_validacao']]
            df_clean = df[parquet_columns].copy()
            
            # Otimiza tipos de dados para Parquet
            df_clean = self.optimize_users_dtypes(df_clean)
            
            parquet_path = self.silver_path / "users_normalized.parquet"
            df_clean.to_parquet(parquet_path, index=False, engine='pyarrow')
            
        print(f"Usuários salvos em:")
        print(f"   - {json_path} (completo com metadados)")
        print(f"   - {parquet_path} (dados validados otimizados)")
    
    def save_products_silver_data(self, data):
        """Salva dados de produtos normalizados na camada Silver"""
        # Salva como JSON (completo com metadados)
        json_path = self.silver_path / "products_normalized.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # Salva como Parquet (apenas registros válidos)
        valid_data = [product for product in data if product['validacao_ok']]
        if valid_data:
            df = pd.DataFrame(valid_data)
            # Remove colunas de metadados para o Parquet
            parquet_columns = [col for col in df.columns if col not in ['validacao_ok', 'erros_validacao']]
            df_clean = df[parquet_columns].copy()
            
            # Otimiza tipos de dados para Parquet
            df_clean = self.optimize_products_dtypes(df_clean)
            
            parquet_path = self.silver_path / "products_normalized.parquet"
            df_clean.to_parquet(parquet_path, index=False, engine='pyarrow')
            
        print(f"Produtos salvos em:")
        print(f"   - {json_path} (completo com metadados)")
        print(f"   - {parquet_path} (dados validados otimizados)")
    
    def save_users_quality_report(self, data, valid_records, invalid_records):
        """Salva relatório de qualidade dos dados de usuários"""
        report = {
            'tipo': 'usuarios',
            'data_processamento': datetime.now().isoformat(),
            'total_registros': len(data),
            'registros_validos': valid_records,
            'registros_invalidos': invalid_records,
            'taxa_qualidade': (valid_records / len(data)) * 100 if data else 0,
            'erros_por_campo': self.analyze_field_errors(data),
            'distribuicao_por_estado': self.analyze_state_distribution(data)
        }
        
        report_path = self.silver_path / "users_quality_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"Relatório de qualidade de usuários salvo em: {report_path}")
    
    def save_products_quality_report(self, data, valid_records, invalid_records):
        """Salva relatório de qualidade dos dados de produtos"""
        report = {
            'tipo': 'produtos',
            'data_processamento': datetime.now().isoformat(),
            'total_registros': len(data),
            'registros_validos': valid_records,
            'registros_invalidos': invalid_records,
            'taxa_qualidade': (valid_records / len(data)) * 100 if data else 0,
            'erros_por_campo': self.analyze_field_errors(data),
            'distribuicao_por_categoria': self.analyze_category_distribution(data),
            'faixa_preco_distribution': self.analyze_price_range_distribution(data),
            'disponibilidade_estoque': self.analyze_stock_availability(data)
        }
        
        report_path = self.silver_path / "products_quality_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"Relatório de qualidade de produtos salvo em: {report_path}")
    
    def analyze_field_errors(self, data):
        """Analisa erros por campo"""
        field_errors = {}
        for item in data:
            if not item['validacao_ok'] and item['erros_validacao']:
                for error in item['erros_validacao']:
                    field_errors[error] = field_errors.get(error, 0) + 1
        return field_errors
    
    def analyze_category_distribution(self, data):
        """Analisa distribuição por categoria de produtos"""
        category_dist = {}
        for product in data:
            category = product.get('categoria')
            if category:
                category_dist[category] = category_dist.get(category, 0) + 1
        return category_dist
    
    def analyze_price_range_distribution(self, data):
        """Analisa distribuição por faixa de preço"""
        price_range_dist = {}
        for product in data:
            price_range = product.get('faixa_preco')
            if price_range:
                price_range_dist[price_range] = price_range_dist.get(price_range, 0) + 1
        return price_range_dist
    
    def analyze_stock_availability(self, data):
        """Analisa disponibilidade de estoque"""
        stock_analysis = {
            'com_estoque': 0,
            'sem_estoque': 0,
            'estoque_nao_informado': 0
        }
        
        for product in data:
            disponivel = product.get('disponivel')
            if disponivel is True:
                stock_analysis['com_estoque'] += 1
            elif disponivel is False:
                stock_analysis['sem_estoque'] += 1
            else:
                stock_analysis['estoque_nao_informado'] += 1
        
        return stock_analysis
    
    def analyze_state_distribution(self, data):
        """Analisa distribuição por estado"""
        state_dist = {}
        for user in data:
            uf = user.get('uf')
            if uf:
                state_dist[uf] = state_dist.get(uf, 0) + 1
        return state_dist
    
    # =================== MÉTODOS PARA PRODUTOS ===================
    
    def validate_price(self, price):
        """Valida preço do produto"""
        try:
            price_float = float(price)
            return price_float > 0
        except (ValueError, TypeError):
            return False
    
    def validate_stock(self, stock):
        """Valida estoque do produto"""
        try:
            stock_int = int(stock)
            return stock_int >= 0
        except (ValueError, TypeError):
            return False
    
    def validate_rating(self, rating):
        """Valida avaliação do produto"""
        try:
            rating_float = float(rating)
            return 0 <= rating_float <= 5
        except (ValueError, TypeError):
            return False
    
    def normalize_category(self, category):
        """Normaliza categoria do produto"""
        if not category:
            return "Sem Categoria"
        
        # Mapeamento de categorias para padronização
        category_map = {
            'eletrônicos': 'Eletrônicos',
            'eletronicos': 'Eletrônicos',
            'informática': 'Informática',
            'informatica': 'Informática',
            'esportes': 'Esportes',
            'livros': 'Livros',
            'casa e cozinha': 'Casa e Cozinha',
            'móveis': 'Móveis',
            'moveis': 'Móveis',
            'beleza': 'Beleza',
            'games': 'Games',
            'acessórios': 'Acessórios',
            'acessorios': 'Acessórios',
            'eletrodomésticos': 'Eletrodomésticos',
            'eletrodomesticos': 'Eletrodomésticos'
        }
        
        category_lower = category.lower().strip()
        return category_map.get(category_lower, category.title())
    
    def normalize_tags(self, tags):
        """Normaliza tags do produto"""
        if not tags:
            return []
        
        if isinstance(tags, str):
            # Se tags é uma string, tenta fazer parse como JSON
            try:
                tags = json.loads(tags)
            except:
                # Se não conseguir, divide por vírgula
                tags = [tag.strip() for tag in tags.split(',')]
        
        if isinstance(tags, list):
            # Normaliza cada tag
            normalized_tags = []
            for tag in tags:
                if isinstance(tag, str):
                    tag_clean = tag.strip().lower()
                    if tag_clean:
                        normalized_tags.append(tag_clean)
            return normalized_tags
        
        return []
    
    def load_products_data(self):
        """Carrega dados de produtos da camada Bronze"""
        products_file = self.bronze_path / "products.json"
        
        if not products_file.exists():
            print(f"AVISO: Arquivo {products_file} não encontrado. Pulando processamento de produtos.")
            return []
        
        with open(products_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Carregados {len(data)} produtos da camada Bronze")
        return data
    
    def normalize_product_data(self, product_data):
        """Normaliza dados de um produto"""
        normalized = {}
        validation_errors = []
        
        # ID
        normalized['id'] = product_data.get('id')
        
        # Nome (obrigatório)
        name = product_data.get('nome', '').strip()
        if not name:
            validation_errors.append("Nome é obrigatório")
        normalized['nome'] = name.title() if name else None
        
        # Categoria (normalizada)
        category = product_data.get('categoria', '')
        normalized['categoria'] = self.normalize_category(category)
        
        # Preço (obrigatório e válido)
        price = product_data.get('preco')
        if price is None:
            validation_errors.append("Preço é obrigatório")
        elif not self.validate_price(price):
            validation_errors.append("Preço inválido")
        normalized['preco'] = float(price) if price is not None and self.validate_price(price) else None
        
        # Marca
        brand = product_data.get('marca', '').strip()
        normalized['marca'] = brand.title() if brand else None
        
        # Descrição
        description = product_data.get('descricao', '').strip()
        normalized['descricao'] = description if description else None
        
        # Estoque (validado)
        stock = product_data.get('estoque')
        if stock is not None and not self.validate_stock(stock):
            validation_errors.append("Estoque inválido")
        normalized['estoque'] = int(stock) if stock is not None and self.validate_stock(stock) else None
        
        # Avaliação (validada)
        rating = product_data.get('avaliacao')
        if rating is not None and not self.validate_rating(rating):
            validation_errors.append("Avaliação inválida")
        normalized['avaliacao'] = float(rating) if rating is not None and self.validate_rating(rating) else None
        
        # Tags (normalizadas)
        tags = product_data.get('tags', [])
        normalized['tags'] = self.normalize_tags(tags)
        
        # Campos calculados
        normalized['disponivel'] = normalized['estoque'] > 0 if normalized['estoque'] is not None else None
        normalized['faixa_preco'] = self.categorize_price(normalized['preco']) if normalized['preco'] else None
        
        # Metadados de qualidade
        normalized['data_processamento'] = datetime.now().isoformat()
        normalized['validacao_ok'] = len(validation_errors) == 0
        normalized['erros_validacao'] = validation_errors if validation_errors else None
        
        return normalized
    
    def categorize_price(self, price):
        """Categoriza produto por faixa de preço"""
        if price is None:
            return None
        
        if price < 100:
            return "Baixo"
        elif price < 500:
            return "Médio"
        elif price < 2000:
            return "Alto"
        else:
            return "Premium"
    
    def optimize_users_dtypes(self, df):
        """Otimiza tipos de dados de usuários para formato Parquet"""
        df_optimized = df.copy()
        
        # Converte colunas numéricas
        if 'id' in df_optimized.columns:
            df_optimized['id'] = pd.to_numeric(df_optimized['id'], errors='coerce').astype('Int64')
        
        if 'idade' in df_optimized.columns:
            df_optimized['idade'] = pd.to_numeric(df_optimized['idade'], errors='coerce').astype('Int16')
        
        # Converte colunas de texto para categorical (economiza espaço)
        categorical_columns = ['genero', 'uf', 'regiao']
        for col in categorical_columns:
            if col in df_optimized.columns:
                df_optimized[col] = df_optimized[col].astype('category')
        
        # Converte data de processamento para datetime
        if 'data_processamento' in df_optimized.columns:
            df_optimized['data_processamento'] = pd.to_datetime(df_optimized['data_processamento'])
        
        # Converte data de nascimento para datetime
        if 'data_nascimento' in df_optimized.columns:
            df_optimized['data_nascimento'] = pd.to_datetime(df_optimized['data_nascimento'], errors='coerce')
        
        return df_optimized
    
    def optimize_products_dtypes(self, df):
        """Otimiza tipos de dados de produtos para formato Parquet"""
        df_optimized = df.copy()
        
        # Converte colunas numéricas
        if 'id' in df_optimized.columns:
            df_optimized['id'] = pd.to_numeric(df_optimized['id'], errors='coerce').astype('Int64')
        
        if 'preco' in df_optimized.columns:
            df_optimized['preco'] = pd.to_numeric(df_optimized['preco'], errors='coerce').astype('float32')
        
        if 'estoque' in df_optimized.columns:
            df_optimized['estoque'] = pd.to_numeric(df_optimized['estoque'], errors='coerce').astype('Int32')
        
        if 'avaliacao' in df_optimized.columns:
            df_optimized['avaliacao'] = pd.to_numeric(df_optimized['avaliacao'], errors='coerce').astype('float32')
        
        # Converte colunas de texto para categorical (economiza espaço)
        categorical_columns = ['categoria', 'marca', 'faixa_preco']
        for col in categorical_columns:
            if col in df_optimized.columns:
                df_optimized[col] = df_optimized[col].astype('category')
        
        # Converte boolean
        if 'disponivel' in df_optimized.columns:
            df_optimized['disponivel'] = df_optimized['disponivel'].astype('boolean')
        
        # Converte data de processamento para datetime
        if 'data_processamento' in df_optimized.columns:
            df_optimized['data_processamento'] = pd.to_datetime(df_optimized['data_processamento'])
        
        return df_optimized

if __name__ == "__main__":
    normalizer = SilverNormalizer()
    normalizer.process_to_silver()
