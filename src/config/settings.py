"""
Configurações centralizadas do projeto
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
BRONZE_PATH = PROJECT_ROOT / "01-bronze-raw"
SILVER_PATH = PROJECT_ROOT / "02-silver-validated"
GOLD_PATH = PROJECT_ROOT / "03-gold-enriched"
LOG_PATH = PROJECT_ROOT / "logs"

# Database
DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'medallion_db'),
    'username': os.getenv('DB_USER', 'admin'),
    'password': os.getenv('DB_PASSWORD', 'admin123')
}

# API
VIACEP_API_URL = os.getenv('VIACEP_API_URL', 'https://viacep.com.br/ws')

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')


