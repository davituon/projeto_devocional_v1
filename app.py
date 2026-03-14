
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
    'standard': {  # Pouco texto (<900 caracteres)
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

# 
# DEVOCIONAL APP v2.0 - Refatorado e Modularizado
# Parte 1: Imports e Configuração
# 

from flask import Flask, render_template, request, jsonify, send_from_directory
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any
import json
import os
import logging
import textwrap

from PIL import Image, ImageDraw, ImageFont

# Importa configurações centralizadas
from config import (
    BASE_DIR, DATA_FILE, LOGO_PATH, PDF_DIR, IMAGES_DIR,
    PAGE, FONT_SIZES, COLORS, WATERMARK_CONFIG, TEXT_CONFIG, FILE_CONFIG,
    FONT_FILENAME_HEADING, FONT_FILENAME_THEME, FONT_FILENAME_SECTION,
    FONT_FILENAME_BODY, FONT_FILENAME_VERSE, FONT_FILENAME_LARGE
)

# 
# CONFIGURAÇÃO DE LOGGING
# 

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(BASE_DIR / 'app.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 
# INICIALIZAÇÃO DO FLASK
# 

app = Flask(__name__)

# 
# DATACLASS PARA VALIDAÇÃO DE DADOS
# 

@dataclass
class DevocionalData:
    """Estrutura e validação dos dados do devocional"""
    tema: str
    versiculo: str
    mensagem: str
    aplicacao: str
    oracao: str
    ref: str = ""
    frase: str = ""
    manha: str = ""
    tarde: str = ""
    noite: str = ""
    id: Optional[str] = None
    
    def __post_init__(self):
        """Garante que nenhum campo seja None"""
        for field_name in self.__dataclass_fields__:
            value = getattr(self, field_name)
            if value is None:
                setattr(self, field_name, "")
    
    def validate(self) -> None:
        """Valida os dados obrigatórios"""
        errors = []
        
        if not self.tema or not self.tema.strip():
            errors.append("O campo 'Tema' é obrigatório.")
        elif len(self.tema.strip()) < 3:
            errors.append("O 'Tema' deve ter pelo menos 3 caracteres.")
            
        if not self.versiculo or not self.versiculo.strip():
            errors.append("O campo 'Versículo' é obrigatório.")
            
        if not self.mensagem or not self.mensagem.strip():
            errors.append("O campo 'Mensagem' é obrigatório.")
            
        if not self.aplicacao or not self.aplicacao.strip():
            errors.append("O campo 'Aplicação Prática' é obrigatório.")
            
        if not self.oracao or not self.oracao.strip():
            errors.append("O campo 'Oração' é obrigatório.")
        
        if errors:
            raise ValueError(" | ".join(errors))
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário"""
        return {
            'id': self.id,
            'tema': self.tema,
            'versiculo': self.versiculo,
            'mensagem': self.mensagem,
            'aplicacao': self.aplicacao,
            'oracao': self.oracao,
            'ref': self.ref,
            'frase': self.frase,
            'manha': self.manha,
            'tarde': self.tarde,
            'noite': self.noite
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DevocionalData':
        """Cria instância a partir de dicionário"""
        return cls(
            id=data.get('id'),
            tema=data.get('tema', ''),
            versiculo=data.get('versiculo', ''),
            mensagem=data.get('mensagem', ''),
            aplicacao=data.get('aplicacao', ''),
            oracao=data.get('oracao', ''),
            ref=data.get('ref', ''),
            frase=data.get('frase', ''),
            manha=data.get('manha', ''),
            tarde=data.get('tarde', ''),
            noite=data.get('noite', '')
        )
    
    @property
    def volume_texto(self) -> int:
        """Calcula o volume total de texto para definir o modo de fonte"""
        return sum(len(self.__getattribute__(campo)) for campo in 
                  ['mensagem', 'aplicacao', 'oracao', 'tema'])
    
    @property
    def modo_fonte(self) -> str:
        """Retorna o modo de fonte baseado no volume de texto"""
        vol = self.volume_texto
        if vol > 1200:
            return 'compact'
        elif vol > 900:
            return 'medium'
        else:
            return 'standard'
        
# 
# Parte 2: Classe DevocionalGenerator - Motor de Geração Gráfica
# 

class FontManager:
    """Gerencia o carregamento de fontes com fallback seguro"""
    
    def __init__(self, sizes: Dict[str, int]):
        self.sizes = sizes
        self.fonts = {}
        self._load_fonts()
    
    def _load_fonts(self):
        """Carrega todas as fontes necessárias"""
        font_mapping = {
            'heading': (FONT_FILENAME_HEADING, self.sizes['section'] + 4),
            'theme': (FONT_FILENAME_THEME, self.sizes['theme']),
            'section': (FONT_FILENAME_SECTION, self.sizes['section']),
            'body': (FONT_FILENAME_BODY, self.sizes['body']),
            'verse': (FONT_FILENAME_VERSE, self.sizes['body']),
            'large': (FONT_FILENAME_LARGE, 55)  # Tamanho fixo para leituras
        }
        
        fonts_dir = BASE_DIR / "static" / "fonts"
        
        for name, (filename, size) in font_mapping.items():
            try:
                font_path = fonts_dir / filename
                if font_path.exists():
                    self.fonts[name] = ImageFont.truetype(str(font_path), size)
                    logger.debug(f"Fonte carregada: {name} ({filename})")
                else:
                    # Tenta fontes do sistema
                    self.fonts[name] = self._load_system_font(name, size)
            except Exception as e:
                logger.warning(f"Erro ao carregar fonte {name}: {e}. Usando default.")
                self.fonts[name] = ImageFont.load_default()
    
    def _load_system_font(self, name: str, size: int) -> ImageFont.FreeTypeFont:
        """Tenta carregar fontes do sistema operacional"""
        system_fonts = {
            'Windows': [
                "C:/Windows/Fonts/arialbd.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/georgiab.ttf",
                "C:/Windows/Fonts/georgiai.ttf"
            ],
            'Linux': [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
            ],
            'Darwin': [  # macOS
                "/System/Library/Fonts/Helvetica.ttc",
                "/Library/Fonts/Arial.ttf"
            ]
        }
        
        import platform
        current_os = platform.system()
        
        for font_path in system_fonts.get(current_os, []):
            if os.path.exists(font_path):
                return ImageFont.truetype(font_path, size)
        
        return ImageFont.load_default() # type: ignore
    
    def get(self, name: str) -> ImageFont.FreeTypeFont:
        """Retorna uma fonte pelo nome"""
        return self.fonts.get(name, ImageFont.load_default())


class ImageBuilder:
    """Constrói imagens base com marca d'água e molduras"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.center_x = width // 2
    
    def create_base(self) -> Image.Image:
        """Cria imagem base branca com marca d'água"""
        base = Image.new('RGBA', (self.width, self.height), color=(*COLORS.white, 255))
        base = self._apply_watermark(base)
        return base
    
    def _apply_watermark(self, base_img: Image.Image) -> Image.Image:
        """Aplica a logo como marca d'água centralizada"""
        if not LOGO_PATH.exists():
            logger.debug("Logo não encontrada, prosseguindo sem marca d'água")
            return base_img
        
        try:
            # Abre logo em RGBA para transparência
            watermark = Image.open(LOGO_PATH).convert("RGBA")
            
            # Calcula novo tamanho mantendo proporção
            scale = WATERMARK_CONFIG['scale_factor']
            new_width = int(self.width * scale)
            aspect = watermark.height / watermark.width
            new_height = int(new_width * aspect)
            
            # Redimensiona com alta qualidade
            watermark = watermark.resize(
                (new_width, new_height), 
                Image.Resampling.LANCZOS
            )
            
            # Aplica transparência
            r, g, b, alpha = watermark.split()
            alpha = alpha.point(lambda p: int(p * WATERMARK_CONFIG['opacity']))
            watermark.putalpha(alpha)
            
            # Centraliza e cola
            x = (self.width - new_width) // 2
            y = (self.height - new_height) // 2
            base_img.paste(watermark, (x, y), watermark)
            
        except Exception as e:
            logger.warning(f"Erro ao aplicar marca d'água: {e}")
        
        return base_img
    
    def draw_frame(self, draw: ImageDraw.ImageDraw):
        """Desenha moldura dupla na página"""
        # Moldura externa (grossa)
        draw.rectangle(
            [PAGE.margin, PAGE.margin, 
             self.width - PAGE.margin, self.height - PAGE.margin],
            outline=COLORS.accent, 
            width=5
        )
        
        # Moldura interna (fina)
        draw.rectangle(
            [PAGE.inner_margin, PAGE.inner_margin,
             self.width - PAGE.inner_margin, self.height - PAGE.inner_margin],
            outline=COLORS.accent, 
            width=2
        )


class TextRenderer:
    """Renderiza textos com quebra de linha automática"""
    
    def __init__(self, draw: ImageDraw.ImageDraw, center_x: int, fonts: FontManager):
        self.draw = draw
        self.center_x = center_x
        self.fonts = fonts
        self.y = 0
    
    def set_position(self, y: int):
        """Define posição Y inicial"""
        self.y = y
    
    def render_title(self, text: str, font_name: str = 'heading', 
                     color: Tuple[int, int, int] = None) -> int: # type: ignore
        """Renderiza título centralizado"""
        if color is None:
            color = COLORS.text_primary
            
        self.draw.text(
            (self.center_x, self.y), 
            text, 
            fill=color, 
            font=self.fonts.get(font_name),
            anchor="mm"
        )
        
        font_size = self.fonts.get(font_name).size
        self.y += font_size + 15
        return self.y # type: ignore
    
    def render_section(self, title: str, content: str, 
                       color: Tuple[int, int, int] = None) -> int: # type: ignore
        """Renderiza uma seção completa (título + conteúdo)"""
        if not content or not content.strip():
            return self.y # type: ignore
        
        if color is None:
            color = COLORS.text_primary
        
        # Título da seção
        section_font = self.fonts.get('section')
        self.draw.text(
            (self.center_x, self.y),
            f"• {title.upper()} •",
            fill=color,
            font=section_font,
            anchor="mm"
        )
        self.y += section_font.size + 15
        
        # Conteúdo com quebra de linha
        body_font = self.fonts.get('body')
        wrap_width = (TEXT_CONFIG['wrap_width_standard'] 
                      if body_font.size < 35 
                      else TEXT_CONFIG['wrap_width_large'])
        
        paragraphs = content.split('\n')
        line_height = FONT_SIZES['standard']['line_gap']  # Default
        
        # Ajusta line_height baseado no modo atual
        for mode, sizes in FONT_SIZES.items():
            if sizes['body'] == body_font.size:
                line_height = sizes['line_gap']
                break
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                self.y += line_height
                continue
            
            lines = textwrap.wrap(paragraph, width=wrap_width)
            for line in lines:
                self.draw.text(
                    (self.center_x, self.y),
                    line,
                    fill=COLORS.text_primary,
                    font=body_font,
                    anchor="mm"
                )
                self.y += line_height
            
            # Espaço entre parágrafos
            self.y += int(line_height * TEXT_CONFIG['paragraph_spacing'])
        
        # Espaço após a seção
        self.y += TEXT_CONFIG['section_spacing']
        return self.y
    
    def render_verse(self, text: str, ref: str) -> int:
        """Renderiza versículo com referência"""
        if not text:
            return self.y # type: ignore
        
        verse_font = self.fonts.get('verse')
        body_font = self.fonts.get('body')
        
        # Texto do versículo (itálico)
        wrap_width = TEXT_CONFIG['wrap_width_verse']
        lines = textwrap.wrap(f'"{text}"', width=wrap_width)
        
        for line in lines:
            self.draw.text(
                (self.center_x, self.y),
                line,
                fill=COLORS.text_secondary,
                font=verse_font,
                anchor="mm"
            )
            self.y += verse_font.size + 8
        
        self.y += 10
        
        # Referência
        if ref:
            self.draw.text(
                (self.center_x, self.y),
                ref,
                fill=COLORS.text_secondary,
                font=body_font,
                anchor="mm"
            )
            self.y += body_font.size + 20
        
        self.y += 35
        return self.y # type: ignore
    
    def render_reading(self, title: str, content: str) -> int:
        """Renderiza página de leitura (manhã/tarde/noite)"""
        if not content:
            return self.y # type: ignore
        
        theme_font = self.fonts.get('theme')
        large_font = self.fonts.get('large')
        
        # Título
        self.draw.text(
            (self.center_x, 220),
            f"• {title.upper()} •",
            fill=COLORS.accent,
            font=theme_font,
            anchor="mm"
        )
        
        # Conteúdo em fonte grande
        self.y = 350
        wrap_width = TEXT_CONFIG['wrap_width_reading']
        paragraphs = content.split('\n')
        
        for paragraph in paragraphs:
            lines = textwrap.wrap(paragraph, width=wrap_width)
            for line in lines:
                self.draw.text(
                    (self.center_x, self.y),
                    line,
                    fill=COLORS.text_primary,
                    font=large_font,
                    anchor="mm"
                )
                self.y += 70
            self.y += 20
        
        return self.y


class DevocionalGenerator:
    """Orquestra a geração completa do devocional"""
    
    def __init__(self, data: DevocionalData):
        self.data = data
        self.fonts = None
        self.pages: List[Image.Image] = []
        
        # Determina configuração de fontes baseada no volume de texto
        self.mode = data.modo_fonte
        self.font_sizes = FONT_SIZES[self.mode]
        logger.info(f"Modo de fonte selecionado: {self.mode} "
                   f"(volume: {data.volume_texto} caracteres)")
    
    def generate(self) -> Tuple[Path, List[str]]:
        """Gera todos os arquivos (PDF e imagens)"""
        self.fonts = FontManager(self.font_sizes)
        
        # Gera páginas
        self._generate_main_page()
        self._generate_reading_pages()
        
        # Salva arquivos
        pdf_path = self._save_pdf()
        image_names = self._save_images()
        
        return pdf_path, image_names
    
    def _generate_main_page(self):
        """Gera a página principal do devocional"""
        logger.debug("Gerando página principal...")
        
        builder = ImageBuilder(PAGE.width, PAGE.height)
        img = builder.create_base()
        draw = ImageDraw.Draw(img)
        builder.draw_frame(draw)
        
        renderer = TextRenderer(draw, PAGE.center_x, self.fonts) # type: ignore
        renderer.set_position(110)
        
        # Título fixo
        renderer.render_title("DEVOCIONAL DE HOJE - BKJ 1611", 'heading')
        renderer.y += 50  # Espaço extra
        
        # Tema (pode ter várias linhas)
        theme_font = self.fonts.get('theme') # type: ignore
        theme_lines = textwrap.wrap(f'"{self.data.tema}"', width=35)
        for line in theme_lines:
            draw.text(
                (PAGE.center_x, renderer.y),
                line,
                fill=COLORS.text_primary,
                font=theme_font,
                anchor="mm"
            )
            renderer.y += theme_font.size + 10
        
        renderer.y += 15
        
        # Versículo
        renderer.render_verse(self.data.versiculo, self.data.ref)
        
        # Seções dinâmicas
        renderer.render_section("Mensagem", self.data.mensagem)
        renderer.render_section("Aplicação Prática", self.data.aplicacao, COLORS.accent)
        renderer.render_section("Oração", self.data.oracao, COLORS.accent)
        renderer.render_section("Frase de Impacto", self.data.frase, COLORS.accent)
        
        # Converte para RGB (remove alpha) e adiciona à lista
        self.pages.append(img.convert("RGB"))
        logger.debug("Página principal gerada com sucesso")
    
    def _generate_reading_pages(self):
        """Gera páginas de leitura (manhã/tarde/noite) se houver conteúdo"""
        readings = [
            ("Manhã", self.data.manha),
            ("Tarde", self.data.tarde),
            ("Noite", self.data.noite)
        ]
        
        for title, content in readings:
            if not content or not content.strip():
                logger.debug(f"Página de {title} ignorada (sem conteúdo)")
                continue
            
            logger.debug(f"Gerando página de {title}...")
            
            builder = ImageBuilder(PAGE.width, PAGE.height)
            img = builder.create_base()
            draw = ImageDraw.Draw(img)
            builder.draw_frame(draw)
            
            renderer = TextRenderer(draw, PAGE.center_x, self.fonts) # type: ignore
            renderer.render_reading(title, content)
            
            self.pages.append(img.convert("RGB"))
            logger.debug(f"Página de {title} gerada com sucesso")
    
    def _clean_filename(self, text: str) -> str:
        """Limpa texto para usar como nome de arquivo"""
        # Remove caracteres inválidos
        cleaned = "".join(c for c in text[:FILE_CONFIG['max_filename_length']] 
                         if c.isalnum() or c in ' _-')
        cleaned = cleaned.strip().replace(" ", "_")
        return cleaned if cleaned else "Sem_Titulo"
    
    def _save_pdf(self) -> Path:
        """Salva todas as páginas em um único PDF"""
        filename = f"{FILE_CONFIG['pdf_prefix']}_{self._clean_filename(self.data.tema)}.pdf"
        pdf_path = PDF_DIR / filename
        
        if not self.pages:
            raise ValueError("Nenhuma página para salvar")
        
        # Primeira página salva, demais anexadas
        self.pages[0].save(
            pdf_path,
            save_all=True,
            append_images=self.pages[1:],
            resolution=FILE_CONFIG['resolution_pdf']
        )
        
        logger.info(f"PDF salvo: {pdf_path}")
        return pdf_path
    
    def _save_images(self) -> List[str]:
        """Salva cada página como imagem JPG individual"""
        image_names = []
        suffixes = FILE_CONFIG['image_suffixes']
        
        for i, page in enumerate(self.pages):
            if i >= len(suffixes):
                logger.warning(f"Mais páginas que sufixos disponíveis. Página {i+1} ignorada.")
                break
            
            filename = f"{self._clean_filename(self.data.tema)}_{suffixes[i]}.jpg"
            img_path = IMAGES_DIR / filename
            
            page.save(img_path, "JPEG", quality=WATERMARK_CONFIG['quality_jpg'])
            image_names.append(filename)
            logger.debug(f"Imagem salva: {filename}")
        
        logger.info(f"Total de imagens salvas: {len(image_names)}")
        return image_names

 # 
# Parte 3: Funções Utilitárias e Rotas Flask
# 

# 
# FUNÇÕES UTILITÁRIAS
# 

def formatar_data_br(data_iso: str) -> str:
    """
    Converte data do formato ISO (YYYY-MM-DD) para brasileiro (DD/MM/YYYY)
    """
    if not data_iso:
        return ""
    try:
        dt = datetime.fromisoformat(data_iso.replace('Z', '+00:00'))
        return dt.strftime('%d/%m/%Y')
    except Exception as e:
        logger.warning(f"Erro ao formatar data '{data_iso}': {e}")
        return data_iso[:10] if len(data_iso) >= 10 else data_iso


# 
# SUBSTITUIR as funções antigas por estas:
# 

from modules.database_duckdb import db  # Adicione no topo do arquivo

def carregar_historico() -> List[Dict[str, Any]]:
    """Carrega histórico do DuckDB"""
    try:
        return db.listar_todos(limite=100)
    except Exception as e:
        logger.error(f"Erro ao carregar: {e}")
        return []

def salvar_no_historico(dados, pdf_path, imagens) -> bool:
    """Salva no DuckDB"""
    try:
        registro = {
            'id': dados.id or datetime.now().strftime("%Y%m%d%H%M%S"),
            'data': datetime.now().date().isoformat(),
            'tema': dados.tema,
            'versiculo': dados.versiculo,
            'mensagem': dados.mensagem,
            'aplicacao': dados.aplicacao,
            'oracao': dados.oracao,
            'ref': dados.ref,
            'frase': dados.frase,
            'manha': dados.manha,
            'tarde': dados.tarde,
            'noite': dados.noite,
            'pdf_path': str(pdf_path),
            'pdf_name': pdf_path.name,
            'imagens': imagens
        }
        
        db.salvar_devocional(registro)
        return True
        
    except Exception as e:
        logger.error(f"Erro ao salvar: {e}")
        return False
        
            
        # Remove versão antiga se existir
        historico = [h for h in historico if h.get('id') != dados.id]
        
        # Adiciona novo no início
        historico.insert(0, registro)
        
        # Salva no arquivo
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(historico, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Devocional salvo no histórico: ID={dados.id}")
        return True
        
    except Exception as e:
        logger.error(f"Erro ao salvar no histórico: {e}")
        return False


# 
# ROTAS FLASK
# 

@app.route('/')
def index():
    """
    Página inicial - Lista o histórico de devocionais
    """
    try:
        historico = carregar_historico()
        return render_template('index.html', historico=historico)
        
    except Exception as e:
        logger.error(f"Erro na rota index: {e}")
        return render_template('index.html', historico=[], erro=str(e))


@app.route('/gerar', methods=['POST'])
def gerar():
    """
    Recebe dados do formulário e gera o devocional (PDF + imagens)
    """
    try:
        # Recebe dados JSON
        dados_json = request.get_json()
        
        if not dados_json:
            logger.warning("Tentativa de geração sem dados")
            return jsonify({
                'sucesso': False,
                'erro': 'Nenhum dado recebido'
            }), 400
        
        # Cria objeto de dados
        devocional = DevocionalData.from_dict(dados_json)
        
        # Valida dados
        try:
            devocional.validate()
        except ValueError as e:
            logger.warning(f"Validação falhou: {e}")
            return jsonify({
                'sucesso': False,
                'erro': str(e)
            }), 400
        
        # Gera arquivos
        logger.info(f"Iniciando geração do devocional: '{devocional.tema[:30]}...'")
        generator = DevocionalGenerator(devocional)
        pdf_path, imagens = generator.generate()
        
        # Salva no histórico
        if not salvar_no_historico(devocional, pdf_path, imagens):
            logger.warning("Arquivos gerados mas falha ao salvar no histórico")
        
        return jsonify({
            'sucesso': True,
            'mensagem': 'Devocional gerado com sucesso!',
            'pdf': pdf_path.name,
            'imagens': imagens,
            'id': devocional.id
        })
        
    except Exception as e:
        logger.exception("Erro ao gerar devocional")
        return jsonify({
            'sucesso': False,
            'erro': f'Erro interno: {str(e)}'
        }), 500


@app.route('/carregar/<id>')
def carregar(id):
    """
    Busca um devocional específico pelo ID para edição
    """
    try:
        historico = carregar_historico()
        
        for item in historico:
            if item.get('id') == id:
                logger.info(f"Devocional carregado: ID={id}")
                return jsonify(item)
        
        logger.warning(f"Devocional não encontrado: ID={id}")
        return jsonify({
            'sucesso': False,
            'erro': 'Devocional não encontrado'
        }), 404
        
    except Exception as e:
        logger.error(f"Erro ao carregar devocional {id}: {e}")
        return jsonify({
            'sucesso': False,
            'erro': str(e)
        }), 500


@app.route('/excluir/<id>', methods=['DELETE'])
def excluir(id):
    """
    Remove um devocional do histórico
    """
    try:
        historico = carregar_historico()
        
        # Filtra removendo o item com o ID especificado
        novo_historico = [h for h in historico if str(h.get('id')) != str(id)]
        
        # Verifica se algo foi removido
        if len(novo_historico) == len(historico):
            logger.warning(f"Tentativa de excluir ID inexistente: {id}")
            return jsonify({
                'sucesso': False,
                'erro': 'Item não encontrado'
            }), 404
        
        # Salva novo histórico
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(novo_historico, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Devocional excluído: ID={id}")
        return jsonify({
            'sucesso': True,
            'mensagem': 'Devocional excluído com sucesso'
        })
        
    except Exception as e:
        logger.error(f"Erro ao excluir devocional {id}: {e}")
        return jsonify({
            'sucesso': False,
            'erro': str(e)
        }), 500


@app.route('/leitura')
def leitura():
    """
    Página de leitura - Mostra o devocional do dia ou o mais recente
    """
    try:
        hoje_str = datetime.now().date().isoformat()
        historico = carregar_historico()
        
        if not historico:
            return render_template('leitura.html', hoje=None, historico=[])
        
        # Procura devocional de hoje
        destaque = None
        lista_historico = []
        encontrou_hoje = False
        
        for item in historico:
            data_item = item.get('data', '')[:10]
            
            if data_item == hoje_str and not encontrou_hoje:
                destaque = item
                encontrou_hoje = True
            else:
                lista_historico.append(item)
        
        # Se não achou de hoje, pega o mais recente
        if destaque is None:
            destaque = historico[0]
            lista_historico = historico[1:]
        
        return render_template('leitura.html', 
                             hoje=destaque, 
                             historico=lista_historico)
                             
    except Exception as e:
        logger.error(f"Erro na rota leitura: {e}")
        return render_template('leitura.html', hoje=None, historico=[], erro=str(e))


@app.route('/baixar/<path:filename>')
def baixar_pdf(filename):
    """
    Faz download de um arquivo PDF
    """
    try:
        # Segurança: verifica se o arquivo está na pasta correta
        file_path = PDF_DIR / filename
        
        # Verifica se o arquivo existe e está dentro da pasta permitida
        if not file_path.exists() or not str(file_path).startswith(str(PDF_DIR)):
            logger.warning(f"Tentativa de acesso inválido: {filename}")
            return jsonify({
                'sucesso': False,
                'erro': 'Arquivo não encontrado'
            }), 404
        
        logger.info(f"Download de PDF: {filename}")
        return send_from_directory(PDF_DIR, filename, as_attachment=True)
        
    except Exception as e:
        logger.error(f"Erro ao baixar PDF {filename}: {e}")
        return jsonify({
            'sucesso': False,
            'erro': str(e)
        }), 500


@app.route('/baixar_imagem/<path:filename>')
def baixar_imagem(filename):
    """
    Faz download de uma imagem JPG
    """
    try:
        file_path = IMAGES_DIR / filename
        
        # Verifica se o arquivo existe e está dentro da pasta permitida
        if not file_path.exists() or not str(file_path).startswith(str(IMAGES_DIR)):
            logger.warning(f"Tentativa de acesso inválido: {filename}")
            return jsonify({
                'sucesso': False,
                'erro': 'Arquivo não encontrado'
            }), 404
        
        logger.info(f"Download de imagem: {filename}")
        return send_from_directory(IMAGES_DIR, filename, as_attachment=True)
        
    except Exception as e:
        logger.error(f"Erro ao baixar imagem {filename}: {e}")
        return jsonify({
            'sucesso': False,
            'erro': str(e)
        }), 500


@app.route('/api/historico')
def api_historico():
    """
    API endpoint para obter histórico em JSON (útil para AJAX)
    """
    try:
        historico = carregar_historico()
        return jsonify({
            'sucesso': True,
            'total': len(historico),
            'dados': historico
        })
        
    except Exception as e:
        logger.error(f"Erro na API histórico: {e}")
        return jsonify({
            'sucesso': False,
            'erro': str(e)
        }), 500


# 
# ROTAS DE LEITURA MELHORADAS
# 

@app.route('/biblioteca')
def biblioteca():
    """
    Página de seleção de devocionais - múltiplas formas de acesso
    """
    try:
        historico = carregar_historico()
        
        # Agrupa por mês/ano para o calendário
        devocionais_por_mes = {}
        temas_lista = []
        
        for item in historico:
            data = item.get('data', '')[:10]  # YYYY-MM-DD
            
            if data:
                mes_ano = data[:7]  # YYYY-MM
                if mes_ano not in devocionais_por_mes:
                    devocionais_por_mes[mes_ano] = []
                devocionais_por_mes[mes_ano].append({
                    'id': item.get('id'),
                    'data': data,
                    'data_br': item.get('data_br'),
                    'tema': item.get('tema', 'Sem título'),
                    'ref': item.get('ref', ''),
                    'tem_pdf': bool(item.get('pdf_name'))
                })
            
            # Lista de temas para busca
            temas_lista.append({
                'id': item.get('id'),
                'tema': item.get('tema', 'Sem título'),
                'data_br': item.get('data_br'),
                'ref': item.get('ref', ''),
                'tem_pdf': bool(item.get('pdf_name'))
            })
        
        # Ordena meses do mais recente para o mais antigo
        meses_ordenados = sorted(devocionais_por_mes.keys(), reverse=True)
        
        # Nome dos meses em português
        meses_nomes = {
            '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
            '04': 'Abril', '05': 'Maio', '06': 'Junho',
            '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
            '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
        }
        
        return render_template('biblioteca.html',
                             meses=meses_ordenados,
                             meses_nomes=meses_nomes,
                             devocionais_por_mes=devocionais_por_mes,
                             temas=temas_lista,
                             total=len(historico))
                             
    except Exception as e:
        logger.error(f"Erro na biblioteca: {e}")
        return render_template('biblioteca.html', 
                             meses=[], 
                             meses_nomes={},
                             devocionais_por_mes={},
                             temas=[],
                             total=0,
                             erro=str(e))


@app.route('/ler/<id>')
def ler_devocional(id):
    """
    Página de leitura de um devocional específico com navegação
    """
    try:
        historico = carregar_historico()
        devocional = None
        anterior = None
        proximo = None
        idx_atual = -1
        
        for i, item in enumerate(historico):
            if item.get('id') == id:
                devocional = item
                idx_atual = i
                
                # Define anterior e próximo
                if i > 0:
                    anterior = historico[i-1]
                if i < len(historico) - 1:
                    proximo = historico[i+1]
                break
        
        if not devocional:
            return render_template('ler.html', erro="Devocional não encontrado"), 404
        
        # Calcula progresso (ex: "3 de 15")
        progresso = {
            'atual': idx_atual + 1,
            'total': len(historico)
        }
        
        return render_template('ler.html',
                             devocional=devocional,
                             anterior=anterior,
                             proximo=proximo,
                             progresso=progresso)
                             
    except Exception as e:
        logger.error(f"Erro ao ler devocional {id}: {e}")
        return render_template('ler.html', erro=str(e)), 500


@app.route('/pdf/<path:filename>')
def visualizar_pdf(filename):
    """
    Serve PDF para visualização inline no navegador
    """
    try:
        file_path = PDF_DIR / filename
        
        if not file_path.exists():
            logger.warning(f"PDF não encontrado: {filename}")
            return "PDF não encontrado", 404
        
        logger.info(f"Servindo PDF: {filename}")
        
        # Serve com headers para visualização inline
        response = send_from_directory(
            PDF_DIR, 
            filename,
            mimetype='application/pdf'
        )
        
        # Headers para permitir visualização no iframe
        response.headers['Content-Disposition'] = 'inline; filename="' + filename + '"'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        
        return response
        
    except Exception as e:
        logger.error(f"Erro ao servir PDF {filename}: {e}")
        return f"Erro ao carregar PDF: {str(e)}", 500

# 
# EXECUÇÃO DO SERVIDOR
# 

if __name__ == '__main__':
    logger.info("=" * 50)
    logger.info("Iniciando Devocional App v2.0")
    logger.info(f"Diretório base: {BASE_DIR}")
    logger.info(f"Arquivo de dados: {DATA_FILE}")
    logger.info(f"Pasta de PDFs: {PDF_DIR}")
    logger.info(f"Pasta de imagens: {IMAGES_DIR}")
    logger.info("=" * 50)
    
    app.run(
        host=SERVER_CONFIG['host'],
        port=SERVER_CONFIG['port'],
        debug=SERVER_CONFIG['debug']
    )           
