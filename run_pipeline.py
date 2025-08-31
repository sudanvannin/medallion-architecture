#!/usr/bin/env python3
"""
Script principal para executar o pipeline Medallion Architecture
Bronze -> Silver -> Gold
"""

import subprocess
import sys
from pathlib import Path
import time

def run_script(script_path, description):
    """Executa um script Python e trata erros"""
    print(f"\n{'='*60}")
    print(f"🚀 {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run([sys.executable, str(script_path)], 
                              capture_output=True, 
                              text=True, 
                              encoding='utf-8')
        
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print(f"Avisos/Erros:")
            print(result.stderr)
        
        if result.returncode == 0:
            print(f"✅ {description} - Concluído com sucesso!")
            return True
        else:
            print(f"❌ {description} - Falhou com código {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao executar {script_path}: {e}")
        return False

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    print("🔍 Verificando dependências...")
    
    missing_deps = []
    required_packages = [
        'pandas', 'requests', 'sqlalchemy', 'psycopg2', 'pyarrow'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_deps.append(package)
    
    if missing_deps:
        print(f"❌ Dependências faltando: {', '.join(missing_deps)}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    else:
        print("✅ Todas as dependências estão instaladas!")
        return True

def check_data_files():
    """Verifica se os arquivos de dados existem"""
    print("📁 Verificando arquivos de dados...")
    
    # Garantir que estamos no diretório do projeto
    project_root = Path(__file__).parent
    required_files = [
        project_root / "01-bronze-raw/users.csv",
        project_root / "01-bronze-raw/products.json"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not file_path.exists():
            missing_files.append(str(file_path))
    
    if missing_files:
        print(f"❌ Arquivos faltando: {', '.join(missing_files)}")
        return False
    else:
        print("✅ Todos os arquivos de dados encontrados!")
        return True

def check_docker():
    """Verifica se o Docker está rodando"""
    print("🐳 Verificando Docker...")
    
    try:
        result = subprocess.run(['docker', 'ps'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker está rodando!")
            return True
        else:
            print("⚠️  Docker não está rodando. Inicie o Docker Desktop.")
            return False
    except Exception:
        print("⚠️  Docker não encontrado ou não está rodando.")
        return False

def start_database():
    """Inicia o banco PostgreSQL via Docker"""
    print("🗄️  Iniciando banco PostgreSQL...")
    
    docker_compose_path = Path("scripts/docker-compose.yml")
    if not docker_compose_path.exists():
        print(f"❌ Arquivo docker-compose.yml não encontrado em {docker_compose_path}")
        return False
    
    try:
        # Ir para o diretório dos scripts
        import os
        original_dir = os.getcwd()
        os.chdir("scripts")
        
        result = subprocess.run(['docker', 'compose', 'up', '-d'], 
                              capture_output=True, text=True)
        
        # Voltar para diretório original
        os.chdir(original_dir)
        
        if result.returncode == 0:
            print("✅ PostgreSQL iniciado com sucesso!")
            print("   - Banco: localhost:5432")
            print("   - pgAdmin: http://localhost:5050")
            
            # Aguardar um pouco para o banco inicializar
            print("⏳ Aguardando inicialização do banco...")
            time.sleep(10)
            return True
        else:
            print(f"❌ Erro ao iniciar PostgreSQL: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao executar docker compose: {e}")
        return False

def main():
    """Função principal do pipeline"""
    print("🏗️  PIPELINE MEDALLION ARCHITECTURE")
    print("Bronze (Raw) -> Silver (Clean) -> Gold (Aggregated)")
    print("="*60)
    
    # Verificações iniciais
    if not check_dependencies():
        print("❌ Instale as dependências antes de continuar")
        return False
    
    if not check_data_files():
        print("❌ Verifique se os arquivos de dados estão presentes")
        return False
    
    # Verificar e iniciar Docker se necessário
    if not check_docker():
        print("⚠️  Continuando sem banco PostgreSQL...")
        use_database = False
    else:
        if not start_database():
            print("⚠️  Banco não foi iniciado. Continuando sem persistência...")
            use_database = False
        else:
            use_database = True
    
    pipeline_success = True
    
    # Etapa 1: Bronze - Coleta de dados
    bronze_script = Path("src/bronze/get_data.py")
    if bronze_script.exists():
        if not run_script(bronze_script, "BRONZE: Coleta de dados com API ViaCEP"):
            pipeline_success = False
    else:
        print("⚠️  Script Bronze não encontrado, pulando...")
    
    # Etapa 2: Silver - Normalização
    if pipeline_success:
        silver_script = Path("src/silver/normalize_to_silver.py")
        if silver_script.exists():
            if not run_script(silver_script, "SILVER: Normalização e validação"):
                pipeline_success = False
        else:
            print("⚠️  Script Silver não encontrado, pulando...")
    
    # Etapa 3: Silver - Ingestão no banco (se disponível)
    if pipeline_success and use_database:
        ingest_script = Path("src/silver/ingest_to_postgres.py")
        if ingest_script.exists():
            if not run_script(ingest_script, "SILVER: Ingestão no PostgreSQL"):
                print("⚠️  Falha na ingestão, mas continuando...")
        else:
            print("⚠️  Script de ingestão não encontrado...")
    
    # Etapa 4: Gold - Agregações
    if pipeline_success:
        gold_script = Path("src/gold/process_gold_layer.py")
        if gold_script.exists():
            if not run_script(gold_script, "GOLD: Agregações e análises"):
                pipeline_success = False
        else:
            print("⚠️  Script Gold não encontrado, pulando...")
    
    # Resultado final
    print(f"\n{'='*60}")
    if pipeline_success:
        print("🎉 PIPELINE EXECUTADO COM SUCESSO!")
        print("\n📊 Arquivos gerados:")
        
        # Verificar arquivos gerados
        generated_files = []
        
        # Silver
        silver_files = [
            "02-silver-validated/users_normalized.parquet",
            "02-silver-validated/products_normalized.parquet",
            "02-silver-validated/users_quality_report.json",
            "02-silver-validated/products_quality_report.json"
        ]
        
        for file_path in silver_files:
            if Path(file_path).exists():
                generated_files.append(f"   ✅ {file_path}")
        
        # Gold
        gold_files = [
            "03-gold-enriched/user_analytics.json",
            "03-gold-enriched/product_analytics.json",
            "03-gold-enriched/business_intelligence.json",
            "03-gold-enriched/executive_summary.json"
        ]
        
        for file_path in gold_files:
            if Path(file_path).exists():
                generated_files.append(f"   ✅ {file_path}")
        
        if generated_files:
            print("\n".join(generated_files))
        
        if use_database:
            print(f"\n🗄️  Dados também disponíveis no PostgreSQL:")
            print("   - Tabelas Silver: silver.users, silver.products")
            print("   - Métricas Gold: gold.daily_metrics")
            print("   - pgAdmin: http://localhost:5050")
        
    else:
        print("💥 PIPELINE FALHOU - Verifique os erros acima")
    
    print("="*60)
    return pipeline_success

if __name__ == "__main__":
    main()
