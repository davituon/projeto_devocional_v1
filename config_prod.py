
"""
config_prod.py - Configurações para produção
"""

import os
from pathlib import Path

# Detecta se está no Railway
IS_RAILWAY = os.environ.get('RAILWAY_ENVIRONMENT') is not None

if IS_RAILWAY:
    # PostgreSQL no Railway
    DATABASE_URL = os.environ.get('DATABASE_URL')
    SECRET_KEY = os.environ.get('SECRET_KEY', 'chave-secreta-mude-isso')
    
    # Caminhos persistentes no Railway
    BASE_DIR = Path('/app')
    DATA_DIR = BASE_DIR / 'data'
    OUTPUT_DIR = BASE_DIR / 'output'
else:
    # SQLite local (desenvolvimento)
    from config import BASE_DIR, DATA_DIR, OUTPUT_DIR, DATABASE_URL as LOCAL_DB
    DATABASE_URL = LOCAL_DB
    SECRET_KEY = 'dev-secret-key'