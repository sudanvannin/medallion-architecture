#!/usr/bin/env python3
"""
Script principal para executar o pipeline de dados completo
Bronze -> Silver
"""

import subprocess
import sys
from pathlib import Path

def run_script(script_name, description):
    """Executa um script Python e trata erros"""
    print(f"\n{'='*50}")
    print(f"🚀 {description}")
    print(f"{'='*50}")
    
    try:
        result = subprocess.run([sys.executable, script_name], 
                              capture_output=True, 
                              text=True, 
                              encoding='utf-8')
        
        if result.stdout:
            print(result.stdout)
        
        if result.stderr:
            print(f"⚠️  Avisos/Erros:")
            print(result.stderr)
        
        if result.returncode == 0:
            print(f"✅ {description} - Concluído com sucesso!")
            return True
        else:
            print(f"❌ {description} - Falhou com código {result.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao executar {script_name}: {e}")
        return False

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    print("🔍 Verificando dependências...")
    
    try:
        import requests
        import pandas
        print("✅ Todas as dependências estão instaladas!")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("💡 Execute: pip install -r requirements.txt")
        return False

def main():
    """Função principal do pipeline"""
    print("PIPELINE DE DADOS - MEDALLION ARCHITECTURE")
    print("Bronze (Raw) -> Silver (Validated)")
    
    # Verifica dependências
    if not check_dependencies():
        return
    
    # Verifica se o arquivo CSV existe
    csv_file = Path("01-bronze-raw/users.csv")
    if not csv_file.exists():
        print(f"❌ Arquivo {csv_file} não encontrado!")
        return
    
    # Executa o pipeline
    pipeline_success = True
    
    # Etapa 1: Coleta de dados (Bronze)
    if run_script("get_data.py", "ETAPA 1: Coleta de dados e enriquecimento (Bronze)"):
        print("📁 Dados enriquecidos salvos em: 01-bronze-raw/users_with_addresses.json")
    else:
        pipeline_success = False
    
    # Etapa 2: Normalização (Silver)
    if pipeline_success:
        if run_script("normalize_to_silver.py", "ETAPA 2: Normalização e validação (Silver)"):
            print("📁 Dados normalizados salvos em: 02-silver-validated/")
        else:
            pipeline_success = False
    
    # Resultado final
    print(f"\n{'='*60}")
    if pipeline_success:
        print("🎉 PIPELINE EXECUTADO COM SUCESSO!")
        print("\n📊 Arquivos gerados:")
        print("   • 01-bronze-raw/users_with_addresses.json")
        print("   • 02-silver-validated/users_normalized.json")
        print("   • 02-silver-validated/users_normalized.parquet")
        print("   • 02-silver-validated/users_quality_report.json")
        print("   • 02-silver-validated/products_normalized.json")
        print("   • 02-silver-validated/products_normalized.parquet")
        print("   • 02-silver-validated/products_quality_report.json")
    else:
        print("💥 PIPELINE FALHOU - Verifique os erros acima")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
