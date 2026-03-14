
#!/usr/bin/env python3
"""
migrar_dados.py - Script para migrar dados do JSON para SQLite
Execute uma vez após atualizar o código
"""

from database import db
from config import DATA_FILE

print("🔄 Iniciando migração de dados...")
print(f"📁 Arquivo fonte: {DATA_FILE}")

db.migrar_do_json(DATA_FILE)

print("✅ Migração concluída!")
print(f"📊 Estatísticas: {db.estatisticas()}")