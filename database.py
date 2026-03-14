
"""
database.py - Módulo de banco de dados com SQLite
Substitui o JSON por banco relacional profissional
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import asdict
import logging

from config import BASE_DIR, DATA_DIR

logger = logging.getLogger(__name__)

DB_PATH = DATA_DIR / "devocionais.db"


class Database:
    """Classe singleton para gerenciar o banco de dados"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_db()
        return cls._instance
    
    def _get_connection(self) -> sqlite3.Connection:
        """Retorna conexão com o banco"""
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row  # Permite acesso por nome de coluna
        return conn
    
    def _init_db(self):
        """Inicializa o banco de dados com as tabelas necessárias"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Tabela de devocionais
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS devocionais (
                        id TEXT PRIMARY KEY,
                        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        data_devocional DATE,
                        tema TEXT NOT NULL,
                        versiculo TEXT NOT NULL,
                        ref TEXT,
                        mensagem TEXT NOT NULL,
                        aplicacao TEXT NOT NULL,
                        oracao TEXT NOT NULL,
                        frase TEXT,
                        manha TEXT,
                        tarde TEXT,
                        noite TEXT,
                        pdf_path TEXT,
                        pdf_name TEXT,
                        imagens TEXT,  -- JSON array
                        enviado_email BOOLEAN DEFAULT 0,
                        data_envio TIMESTAMP
                    )
                ''')
                
                # Tabela de usuários (para login futuro)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        senha_hash TEXT NOT NULL,
                        nome TEXT,
                        ativo BOOLEAN DEFAULT 1,
                        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        ultimo_acesso TIMESTAMP
                    )
                ''')
                
                # Tabela de configurações
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS configuracoes (
                        chave TEXT PRIMARY KEY,
                        valor TEXT,
                        atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Banco de dados inicializado com sucesso")
                
        except Exception as e:
            logger.error(f"Erro ao inicializar banco: {e}")
            raise
    
    # 
    # OPERAÇÕES COM DEVOCIONAIS
    # 
    
    def salvar_devocional(self, dados: Dict[str, Any]) -> str:
        """Salva ou atualiza um devocional"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Converte imagens para JSON se for lista
                imagens = dados.get('imagens', [])
                if isinstance(imagens, list):
                    imagens = json.dumps(imagens)
                
                # Verifica se já existe
                cursor.execute(
                    "SELECT id FROM devocionais WHERE id = ?",
                    (dados.get('id'),)
                )
                existe = cursor.fetchone()
                
                if existe:
                    # Atualiza
                    cursor.execute('''
                        UPDATE devocionais SET
                            tema = ?, versiculo = ?, ref = ?,
                            mensagem = ?, aplicacao = ?, oracao = ?,
                            frase = ?, manha = ?, tarde = ?, noite = ?,
                            pdf_path = ?, pdf_name = ?, imagens = ?,
                            data_devocional = ?
                        WHERE id = ?
                    ''', (
                        dados['tema'], dados['versiculo'], dados.get('ref', ''),
                        dados['mensagem'], dados['aplicacao'], dados['oracao'],
                        dados.get('frase', ''), dados.get('manha', ''),
                        dados.get('tarde', ''), dados.get('noite', ''),
                        dados.get('pdf_path', ''), dados.get('pdf_name', ''),
                        imagens, dados.get('data', datetime.now().date().isoformat()),
                        dados['id']
                    ))
                    logger.info(f"Devocional atualizado: {dados['id']}")
                else:
                    # Insere novo
                    devocional_id = dados.get('id') or datetime.now().strftime("%Y%m%d%H%M%S")
                    cursor.execute('''
                        INSERT INTO devocionais (
                            id, data_devocional, tema, versiculo, ref,
                            mensagem, aplicacao, oracao, frase,
                            manha, tarde, noite, pdf_path, pdf_name, imagens
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        devocional_id,
                        dados.get('data', datetime.now().date().isoformat()),
                        dados['tema'], dados['versiculo'], dados.get('ref', ''),
                        dados['mensagem'], dados['aplicacao'], dados['oracao'],
                        dados.get('frase', ''), dados.get('manha', ''),
                        dados.get('tarde', ''), dados.get('noite', ''),
                        dados.get('pdf_path', ''), dados.get('pdf_name', ''),
                        imagens
                    ))
                    logger.info(f"Devocional criado: {devocional_id}")
                    return devocional_id
                
                conn.commit()
                return dados.get('id')
                
        except Exception as e:
            logger.error(f"Erro ao salvar devocional: {e}")
            raise
    
    def buscar_devocional(self, id: str) -> Optional[Dict[str, Any]]:
        """Busca um devocional pelo ID"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM devocionais WHERE id = ?",
                    (id,)
                )
                row = cursor.fetchone()
                
                if row:
                    return self._row_to_dict(row)
                return None
                
        except Exception as e:
            logger.error(f"Erro ao buscar devocional {id}: {e}")
            return None
    
    def listar_devocionais(
        self,
        limite: int = 100,
        offset: int = 0,
        ordem: str = 'DESC'
    ) -> List[Dict[str, Any]]:
        """Lista devocionais com paginação"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f'''
                    SELECT * FROM devocionais
                    ORDER BY data_criacao {ordem}
                    LIMIT ? OFFSET ?
                ''', (limite, offset))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Erro ao listar devocionais: {e}")
            return []
    
    def buscar_por_data(self, data: str) -> List[Dict[str, Any]]:
        """Busca devocionais por data específica"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM devocionais
                    WHERE data_devocional = ?
                    ORDER BY data_criacao DESC
                ''', (data,))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Erro ao buscar por data {data}: {e}")
            return []
    
    def buscar_por_tema(self, termo: str) -> List[Dict[str, Any]]:
        """Busca devocionais por tema (busca parcial)"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM devocionais
                    WHERE tema LIKE ? OR mensagem LIKE ? OR versiculo LIKE ?
                    ORDER BY data_criacao DESC
                ''', (f'%{termo}%', f'%{termo}%', f'%{termo}%'))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Erro ao buscar por tema '{termo}': {e}")
            return []
    
    def excluir_devocional(self, id: str) -> bool:
        """Exclui um devocional pelo ID"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "DELETE FROM devocionais WHERE id = ?",
                    (id,)
                )
                conn.commit()
                
                if cursor.rowcount > 0:
                    logger.info(f"Devocional excluído: {id}")
                    return True
                return False
                
        except Exception as e:
            logger.error(f"Erro ao excluir devocional {id}: {e}")
            return False
    
    def estatisticas(self) -> Dict[str, Any]:
        """Retorna estatísticas do banco"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Total de devocionais
                cursor.execute("SELECT COUNT(*) FROM devocionais")
                total = cursor.fetchone()[0]
                
                # Devocionais por mês
                cursor.execute('''
                    SELECT strftime('%Y-%m', data_criacao) as mes, COUNT(*)
                    FROM devocionais
                    GROUP BY mes
                    ORDER BY mes DESC
                    LIMIT 12
                ''')
                por_mes = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Último devocional
                cursor.execute('''
                    SELECT data_criacao, tema FROM devocionais
                    ORDER BY data_criacao DESC LIMIT 1
                ''')
                ultimo = cursor.fetchone()
                
                return {
                    'total': total,
                    'por_mes': por_mes,
                    'ultimo': {
                        'data': ultimo[0] if ultimo else None,
                        'tema': ultimo[1] if ultimo else None
                    }
                }
                
        except Exception as e:
            logger.error(f"Erro ao calcular estatísticas: {e}")
            return {'total': 0, 'por_mes': {}, 'ultimo': None}
    
    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        """Converte uma linha do banco em dicionário"""
        dados = dict(row)
        
        # Converte imagens de JSON para lista
        if dados.get('imagens'):
            try:
                dados['imagens'] = json.loads(dados['imagens'])
            except:
                dados['imagens'] = []
        
        # Formata data para exibição
        if dados.get('data_devocional'):
            dt = datetime.fromisoformat(dados['data_devocional'])
            dados['data_br'] = dt.strftime('%d/%m/%Y')
        
        return dados
    
    # 
    # MIGRAÇÃO DE DADOS
    # 
    
    def migrar_do_json(self, json_path: Path):
        """Migra dados do arquivo JSON antigo para o banco"""
        if not json_path.exists():
            logger.info("Arquivo JSON não encontrado, nada para migrar")
            return
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                devocionais = json.load(f)
            
            logger.info(f"Migrando {len(devocionais)} devocionais do JSON...")
            
            for item in devocionais:
                try:
                    self.salvar_devocional(item)
                except Exception as e:
                    logger.warning(f"Erro ao migrar item {item.get('id')}: {e}")
            
            # Renomeia o arquivo antigo
            backup_path = json_path.with_suffix('.json.backup')
            json_path.rename(backup_path)
            logger.info(f"Migração concluída. JSON renomeado para {backup_path}")
            
        except Exception as e:
            logger.error(f"Erro na migração: {e}")


# Instância global do banco
db = Database()