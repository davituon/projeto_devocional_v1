
#!/usr/bin/env python3
"""
migrar_para_duckdb.py - Migra dados do JSON/SQLite para DuckDB
"""

from pathlib import Path
from modules.database_duckdb import db

JSON_PATH = Path("data/devocionais.json")

print("🦆 Iniciando migração para DuckDB...")

if JSON_PATH.exists():
    db.migrar_do_json(JSON_PATH)
    print(f"✅ Dados migrados!")
else:
    print("ℹ️ Nenhum JSON encontrado, banco vazio criado.")

# Mostra estatísticas
stats = db.estatisticas()
print(f"\n📊 Estatísticas:")
print(f"   Total: {stats['total']} devocionais")
print(f"   Tema mais popular: {stats['tema_mais_popular'] or 'N/A'}")
print(f"   Tamanho médio: {stats['tamanho_medio_mensagem']} caracteres")