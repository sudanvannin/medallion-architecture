import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

def get_address_data(cep):
    """
    Busca dados de endereço a partir do CEP usando a API ViaCEP
    """
    # Remove caracteres especiais do CEP
    cep_clean = cep.replace("-", "").replace(".", "").strip()

    endpoint = f"https://viacep.com.br/ws/{cep_clean}/json/"

    try:
        response = requests.get(endpoint, timeout=10)
        response.raise_for_status()
        data = response.json()

        # Verifica se houve erro na consulta
        if 'erro' in data:
            return None

        return data
    except Exception as e:
        print(f"Erro ao buscar CEP {cep}: {e}")
        return None

def process_users_csv():
    """
    Lê o arquivo users.csv e busca os endereços de cada usuário
    """
    # Caminho para o arquivo de usuários
    users_file = Path("01-bronze-raw/users.csv")

    if not users_file.exists():
        print(f"Arquivo {users_file} não encontrado!")
        return None

    # Lê o CSV mantendo CEP e telefone como texto (preserva zeros à esquerda)
    df = pd.read_csv(users_file, dtype={'cep': str, 'telefone': str})
    print(f"Carregados {len(df)} usuários do arquivo CSV")

    # Lista para armazenar os dados enriquecidos
    enriched_data = []

    # Processa cada usuário
    for index, user in df.iterrows():
        print(f"Processando usuário {index + 1}/{len(df)}: {user['nome']}")

        # Busca dados do endereço
        address_data = get_address_data(user['cep'])

        # Combina dados do usuário com dados do endereço
        user_data = user.to_dict()
        user_data['endereco_completo'] = address_data

        enriched_data.append(user_data)

        # Pausa para não sobrecarregar a API
        time.sleep(0.5)

    return enriched_data

def save_enriched_data(data):
    """
    Salva os dados enriquecidos em arquivo JSON
    """
    output_path = Path("01-bronze-raw/users_with_addresses.json")

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Dados salvos em: {output_path}")

if __name__ == "__main__":
    print("=== INICIANDO COLETA DE DADOS ===")

    # Processa os usuários e busca endereços
    enriched_users = process_users_csv()

    if enriched_users:
        save_enriched_data(enriched_users)
        print(f"Processamento concluído! {len(enriched_users)} usuários processados.")
    else:
        print("Erro no processamento dos dados.")
        sys.exit(1)
