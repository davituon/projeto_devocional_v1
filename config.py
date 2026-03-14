
"""
config.py - Configurações centralizadas do Devocional App
Todas as configurações em um só lugar para fácil manutenção
"""

from pathlib import Path
from dataclasses import dataclass
from typing import Tuple

# 
# 1. CONFIGURAÇÕES DE CAMINHO (PATHS)
# 

# Diretório base do projeto (onde está este arquivo)
BASE_DIR = Path(__file__).resolve().parent

# Pastas de dados e output
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
PDF_DIR = OUTPUT_DIR / "pdf"
IMAGES_DIR = OUTPUT_DIR / "imagens"

# Arquivos
DATA_FILE = DATA_DIR / "devocionais.json"
LOGO_PATH = BASE_DIR / "static" / "img" / "logo.png"

# Garante que as pastas existem
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# 
# 2. CONFIGURAÇÕES GRÁFICAS (IMAGEM/PDF)
# 

@dataclass
class PageConfig:
    """Configurações da página A4 em pixels"""
    width: int = 1240      # Largura A4 @ 150 DPI
    height: int = 1754     # Altura A4 @ 150 DPI
    margin: int = 40       # Margem externa
    inner_margin: int = 55  # Margem interna (moldura dupla)
    
    @property
    def center_x(self) -> int:
        return self.width // 2

PAGE = PageConfig()

# 
# 3. CONFIGURAÇÕES DE FONTES
# 

# Nomes dos arquivos de fonte (devem estar em static/fonts/)
FONT_FILENAME_HEADING = "arialbd.ttf"      # Título fixo
FONT_FILENAME_THEME = "georgiab.ttf"       # Tema do devocional
FONT_FILENAME_SECTION = "arialbd.ttf"      # Títulos de seção
FONT_FILENAME_BODY = "arial.ttf"           # Texto do corpo
FONT_FILENAME_VERSE = "georgiai.ttf"       # Versículos (itálico)
FONT_FILENAME_LARGE = "arial.ttf"          # Texto grande (leituras)

# Tamanhos de fonte para cada modo
FONT_SIZES = {
    'compact': {   # Muito texto (>1200 caracteres)
        'theme': 48,
        'section': 36,
        'body': 28,
        'line_gap': 36
    },
    'medium': {    # Texto médio (900-1200 caracteres)
        'theme': 52,
        'section': 38,
        'body': 30,
        'line_gap': 40
    },
    'standard': {  # Pouco texto (&lt;900 caracteres)
        'theme': 58,
        'section': 42,
        'body': 34,
        'line_gap': 46
    }
}

# 
# 4. CONFIGURAÇÕES DE CORES (RGB)
# 

@dataclass
class Colors:
    """Paleta de cores do devocional"""
    text_primary: Tuple[int, int, int] = (20, 20, 20)      # Quase preto
    text_secondary: Tuple[int, int, int] = (80, 80, 80)    # Cinza escuro
    accent: Tuple[int, int, int] = (130, 20, 20)           # Vinho/bordô
    white: Tuple[int, int, int] = (255, 255, 255)          # Branco
    watermark_alpha: float = 0.12                          # 12% opacidade

COLORS = Colors()

# 
# 5. CONFIGURAÇÕES DE MARCA D'ÁGUA
# 

WATERMARK_CONFIG = {
    'scale_factor': 0.7,      # Logo ocupa 70% da largura da página
    'opacity': 0.12,          # 12% de opacidade
    'quality_jpg': 95         # Qualidade das imagens JPG (0-100)
}

# 
# 6. CONFIGURAÇÕES DE TEXTO
# 

TEXT_CONFIG = {
    'wrap_width_standard': 70,   # Caracteres por linha (fonte pequena)
    'wrap_width_large': 62,      # Caracteres por linha (fonte grande)
    'wrap_width_verse': 60,      # Caracteres por linha (versículos)
    'wrap_width_reading': 40,    # Caracteres por linha (leituras)
    'paragraph_spacing': 0.3,    # Espaço extra entre parágrafos (30%)
    'section_spacing': 40        # Espaço após cada seção
}

# 
# 7. CONFIGURAÇÕES DE NOMENCLATURA DE ARQUIVOS
# 

FILE_CONFIG = {
    'pdf_prefix': "Devocional",
    'image_suffixes': ["1_Devocional", "2_Manha", "3_Tarde", "4_Noite"],
    'max_filename_length': 20,   # Máximo de caracteres do tema no nome
    'resolution_pdf': 100.0      # DPI do PDF gerado
}

# 
# 8. CONFIGURAÇÕES DO SERVIDOR
# 

SERVER_CONFIG = {
    'host': '127.0.0.1',
    'port': 5000,
    'debug': True
}