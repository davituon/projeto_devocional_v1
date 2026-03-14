
"""
auth.py - Sistema de autenticação e gerenciamento de usuários
"""

from functools import wraps
from datetime import datetime
from typing import Optional
import logging

from werkzeug.security import generate_password_hash, check_password_hash
from flask import session, redirect, url_for, flash, request

from database import db

logger = logging.getLogger(__name__)


class User:
    """Classe de usuário compatível com Flask-Login"""
    
    def __init__(self, id: int, email: str, nome: str, ativo: bool = True):
        self.id = id
        self.email = email
        self.nome = nome
        self.ativo = ativo
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_active(self):
        return self.ativo
    
    @property
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)


class AuthManager:
    """Gerencia autenticação e usuários"""
    
    SECRET_KEY = 'devocional-app-secret-key-2024'  # Mude em produção!
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Inicializa com a aplicação Flask"""
        app.secret_key = self.SECRET_KEY
        
        # Cria usuário admin padrão se não existir
        self._criar_admin_padrao()
    
    def _criar_admin_padrao(self):
        """Cria usuário admin inicial"""
        try:
            admin = self.buscar_usuario_por_email('admin@devocional.com')
            if not admin:
                self.criar_usuario(
                    email='admin@devocional.com',
                    senha='admin123',  # Mude após primeiro login!
                    nome='Administrador'
                )
                logger.info("Usuário admin criado: admin@devocional.com / admin123")
        except Exception as e:
            logger.error(f"Erro ao criar admin: {e}")
    
    # 
    # GERENCIAMENTO DE USUÁRIOS
    # 
    
    def criar_usuario(self, email: str, senha: str, nome: str = '') -> bool:
        """Cria novo usuário"""
        try:
            # Verifica se email já existe
            if self.buscar_usuario_por_email(email):
                logger.warning(f"Tentativa de criar usuário com email existente: {email}")
                return False
            
            senha_hash = generate_password_hash(senha)
            
            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO usuarios (email, senha_hash, nome, ativo)
                    VALUES (?, ?, ?, 1)
                ''', (email, senha_hash, nome))
                conn.commit()
            
            logger.info(f"Usuário criado: {email}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao criar usuário: {e}")
            return False
    
    def buscar_usuario_por_email(self, email: str) -> Optional[User]:
        """Busca usuário pelo email"""
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, email, nome, ativo FROM usuarios WHERE email = ?",
                    (email,)
                )
                row = cursor.fetchone()
                
                if row:
                    return User(id=row[0], email=row[1], nome=row[2], ativo=bool(row[3]))
                return None
                
        except Exception as e:
            logger.error(f"Erro ao buscar usuário: {e}")
            return None
    
    def buscar_usuario_por_id(self, user_id: int) -> Optional[User]:
        """Busca usuário pelo ID"""
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, email, nome, ativo FROM usuarios WHERE id = ?",
                    (user_id,)
                )
                row = cursor.fetchone()
                
                if row:
                    return User(id=row[0], email=row[1], nome=row[2], ativo=bool(row[3]))
                return None
                
        except Exception as e:
            logger.error(f"Erro ao buscar usuário por ID: {e}")
            return None
    
    # 
    # AUTENTICAÇÃO
    # 
    
    def autenticar(self, email: str, senha: str) -> Optional[User]:
        """Verifica credenciais e retorna usuário"""
        try:
            with db._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT id, email, nome, ativo, senha_hash FROM usuarios WHERE email = ?",
                    (email,)
                )
                row = cursor.fetchone()
                
                if row and check_password_hash(row[4], senha):
                    # Atualiza último acesso
                    cursor.execute(
                        "UPDATE usuarios SET ultimo_acesso = ? WHERE id = ?",
                        (datetime.now().isoformat(), row[0])
                    )
                    conn.commit()
                    
                    logger.info(f"Login bem-sucedido: {email}")
                    return User(id=row[0], email=row[1], nome=row[2], ativo=bool(row[3]))
                
                logger.warning(f"Falha no login: {email}")
                return None
                
        except Exception as e:
            logger.error(f"Erro na autenticação: {e}")
            return None
    
    def login(self, user: User):
        """Armazena usuário na sessão"""
        session['user_id'] = user.id
        session['user_email'] = user.email
        session['user_nome'] = user.nome
    
    def logout(self):
        """Remove usuário da sessão"""
        session.clear()
    
    @property
    def usuario_atual(self) -> Optional[User]:
        """Retorna usuário logado"""
        user_id = session.get('user_id')
        if user_id:
            return self.buscar_usuario_por_id(int(user_id))
        return None
    
    def esta_autenticado(self) -> bool:
        """Verifica se há usuário logado"""
        return 'user_id' in session


# Instância global
auth = AuthManager()


# 
# DECORADORES DE PROTEÇÃO
# 

def login_required(f):
    """Decorador para proteger rotas"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not auth.esta_autenticado():
            flash('Por favor, faça login para acessar esta página.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorador para rotas de admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not auth.esta_autenticado():
            flash('Por favor, faça login.', 'warning')
            return redirect(url_for('login'))
        
        # Verifica se é admin (email específico ou flag no banco)
        user = auth.usuario_atual
        if user.email != 'admin@devocional.com':
            flash('Acesso restrito a administradores.', 'danger')
            return redirect(url_for('index'))
        
        return f(*args, **kwargs)
    return decorated_function